"""
LCD Display Plugin
模擬 I2C LCD 顯示器 (2x16)
"""
import time
from typing import Dict, Any, Optional, List
from plugins.base_plugin import PluginInterface


class LcdDisplayPlugin(PluginInterface):
    """LCD 顯示器 Plugin"""
    
    def __init__(self, plugin_id: str, config: Dict[str, Any]):
        super().__init__(plugin_id, config)
        self.interface = config.get('interface', 'i2c')
        self.rows = config.get('rows', 2)
        self.cols = config.get('cols', 16)
        
        self.display_buffer: List[str] = [''] * self.rows
        self.last_update = ""
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """初始化 LCD"""
        try:
            print(f"[{self.plugin_id}] Initializing LCD {self.rows}x{self.cols} on {self.interface}")
            time.sleep(0.1)
            self.clear()
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def start(self) -> bool:
        """啟動 LCD"""
        try:
            self.is_running = True
            print(f"[{self.plugin_id}] LCD started")
            self.display_text("System Ready", row=0)
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def observe(self) -> Optional[Dict[str, Any]]:
        """回報 LCD 狀態"""
        if not self.is_running:
            return None
        
        return self._create_observation(
            capability="lcd_display",
            value=self.display_buffer,
            unit="text",
            quality="ok"
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> bool:
        """執行 LCD 控制命令"""
        if not self.is_running:
            return False
        
        try:
            if command == "display":
                text = params.get('value', '')
                row = params.get('row', 0)
                return self.display_text(text, row)
            
            elif command == "clear":
                return self.clear()
            
            elif command == "update_status":
                # 顯示溫度和濕度
                temp = params.get('temperature', 0)
                humidity = params.get('humidity', 0)
                self.display_text(f"T:{temp:.1f}C H:{humidity:.0f}%", row=0)
                return True
            
            else:
                self.last_error = f"Unknown command: {command}"
                return False
                
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def display_text(self, text: str, row: int = 0) -> bool:
        """在指定行顯示文字"""
        try:
            if row >= self.rows:
                return False
            
            # 截斷或填充文字
            text = text[:self.cols].ljust(self.cols)
            self.display_buffer[row] = text
            self.last_update = text.strip()
            
            print(f"[{self.plugin_id}] Row {row}: '{text.strip()}'")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def clear(self) -> bool:
        """清除顯示"""
        try:
            self.display_buffer = [' ' * self.cols] * self.rows
            print(f"[{self.plugin_id}] Display cleared")
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def shutdown(self) -> bool:
        """關閉 LCD"""
        self.clear()
        self.is_running = False
        print(f"[{self.plugin_id}] LCD shutdown")
        return True
    
    def get_display_content(self) -> List[str]:
        """取得顯示內容"""
        return self.display_buffer
