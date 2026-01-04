"""
Humidity Sensor Plugin
模擬 I2C 濕度感測器
"""
import random
import time
from typing import Dict, Any, Optional
from plugins.base_plugin import PluginInterface


class HumiditySensorPlugin(PluginInterface):
    """濕度感測器 Plugin"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        super().__init__(plugin_id, config)
        self.unit = config.get('unit', 'percent')
        self.interface = config.get('interface', 'i2c')
        
        # 模擬參數
        self.base_humidity = 60.0
        self.variation = 3.0
        self.trend = 0.0
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """初始化感測器"""
        try:
            print(f"[{self.plugin_id}] Initializing humidity sensor on {self.interface}")
            time.sleep(0.1)
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def start(self) -> bool:
        """啟動感測器"""
        try:
            self.is_running = True
            print(f"[{self.plugin_id}] Humidity sensor started")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def observe(self) -> Optional[Dict[str, Any]]:
        """讀取濕度"""
        if not self.is_running:
            return None
        
        try:
            # 模擬濕度變化
            self.trend += random.uniform(-0.2, 0.2)
            self.trend = max(-2.0, min(2.0, self.trend))
            
            noise = random.uniform(-self.variation, self.variation)
            humidity = self.base_humidity + self.trend + noise
            humidity = max(0, min(100, humidity))  # 限制在 0-100%
            
            # 判斷質量
            quality = "ok"
            if humidity > 70 or humidity < 45:
                quality = "warning"
            
            return self._create_observation(
                capability="humidity",
                value=round(humidity, 1),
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
        print(f"[{self.plugin_id}] Humidity sensor shutdown")
        return True
    
    def set_simulation_params(self, base_humidity: float, variation: float):
        """設定模擬參數（用於展示）"""
        self.base_humidity = base_humidity
        self.variation = variation
