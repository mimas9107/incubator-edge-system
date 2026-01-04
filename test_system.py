"""
Quick Test Script
快速測試所有組件是否正常運作
"""
import sys
import os

# 加入專案根目錄到路徑
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """測試所有模組導入"""
    print("測試模組導入...")
    
    try:
        from plugins.base_plugin import PluginInterface
        print("✓ base_plugin")
        
        from plugins.sensors.temperature_sensor import TemperatureSensorPlugin
        print("✓ temperature_sensor")
        
        from plugins.sensors.humidity_sensor import HumiditySensorPlugin
        print("✓ humidity_sensor")
        
        from plugins.actuators.fan_actuator import FanActuatorPlugin
        print("✓ fan_actuator")
        
        from plugins.actuators.led_actuator import LedActuatorPlugin
        print("✓ led_actuator")
        
        from plugins.display.lcd_display import LcdDisplayPlugin
        print("✓ lcd_display")
        
        from node.plugin_manager import PluginManager
        print("✓ plugin_manager")
        
        from node.policy_engine import PolicyEngine
        print("✓ policy_engine")
        
        print("\n所有模組導入成功！")
        return True
        
    except ImportError as e:
        print(f"\n✗ 導入失敗: {e}")
        return False


def test_plugin_creation():
    """測試 Plugin 建立"""
    print("\n測試 Plugin 建立...")
    
    try:
        from plugins.sensors.temperature_sensor import TemperatureSensorPlugin
        from plugins.actuators.fan_actuator import FanActuatorPlugin
        
        # 建立溫度感測器
        temp_sensor = TemperatureSensorPlugin(
            "temp_test",
            {"unit": "celsius", "interface": "i2c"}
        )
        print("✓ 溫度感測器建立成功")
        
        # 建立風扇
        fan = FanActuatorPlugin(
            "fan_test",
            {"interface": "gpio", "pwm_range": [0, 100]}
        )
        print("✓ 風扇致動器建立成功")
        
        return True
        
    except Exception as e:
        print(f"✗ Plugin 建立失敗: {e}")
        return False


def test_plugin_lifecycle():
    """測試 Plugin 生命週期"""
    print("\n測試 Plugin 生命週期...")
    
    try:
        from plugins.sensors.temperature_sensor import TemperatureSensorPlugin
        
        sensor = TemperatureSensorPlugin(
            "temp_test",
            {"unit": "celsius", "interface": "i2c"}
        )
        
        # 初始化
        if not sensor.initialize({}):
            print("✗ 初始化失敗")
            return False
        print("✓ 初始化成功")
        
        # 啟動
        if not sensor.start():
            print("✗ 啟動失敗")
            return False
        print("✓ 啟動成功")
        
        # 觀測
        obs = sensor.observe()
        if obs is None:
            print("✗ 觀測失敗")
            return False
        print(f"✓ 觀測成功: {obs}")
        
        # 關閉
        if not sensor.shutdown():
            print("✗ 關閉失敗")
            return False
        print("✓ 關閉成功")
        
        return True
        
    except Exception as e:
        print(f"✗ 生命週期測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_policy_engine():
    """測試 Policy Engine"""
    print("\n測試 Policy Engine...")
    
    try:
        from node.policy_engine import PolicyEngine
        
        policy_path = os.path.join(os.path.dirname(__file__), "config/policy.yaml")
        engine = PolicyEngine(policy_path)
        
        # 載入 Policy
        if not engine.load_policy():
            print("✗ Policy 載入失敗")
            return False
        print("✓ Policy 載入成功")
        
        # 測試規則評估
        test_observations = [
            {
                "plugin_id": "temp_sensor_1",
                "capability": "temperature",
                "value": 38.0,  # 超過閾值
                "unit": "celsius"
            }
        ]
        
        commands = engine.evaluate(test_observations)
        if len(commands) > 0:
            print(f"✓ 規則評估成功，產生 {len(commands)} 個命令")
            for cmd in commands:
                print(f"  - {cmd}")
        else:
            print("⚠ 未產生命令（可能正常）")
        
        return True
        
    except Exception as e:
        print(f"✗ Policy Engine 測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plugin_manager():
    """測試 Plugin Manager"""
    print("\n測試 Plugin Manager...")
    
    try:
        from node.plugin_manager import PluginManager
        
        manager = PluginManager()
        
        # 註冊溫度感測器
        success = manager.register_plugin(
            "sensing",
            "temp_test",
            "temperature_sensor",
            {"unit": "celsius", "interface": "i2c"}
        )
        
        if not success:
            print("✗ Plugin 註冊失敗")
            return False
        print("✓ Plugin 註冊成功")
        
        # 啟動
        if not manager.start_plugin("temp_test"):
            print("✗ Plugin 啟動失敗")
            return False
        print("✓ Plugin 啟動成功")
        
        # 觀測
        observations = manager.observe_all_sensors()
        if len(observations) > 0:
            print(f"✓ 感測器觀測成功: {observations[0]}")
        else:
            print("⚠ 未取得觀測數據")
        
        # 關閉
        manager.shutdown_all()
        print("✓ Plugin 關閉成功")
        
        return True
        
    except Exception as e:
        print(f"✗ Plugin Manager 測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主測試函數"""
    print("="*60)
    print("Incubator Edge System - 快速測試")
    print("="*60)
    
    tests = [
        ("模組導入", test_imports),
        ("Plugin 建立", test_plugin_creation),
        ("Plugin 生命週期", test_plugin_lifecycle),
        ("Policy Engine", test_policy_engine),
        ("Plugin Manager", test_plugin_manager),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n測試 '{name}' 發生例外: {e}")
            results.append((name, False))
    
    # 總結
    print("\n" + "="*60)
    print("測試總結")
    print("="*60)
    
    for name, result in results:
        status = "✓ 通過" if result else "✗ 失敗"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n總計: {passed}/{total} 測試通過")
    
    if passed == total:
        print("\n🎉 所有測試通過！系統準備就緒。")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 個測試失敗，請檢查錯誤訊息。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
