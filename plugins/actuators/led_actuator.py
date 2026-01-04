"""
LED Actuator Plugin
模擬 GPIO LED 狀態指示器
"""
import time
from typing import Dict, Any, Optional
from plugins.base_plugin import PluginInterface


class LedActuatorPlugin(PluginInterface):
    """LED 致動器 Plugin"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        super().__init__(plugin_id, config)
        self.interface = config.get('interface', 'gpio')
        self.modes = config.get('modes', ['normal', 'warning', 'critical', 'off'])
        
        self.current_mode = 'off'
        self.blink_state = False
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """初始化 LED"""
        try:
            print(f"[{self.plugin_id}] Initializing LED on {self.interface}")
            print(f"[{self.plugin_id}] Available modes: {self.modes}")
            time.sleep(0.1)
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def start(self) -> bool:
        """啟動 LED 控制"""
        try:
            self.is_running = True
            self.current_mode = 'off'
            print(f"[{self.plugin_id}] LED controller started")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def observe(self) -> Optional[Dict[str, Any]]:
        """回報 LED 狀態"""
        if not self.is_running:
            return None
        
        return self._create_observation(
            capability="led_status",
            value=self.current_mode,
            unit="mode",
            quality="ok"
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> bool:
        """執行 LED 控制命令"""
        if not self.is_running:
            return False
        
        try:
            if command == "set_mode":
                mode = params.get('value', 'off')
                
                if mode not in self.modes:
                    self.last_error = f"Invalid mode: {mode}"
                    return False
                
                self.current_mode = mode
                print(f"[{self.plugin_id}] LED mode set to '{mode}'")
                return True
            
            elif command == "off":
                self.current_mode = 'off'
                print(f"[{self.plugin_id}] LED turned off")
                return True
            
            else:
                self.last_error = f"Unknown command: {command}"
                return False
                
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def shutdown(self) -> bool:
        """關閉 LED"""
        self.current_mode = 'off'
        self.is_running = False
        print(f"[{self.plugin_id}] LED shutdown")
        return True
    
    def get_mode(self) -> str:
        """取得當前模式"""
        return self.current_mode
    
    def get_color(self) -> str:
        """取得對應顏色（用於 UI 顯示）"""
        color_map = {
            'normal': 'green',
            'warning': 'yellow',
            'critical': 'red',
            'off': 'gray'
        }
        return color_map.get(self.current_mode, 'gray')
