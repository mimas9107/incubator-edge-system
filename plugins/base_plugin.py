"""
Plugin Base Interface
所有 Plugin 必須實作此介面
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime


class PluginInterface(ABC):
    """Plugin 基礎介面"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        self.plugin_id = plugin_id
        self.config = config
        self.is_running = False
        self.last_error: Optional[str] = None
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        初始化 Plugin
        Args:
            config: 配置參數
        Returns:
            bool: 初始化是否成功
        """
        pass
    
    @abstractmethod
    def start(self) -> bool:
        """
        啟動 Plugin
        Returns:
            bool: 啟動是否成功
        """
        pass
    
    @abstractmethod
    def observe(self) -> Optional[Dict[str, Any]]:
        """
        觀測並回傳數據（適用於感測器）
        Returns:
            Observation 或 Event 結構
        """
        pass
    
    @abstractmethod
    def execute(self, command: str, params: Dict[str, Any]) -> bool:
        """
        執行命令（適用於致動器）
        Args:
            command: 命令名稱
            params: 命令參數
        Returns:
            bool: 執行是否成功
        """
        pass
    
    @abstractmethod
    def shutdown(self) -> bool:
        """
        安全關閉 Plugin
        Returns:
            bool: 關閉是否成功
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """取得 Plugin 狀態"""
        return {
            "plugin_id": self.plugin_id,
            "is_running": self.is_running,
            "last_error": self.last_error,
            "config": self.config
        }
    
    def _create_observation(self, capability: str, value: Any, 
                          unit: str = "", quality: str = "ok") -> Dict[str, Any]:
        """建立標準 Observation 結構"""
        return {
            "plugin_id": self.plugin_id,
            "capability": capability,
            "timestamp": datetime.utcnow().isoformat(),
            "value": value,
            "unit": unit,
            "quality": quality
        }
    
    def _create_event(self, capability: str, event: str, 
                     confidence: float = 1.0) -> Dict[str, Any]:
        """建立標準 Event 結構"""
        return {
            "plugin_id": self.plugin_id,
            "capability": capability,
            "timestamp": datetime.utcnow().isoformat(),
            "event": event,
            "confidence": confidence
        }
