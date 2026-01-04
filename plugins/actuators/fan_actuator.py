"""
Fan Actuator Plugin
模擬 GPIO PWM 風扇控制
"""
import time
from typing import Dict, Any, Optional
from plugins.base_plugin import PluginInterface


class FanActuatorPlugin(PluginInterface):
    """風扇致動器 Plugin"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        super().__init__(plugin_id, config)
        self.interface = config.get('interface', 'gpio')
        self.control_mode = config.get('control_mode', 'pwm')
        self.pwm_range = config.get('pwm_range', [0, 100])
        
        self.current_pwm = 0
        self.target_pwm = 0
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """初始化風扇控制"""
        try:
            print(f"[{self.plugin_id}] Initializing fan on {self.interface}")
            print(f"[{self.plugin_id}] PWM range: {self.pwm_range}")
            time.sleep(0.1)
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def start(self) -> bool:
        """啟動風扇控制"""
        try:
            self.is_running = True
            self.current_pwm = 0
            print(f"[{self.plugin_id}] Fan controller started")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def observe(self) -> Optional[Dict[str, Any]]:
        """回報風扇狀態"""
        if not self.is_running:
            return None
        
        return self._create_observation(
            capability="fan_speed",
            value=self.current_pwm,
            unit="percent",
            quality="ok"
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> bool:
        """執行風扇控制命令"""
        if not self.is_running:
            return False
        
        try:
            if command == "set_pwm":
                value = params.get('value', 0)
                self.target_pwm = max(self.pwm_range[0], 
                                     min(self.pwm_range[1], value))
                
                # 模擬平滑過渡
                self.current_pwm = self.target_pwm
                
                print(f"[{self.plugin_id}] Fan PWM set to {self.current_pwm}%")
                return True
            
            elif command == "stop":
                self.current_pwm = 0
                self.target_pwm = 0
                print(f"[{self.plugin_id}] Fan stopped")
                return True
            
            else:
                self.last_error = f"Unknown command: {command}"
                return False
                
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def shutdown(self) -> bool:
        """關閉風扇"""
        self.current_pwm = 0
        self.target_pwm = 0
        self.is_running = False
        print(f"[{self.plugin_id}] Fan shutdown")
        return True
    
    def get_speed(self) -> int:
        """取得當前轉速"""
        return self.current_pwm
