"""
Error Handling & Health Check Module
增強的錯誤處理與健康檢查機制
"""
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum
import traceback


class Severity(Enum):
    """嚴重程度"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class PluginHealth(Enum):
    """Plugin 健康狀態"""
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNHEALTHY = "UNHEALTHY"
    UNKNOWN = "UNKNOWN"


class ErrorHandler:
    """錯誤處理器"""
    
    def __init__(self):
        self.errors = []
        self.max_errors = 100  # 保留最近100個錯誤
        self.error_callbacks = []  # 錯誤回調函數
    
    def log_error(self, severity: Severity, component: str, message: str, 
                  exception: Exception = None, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        記錄錯誤
        
        Args:
            severity: 嚴重程度
            component: 組件名稱
            message: 錯誤訊息
            exception: 例外物件
            context: 額外上下文資訊
        """
        error_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'severity': severity.value,
            'component': component,
            'message': message,
            'exception_type': type(exception).__name__ if exception else None,
            'exception_message': str(exception) if exception else None,
            'traceback': traceback.format_exc() if exception else None,
            'context': context or {}
        }
        
        # 添加到錯誤列表
        self.errors.append(error_entry)
        
        # 限制錯誤列表大小
        if len(self.errors) > self.max_errors:
            self.errors = self.errors[-self.max_errors:]
        
        # 輸出到 console
        self._print_error(error_entry)
        
        # 觸發回調
        for callback in self.error_callbacks:
            try:
                callback(error_entry)
            except:
                pass  # 不讓回調錯誤影響主流程
        
        return error_entry
    
    def _print_error(self, error: Dict[str, Any]):
        """格式化輸出錯誤"""
        severity = error['severity']
        component = error['component']
        message = error['message']
        
        # 根據嚴重程度使用不同符號
        symbol = {
            'DEBUG': '🔍',
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'ERROR': '❌',
            'CRITICAL': '🔥'
        }.get(severity, '•')
        
        print(f"[{severity}] {symbol} [{component}] {message}")
        
        if error['exception_message']:
            print(f"  Exception: {error['exception_type']}: {error['exception_message']}")
    
    def register_callback(self, callback: Callable):
        """註冊錯誤回調函數（例如：發送告警）"""
        self.error_callbacks.append(callback)
    
    def get_recent_errors(self, severity: Optional[Severity] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """取得最近的錯誤"""
        errors = self.errors
        
        if severity:
            errors = [e for e in errors if e['severity'] == severity.value]
        
        return errors[-limit:]
    
    def clear_errors(self):
        """清除錯誤記錄"""
        self.errors = []


class HealthMonitor:
    """健康監控器"""
    
    # 定義關鍵 Plugin（必須正常運作）
    CRITICAL_PLUGINS = [
        'temp_sensor_1',
        'humidity_sensor_1',
        'fan_1'
    ]
    
    def __init__(self, error_handler: ErrorHandler):
        self.error_handler = error_handler
        self.plugin_health = {}
        self.last_check_time = {}
        self.failure_counts = {}
        
        # 健康檢查配置
        self.health_check_interval = 10  # 秒
        self.max_failures_before_unhealthy = 3
    
    def update_plugin_health(self, plugin_id: str, is_healthy: bool, 
                            error_message: str = None):
        """
        更新 Plugin 健康狀態
        
        Args:
            plugin_id: Plugin ID
            is_healthy: 是否健康
            error_message: 錯誤訊息（如果不健康）
        """
        now = datetime.utcnow()
        
        if is_healthy:
            # 健康：重置失敗計數
            self.failure_counts[plugin_id] = 0
            self.plugin_health[plugin_id] = {
                'status': PluginHealth.HEALTHY,
                'last_success': now.isoformat(),
                'last_error': self.plugin_health.get(plugin_id, {}).get('last_error'),
                'consecutive_failures': 0
            }
        else:
            # 不健康：增加失敗計數
            self.failure_counts[plugin_id] = self.failure_counts.get(plugin_id, 0) + 1
            consecutive_failures = self.failure_counts[plugin_id]
            
            # 判斷狀態
            if consecutive_failures >= self.max_failures_before_unhealthy:
                status = PluginHealth.UNHEALTHY
                severity = Severity.CRITICAL if plugin_id in self.CRITICAL_PLUGINS else Severity.ERROR
            else:
                status = PluginHealth.DEGRADED
                severity = Severity.WARNING
            
            self.plugin_health[plugin_id] = {
                'status': status,
                'last_success': self.plugin_health.get(plugin_id, {}).get('last_success'),
                'last_error': now.isoformat(),
                'consecutive_failures': consecutive_failures,
                'error_message': error_message
            }
            
            # 記錄錯誤
            self.error_handler.log_error(
                severity=severity,
                component=plugin_id,
                message=f"Plugin unhealthy: {error_message or 'Unknown error'}",
                context={'consecutive_failures': consecutive_failures}
            )
            
            # 關鍵 Plugin 失敗時發出警告
            if plugin_id in self.CRITICAL_PLUGINS and status == PluginHealth.UNHEALTHY:
                self.error_handler.log_error(
                    severity=Severity.CRITICAL,
                    component="HealthMonitor",
                    message=f"CRITICAL: Essential plugin '{plugin_id}' is UNHEALTHY!",
                    context={'plugin_health': self.plugin_health[plugin_id]}
                )
        
        self.last_check_time[plugin_id] = now
    
    def get_plugin_health(self, plugin_id: str) -> Dict[str, Any]:
        """取得 Plugin 健康狀態"""
        return self.plugin_health.get(plugin_id, {
            'status': PluginHealth.UNKNOWN,
            'last_success': None,
            'last_error': None,
            'consecutive_failures': 0
        })
    
    def get_system_health(self) -> Dict[str, Any]:
        """
        取得系統整體健康狀態
        
        Returns:
            系統健康報告
        """
        total_plugins = len(self.plugin_health)
        healthy = sum(1 for p in self.plugin_health.values() if p['status'] == PluginHealth.HEALTHY)
        degraded = sum(1 for p in self.plugin_health.values() if p['status'] == PluginHealth.DEGRADED)
        unhealthy = sum(1 for p in self.plugin_health.values() if p['status'] == PluginHealth.UNHEALTHY)
        
        # 檢查關鍵 Plugin
        critical_unhealthy = [
            pid for pid in self.CRITICAL_PLUGINS 
            if self.plugin_health.get(pid, {}).get('status') == PluginHealth.UNHEALTHY
        ]
        
        # 判斷系統狀態
        if critical_unhealthy:
            system_status = "CRITICAL"
        elif unhealthy > 0:
            system_status = "UNHEALTHY"
        elif degraded > 0:
            system_status = "DEGRADED"
        else:
            system_status = "HEALTHY"
        
        return {
            'system_status': system_status,
            'total_plugins': total_plugins,
            'healthy': healthy,
            'degraded': degraded,
            'unhealthy': unhealthy,
            'critical_failures': critical_unhealthy,
            'plugin_details': self.plugin_health,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def check_critical_plugins(self) -> bool:
        """
        檢查關鍵 Plugin 是否都正常
        
        Returns:
            True 如果所有關鍵 Plugin 都健康
        """
        for plugin_id in self.CRITICAL_PLUGINS:
            health = self.get_plugin_health(plugin_id)
            if health['status'] == PluginHealth.UNHEALTHY:
                return False
        return True
    
    def should_continue_operation(self) -> bool:
        """
        判斷系統是否應該繼續運作
        
        Returns:
            True 如果系統可以繼續運作
        """
        # 如果關鍵 Plugin 都失敗，系統應該停止
        return self.check_critical_plugins()


class SafeExecutor:
    """安全執行器（提供錯誤處理包裝）"""
    
    def __init__(self, error_handler: ErrorHandler):
        self.error_handler = error_handler
    
    def execute_safe(self, func: Callable, component: str, 
                    fallback_value: Any = None, **kwargs) -> Any:
        """
        安全執行函數（自動捕獲錯誤）
        
        Args:
            func: 要執行的函數
            component: 組件名稱
            fallback_value: 發生錯誤時的返回值
            **kwargs: 傳給函數的參數
        """
        try:
            return func(**kwargs)
        except Exception as e:
            self.error_handler.log_error(
                severity=Severity.ERROR,
                component=component,
                message=f"Error executing function '{func.__name__}'",
                exception=e,
                context={'kwargs': kwargs}
            )
            return fallback_value
    
    def execute_with_retry(self, func: Callable, component: str, 
                          max_retries: int = 3, retry_delay: float = 1.0, 
                          **kwargs) -> Optional[Any]:
        """
        執行函數並自動重試
        
        Args:
            func: 要執行的函數
            component: 組件名稱
            max_retries: 最大重試次數
            retry_delay: 重試延遲（秒）
            **kwargs: 傳給函數的參數
        """
        import time
        
        for attempt in range(max_retries):
            try:
                return func(**kwargs)
            except Exception as e:
                if attempt < max_retries - 1:
                    self.error_handler.log_error(
                        severity=Severity.WARNING,
                        component=component,
                        message=f"Attempt {attempt + 1}/{max_retries} failed, retrying...",
                        exception=e
                    )
                    time.sleep(retry_delay)
                else:
                    self.error_handler.log_error(
                        severity=Severity.ERROR,
                        component=component,
                        message=f"All {max_retries} attempts failed",
                        exception=e,
                        context={'kwargs': kwargs}
                    )
        
        return None
