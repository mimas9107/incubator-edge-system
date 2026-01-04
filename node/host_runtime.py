"""
Host Runtime
Edge Node 主程式
"""
import sys
import os
import time
import threading
import requests
from datetime import datetime
from typing import Dict, Any, List

# 加入專案根目錄到 Python 路徑
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from node.plugin_manager import PluginManager
from node.policy_engine import PolicyEngine
from node.data_persistence import DataPersistence
from node.error_handling import ErrorHandler, HealthMonitor, SafeExecutor, Severity


class HostRuntime:
    """Host Runtime 主程式"""
    
    def __init__(self, config_path: str = "../config/policy.yaml"):
        self.config_path = os.path.join(os.path.dirname(__file__), config_path)
        self.plugin_manager = PluginManager()
        self.policy_engine = PolicyEngine(self.config_path)
        
        # 新增：錯誤處理與健康監控
        self.error_handler = ErrorHandler()
        self.health_monitor = HealthMonitor(self.error_handler)
        self.safe_executor = SafeExecutor(self.error_handler)
        
        # 新增：資料持久化
        db_path = os.path.join(os.path.dirname(__file__), "../data/observations.db")
        self.data_persistence = DataPersistence(db_path)
        
        self.is_running = False
        self.observation_buffer: List[Dict[str, Any]] = []
        self.event_buffer: List[Dict[str, Any]] = []
        
        self.node_id = ""
        self.reporting_config = {}
        
    def initialize(self) -> bool:
        """初始化系統"""
        print("="*60)
        print("Incubator Edge System - Host Runtime")
        print("="*60)
        
        # 載入 Policy
        if not self.policy_engine.load_policy():
            print("[Runtime] Failed to load policy")
            return False
        
        self.node_id = self.policy_engine.get_node_id()
        self.reporting_config = self.policy_engine.get_reporting_config()
        
        print(f"[Runtime] Node ID: {self.node_id}")
        
        # 註冊所有 Plugin
        if not self._register_all_plugins():
            print("[Runtime] Failed to register plugins")
            return False
        
        # 啟動所有 Plugin
        if not self.plugin_manager.start_all():
            print("[Runtime] Failed to start all plugins")
            return False
        
        print("[Runtime] System initialized successfully")
        return True
    
    def _register_all_plugins(self) -> bool:
        """註冊所有 Plugin"""
        plugin_configs = self.policy_engine.get_all_plugin_configs()
        
        for plugin_type, plugins in plugin_configs.items():
            for capability, config in plugins.items():
                plugin_id = config.get('id', f"{capability}_1")
                plugin_class = capability  # 例如: temperature -> temperature_sensor
                
                # 根據類型決定完整類別名稱
                if plugin_type == 'sensing':
                    plugin_class = f"{capability}_sensor"
                elif plugin_type == 'actuator':
                    plugin_class = f"{capability}_actuator"
                elif plugin_type == 'ui':
                    plugin_class = f"{capability}_display"
                
                success = self.plugin_manager.register_plugin(
                    plugin_type, plugin_id, plugin_class, config
                )
                
                if not success:
                    print(f"[Runtime] Warning: Failed to register {plugin_id}")
        
        return True
    
    def run(self):
        """主執行迴圈（增強版：健康監控 + 資料持久化）"""
        self.is_running = True
        
        # 記錄系統啟動事件
        self.data_persistence.store_event(
            node_id=self.node_id,
            event_type="SYSTEM_START",
            severity="INFO",
            message="Host Runtime started"
        )
        
        # 啟動上報執行緒
        reporting_thread = threading.Thread(target=self._reporting_loop, daemon=True)
        reporting_thread.start()
        
        print("[Runtime] Starting main loop...")
        print("-"*60)
        
        try:
            while self.is_running:
                # 檢查系統健康狀態
                if not self.health_monitor.should_continue_operation():
                    self.error_handler.log_error(
                        severity=Severity.CRITICAL,
                        component="Runtime",
                        message="Critical plugins failed! System stopping.",
                        context=self.health_monitor.get_system_health()
                    )
                    break
                
                # 1. 收集所有感測器數據（安全執行）
                observations = self.safe_executor.execute_safe(
                    func=self.plugin_manager.observe_all_sensors,
                    component="Plugin Manager",
                    fallback_value=[]
                )
                
                # 更新 Plugin 健康狀態
                for obs in observations:
                    plugin_id = obs.get('plugin_id')
                    quality = obs.get('quality', 'ok')
                    self.health_monitor.update_plugin_health(
                        plugin_id=plugin_id,
                        is_healthy=(quality in ['ok', 'warning'])
                    )
                
                # 2. 記錄到緩衝區
                self.observation_buffer.extend(observations)
                
                # 3. 持久化儲存（批次，每10筆或每次都存）
                if len(self.observation_buffer) >= 10:
                    stored = self.data_persistence.store_observations_batch(
                        observations=self.observation_buffer[-10:],
                        node_id=self.node_id
                    )
                    if stored > 0:
                        print(f"[Runtime] Persisted {stored} observations to database")
                
                # 4. 評估 Policy（安全執行）
                commands = self.safe_executor.execute_safe(
                    func=self.policy_engine.evaluate,
                    component="Policy Engine",
                    fallback_value=[],
                    observations=observations
                )
                
                # 5. 執行命令（逐一安全執行）
                for cmd in commands:
                    target = cmd.get('target_plugin')
                    command = cmd.get('command')
                    params = cmd.get('params', {})
                    
                    success = self.safe_executor.execute_safe(
                        func=self.plugin_manager.execute_command,
                        component=f"Plugin:{target}",
                        fallback_value=False,
                        plugin_id=target,
                        command=command,
                        params=params
                    )
                    
                    # 更新健康狀態
                    self.health_monitor.update_plugin_health(
                        plugin_id=target,
                        is_healthy=success,
                        error_message=None if success else f"Command '{command}' failed"
                    )
                    
                    # 記錄命令執行
                    self.data_persistence.store_command(
                        command=cmd,
                        node_id=self.node_id,
                        success=success,
                        error_message=None if success else "Execution failed"
                    )
                
                # 6. 顯示當前狀態（每 5 秒顯示一次）
                current_time = datetime.now()
                if current_time.second % 10 == 0:  # 改為 10 秒避免重複
                    self._display_status(observations)
                    
                    # 顯示系統健康狀態
                    if current_time.second % 30 == 0:  # 每 30 秒顯示健康狀態
                        health = self.health_monitor.get_system_health()
                        print(f"[Runtime] System Health: {health['system_status']} "
                              f"(H:{health['healthy']}, D:{health['degraded']}, U:{health['unhealthy']})")
                
                # 7. 等待下一個週期
                time.sleep(2)
                
        except KeyboardInterrupt:
            print("\n[Runtime] Shutting down...")
            self.shutdown()
        except Exception as e:
            self.error_handler.log_error(
                severity=Severity.CRITICAL,
                component="Runtime",
                message="Fatal error in main loop",
                exception=e
            )
            self.shutdown()
    
    def _display_status(self, observations: List[Dict[str, Any]]):
        """顯示當前狀態"""
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Current Status:")
        
        for obs in observations:
            capability = obs.get('capability')
            value = obs.get('value')
            unit = obs.get('unit')
            quality = obs.get('quality')
            
            status_icon = "✓" if quality == "ok" else "⚠" if quality == "warning" else "✗"
            print(f"  {status_icon} {capability.capitalize()}: {value} {unit} [{quality}]")
        
        # 顯示致動器狀態
        fan = self.plugin_manager.get_plugin('fan_1')
        led = self.plugin_manager.get_plugin('status_led')
        
        if fan:
            print(f"  → Fan Speed: {fan.get_speed()}%")
        if led:
            print(f"  → LED Mode: {led.get_mode()}")
    
    def _reporting_loop(self):
        """上報執行緒"""
        interval = self.reporting_config.get('interval', 5)
        central_url = self.reporting_config.get('central_url', '')
        
        if not central_url:
            print("[Runtime] Central URL not configured, reporting disabled")
            return
        
        print(f"[Runtime] Reporting to {central_url} every {interval}s")
        
        while self.is_running:
            try:
                time.sleep(interval)
                
                if self.observation_buffer:
                    # 準備上報數據
                    data = {
                        'node_id': self.node_id,
                        'timestamp': datetime.utcnow().isoformat(),
                        'observations': self.observation_buffer[-10:],  # 最近 10 筆
                        'plugin_status': self.plugin_manager.get_status_all()
                    }
                    
                    # 發送到 Central
                    response = requests.post(
                        f"{central_url}/api/nodes/report",
                        json=data,
                        timeout=5
                    )
                    
                    if response.status_code == 200:
                        # 清空已上報的數據
                        self.observation_buffer = self.observation_buffer[-10:]
                    
            except Exception as e:
                # 靜默失敗，不中斷主程式
                pass
    
    def shutdown(self):
        """關閉系統（增強版）"""
        print("[Runtime] Shutting down all plugins...")
        self.is_running = False
        
        # 最後一次持久化
        if self.observation_buffer:
            stored = self.data_persistence.store_observations_batch(
                observations=self.observation_buffer,
                node_id=self.node_id
            )
            print(f"[Runtime] Final persist: {stored} observations saved")
        
        # 記錄系統關閉事件
        self.data_persistence.store_event(
            node_id=self.node_id,
            event_type="SYSTEM_SHUTDOWN",
            severity="INFO",
            message="Host Runtime shutdown",
            details=self.health_monitor.get_system_health()
        )
        
        # 顯示最終健康報告
        health = self.health_monitor.get_system_health()
        print(f"[Runtime] Final Health: {health['system_status']}")
        
        # 顯示資料庫統計
        db_stats = self.data_persistence.get_database_size()
        print(f"[Runtime] Database: {db_stats.get('observations_count', 0)} observations, "
              f"{db_stats.get('size_mb', 0)} MB")
        
        # 關閉所有 Plugin
        self.plugin_manager.shutdown_all()
        print("[Runtime] System shutdown complete")


def main():
    """主程式入口"""
    runtime = HostRuntime()
    
    if runtime.initialize():
        runtime.run()
    else:
        print("[Runtime] Initialization failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
