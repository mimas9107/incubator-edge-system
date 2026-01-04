"""
Plugin Manager
管理所有 Plugin 的生命週期
"""
from typing import Dict, Any, Optional, List
import importlib
import sys
from pathlib import Path


class PluginManager:
    """Plugin 管理器"""
    
    def __init__(self):
        self.plugins: Dict[str, Any] = {}
        self.plugin_configs: Dict[str, Dict] = {}
        
    def register_plugin(self, plugin_type: str, plugin_id: str, 
                       plugin_class: str, config: Dict[str, Any]) -> bool:
        """
        註冊並初始化 Plugin
        
        Args:
            plugin_type: sensing, actuator, ui
            plugin_id: 唯一識別碼
            plugin_class: Plugin 類別名稱
            config: 配置參數
        """
        try:
            # 動態載入 Plugin 類別
            module_path = self._get_module_path(plugin_type, plugin_class)
            module = importlib.import_module(module_path)
            
            # 取得類別
            class_name = self._get_class_name(plugin_class)
            plugin_cls = getattr(module, class_name)
            
            # 建立實例
            plugin_instance = plugin_cls(plugin_id, config)
            
            # 初始化
            if plugin_instance.initialize(config):
                self.plugins[plugin_id] = plugin_instance
                self.plugin_configs[plugin_id] = {
                    'type': plugin_type,
                    'class': plugin_class,
                    'config': config
                }
                print(f"[PluginManager] Registered plugin: {plugin_id} ({plugin_class})")
                return True
            else:
                print(f"[PluginManager] Failed to initialize plugin: {plugin_id}")
                return False
                
        except Exception as e:
            print(f"[PluginManager] Error registering plugin {plugin_id}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def start_all(self) -> bool:
        """啟動所有 Plugin"""
        success = True
        for plugin_id, plugin in self.plugins.items():
            if not plugin.start():
                print(f"[PluginManager] Failed to start plugin: {plugin_id}")
                success = False
        return success
    
    def start_plugin(self, plugin_id: str) -> bool:
        """啟動指定 Plugin"""
        if plugin_id in self.plugins:
            return self.plugins[plugin_id].start()
        return False
    
    def stop_plugin(self, plugin_id: str) -> bool:
        """停止指定 Plugin"""
        if plugin_id in self.plugins:
            return self.plugins[plugin_id].shutdown()
        return False
    
    def get_plugin(self, plugin_id: str) -> Optional[Any]:
        """取得 Plugin 實例"""
        return self.plugins.get(plugin_id)
    
    def get_all_plugins(self) -> Dict[str, Any]:
        """取得所有 Plugin"""
        return self.plugins
    
    def get_sensors(self) -> List[Any]:
        """取得所有感測器 Plugin"""
        sensors = []
        for plugin_id, config in self.plugin_configs.items():
            if config['type'] == 'sensing':
                sensors.append(self.plugins[plugin_id])
        return sensors
    
    def get_actuators(self) -> List[Any]:
        """取得所有致動器 Plugin"""
        actuators = []
        for plugin_id, config in self.plugin_configs.items():
            if config['type'] == 'actuator':
                actuators.append(self.plugins[plugin_id])
        return actuators
    
    def observe_all_sensors(self) -> List[Dict[str, Any]]:
        """收集所有感測器數據"""
        observations = []
        for sensor in self.get_sensors():
            obs = sensor.observe()
            if obs:
                observations.append(obs)
        return observations
    
    def execute_command(self, plugin_id: str, command: str, 
                       params: Dict[str, Any]) -> bool:
        """對指定 Plugin 執行命令"""
        if plugin_id in self.plugins:
            return self.plugins[plugin_id].execute(command, params)
        return False
    
    def shutdown_all(self) -> bool:
        """關閉所有 Plugin"""
        success = True
        for plugin_id, plugin in self.plugins.items():
            if not plugin.shutdown():
                print(f"[PluginManager] Failed to shutdown plugin: {plugin_id}")
                success = False
        return success
    
    def get_status_all(self) -> Dict[str, Dict[str, Any]]:
        """取得所有 Plugin 狀態"""
        status = {}
        for plugin_id, plugin in self.plugins.items():
            status[plugin_id] = plugin.get_status()
        return status
    
    @staticmethod
    def _get_module_path(plugin_type: str, plugin_class: str) -> str:
        """取得模組路徑"""
        type_map = {
            'sensing': 'plugins.sensors',
            'actuator': 'plugins.actuators',
            'ui': 'plugins.display'
        }
        base_path = type_map.get(plugin_type, 'plugins')
        return f"{base_path}.{plugin_class}"
    
    @staticmethod
    def _get_class_name(plugin_class: str) -> str:
        """轉換為類別名稱（PascalCase）"""
        # temperature_sensor -> TemperatureSensorPlugin
        parts = plugin_class.split('_')
        class_name = ''.join(word.capitalize() for word in parts) + 'Plugin'
        return class_name
