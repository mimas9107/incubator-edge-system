"""
Temperature Sensor Plugin
模擬 I2C 溫度感測器
"""
import random
import time
from typing import Dict, Any, Optional
from plugins.base_plugin import PluginInterface


class TemperatureSensorPlugin(PluginInterface):
    """溫度感測器 Plugin"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        super().__init__(plugin_id, config)
        self.unit = config.get('unit', 'celsius')
        self.interface = config.get('interface', 'i2c')
        
        # 模擬參數
        self.base_temp = 37.0
        self.variation = 0.5
        self.trend = 0.0
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """初始化感測器"""
        try:
            print(f"[{self.plugin_id}] Initializing temperature sensor on {self.interface}")
            # 模擬硬體初始化
            time.sleep(0.1)
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def start(self) -> bool:
        """啟動感測器"""
        try:
            self.is_running = True
            print(f"[{self.plugin_id}] Temperature sensor started")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def observe(self) -> Optional[Dict[str, Any]]:
        """讀取溫度"""
        if not self.is_running:
            return None
        
        try:
            # 模擬真實感測器的漂移和變化
            self.trend += random.uniform(-0.05, 0.05)
            self.trend = max(-0.3, min(0.3, self.trend))  # 限制趨勢範圍
            
            noise = random.uniform(-self.variation, self.variation)
            temperature = self.base_temp + self.trend + noise
            
            # 判斷質量
            quality = "ok"
            if temperature > 38.5 or temperature < 36.0:
                quality = "error"
            elif temperature > 38.0 or temperature < 36.3:
                quality = "warning"
            
            return self._create_observation(
                capability="temperature",
                value=round(temperature, 2),
                unit=self.unit,
                quality=quality
            )
        except Exception as e:
            self.last_error = str(e)
            return None
    
    def execute(self, command: str, params: Dict[str, Any]) -> bool:
        """感測器不執行命令"""
        return False
    
    def shutdown(self) -> bool:
        """關閉感測器"""
        self.is_running = False
        print(f"[{self.plugin_id}] Temperature sensor shutdown")
        return True
    
    def set_simulation_params(self, base_temp: float, variation: float):
        """設定模擬參數（用於展示）"""
        self.base_temp = base_temp
        self.variation = variation
