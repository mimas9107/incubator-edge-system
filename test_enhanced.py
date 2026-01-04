"""
測試增強功能
- 規則衝突解決
- 資料持久化
- 錯誤處理與健康監控
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from node.policy_engine import PolicyEngine
from node.data_persistence import DataPersistence
from node.error_handling import ErrorHandler, HealthMonitor, Severity
from datetime import datetime


def test_conflict_resolution():
    """測試規則衝突解決"""
    print("="*60)
    print("測試 1: 規則衝突解決")
    print("="*60)
    
    policy_path = os.path.join(os.path.dirname(__file__), "config/policy.yaml")
    engine = PolicyEngine(policy_path)
    
    if not engine.load_policy():
        print("✗ Policy 載入失敗")
        return False
    
    # 模擬同時觸發多條規則的情況
    observations = [
        {
            "plugin_id": "temp_sensor_1",
            "capability": "temperature",
            "value": 38.5,  # 超過 critical 閾值
            "unit": "celsius"
        },
        {
            "plugin_id": "humidity_sensor_1",
            "capability": "humidity",
            "value": 70.0,  # 超過 high 閾值
            "unit": "percent"
        }
    ]
    
    commands = engine.evaluate(observations)
    
    print(f"\n觀測數據:")
    print(f"  - 溫度: 38.5°C (critical)")
    print(f"  - 濕度: 70% (high)")
    
    print(f"\n產生的命令（衝突已解決）:")
    for cmd in commands:
        print(f"  → {cmd['target_plugin']}: {cmd['command']} = {cmd['params']['value']}")
        print(f"     (來自規則: {cmd['rule_name']}, 優先級: {cmd['priority']})")
    
    # 驗證：fan 應該只有一個命令（高優先級）
    fan_commands = [c for c in commands if c['target_plugin'] == 'fan']
    if len(fan_commands) == 1:
        print(f"\n✓ 衝突解決成功：fan 只有一個命令")
        return True
    else:
        print(f"\n✗ 衝突解決失敗：fan 有 {len(fan_commands)} 個命令")
        return False


def test_data_persistence():
    """測試資料持久化"""
    print("\n" + "="*60)
    print("測試 2: 資料持久化")
    print("="*60)
    
    # 使用測試資料庫
    db_path = "test_observations.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    persistence = DataPersistence(db_path)
    
    # 測試儲存單筆觀測
    obs1 = {
        "plugin_id": "temp_sensor_1",
        "capability": "temperature",
        "timestamp": datetime.utcnow().isoformat(),
        "value": 37.2,
        "unit": "celsius",
        "quality": "ok"
    }
    
    success = persistence.store_observation(obs1, node_id="test-node-01")
    print(f"\n儲存單筆觀測: {'✓' if success else '✗'}")
    
    # 測試批次儲存
    observations = [
        {
            "plugin_id": "temp_sensor_1",
            "capability": "temperature",
            "timestamp": datetime.utcnow().isoformat(),
            "value": 37.0 + i * 0.1,
            "unit": "celsius",
            "quality": "ok"
        }
        for i in range(10)
    ]
    
    count = persistence.store_observations_batch(observations, node_id="test-node-01")
    print(f"批次儲存: {count}/10 筆成功")
    
    # 測試查詢
    results = persistence.query_observations(
        node_id="test-node-01",
        capability="temperature",
        limit=5
    )
    print(f"查詢結果: {len(results)} 筆")
    
    # 測試統計
    stats = persistence.get_statistics(
        node_id="test-node-01",
        capability="temperature",
        hours=1
    )
    print(f"\n統計資訊:")
    print(f"  - 總數: {stats.get('count', 0)}")
    print(f"  - 平均: {stats.get('average', 0)}")
    print(f"  - 最小: {stats.get('minimum', 0)}")
    print(f"  - 最大: {stats.get('maximum', 0)}")
    
    # 測試資料庫大小
    db_stats = persistence.get_database_size()
    print(f"\n資料庫大小: {db_stats.get('size_mb', 0)} MB")
    print(f"  - 觀測記錄: {db_stats.get('observations_count', 0)}")
    
    # 清理測試資料庫
    os.remove(db_path)
    
    return success and count == 10


def test_error_handling():
    """測試錯誤處理"""
    print("\n" + "="*60)
    print("測試 3: 錯誤處理與健康監控")
    print("="*60)
    
    error_handler = ErrorHandler()
    health_monitor = HealthMonitor(error_handler)
    
    # 測試記錄各種等級的錯誤
    print("\n記錄不同嚴重程度的錯誤:")
    error_handler.log_error(
        severity=Severity.INFO,
        component="TestComponent",
        message="這是一個資訊訊息"
    )
    
    error_handler.log_error(
        severity=Severity.WARNING,
        component="TestComponent",
        message="這是一個警告"
    )
    
    error_handler.log_error(
        severity=Severity.ERROR,
        component="TestComponent",
        message="這是一個錯誤"
    )
    
    # 測試健康監控
    print("\n測試健康監控:")
    
    # 模擬 Plugin 正常
    health_monitor.update_plugin_health("temp_sensor_1", is_healthy=True)
    print("  ✓ temp_sensor_1: HEALTHY")
    
    # 模擬 Plugin 失敗一次
    health_monitor.update_plugin_health("fan_1", is_healthy=False, 
                                       error_message="Communication timeout")
    health = health_monitor.get_plugin_health("fan_1")
    print(f"  ⚠ fan_1: {health['status'].value} (失敗 {health['consecutive_failures']} 次)")
    
    # 模擬連續失敗
    for i in range(3):
        health_monitor.update_plugin_health("fan_1", is_healthy=False,
                                           error_message="Still failing")
    
    health = health_monitor.get_plugin_health("fan_1")
    print(f"  ❌ fan_1: {health['status'].value} (連續失敗 {health['consecutive_failures']} 次)")
    
    # 檢查系統健康
    system_health = health_monitor.get_system_health()
    print(f"\n系統健康狀態: {system_health['system_status']}")
    print(f"  - 健康: {system_health['healthy']}")
    print(f"  - 降級: {system_health['degraded']}")
    print(f"  - 不健康: {system_health['unhealthy']}")
    
    # 檢查關鍵 Plugin
    should_continue = health_monitor.should_continue_operation()
    print(f"\n系統可繼續運作: {'✓' if should_continue else '✗'}")
    
    return True


def main():
    """主測試函數"""
    print("="*60)
    print("增強功能測試")
    print("="*60)
    
    tests = [
        ("規則衝突解決", test_conflict_resolution),
        ("資料持久化", test_data_persistence),
        ("錯誤處理", test_error_handling),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n測試 '{name}' 發生例外: {e}")
            import traceback
            traceback.print_exc()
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
        print("\n🎉 所有增強功能測試通過！")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 個測試失敗")
        return 1


if __name__ == "__main__":
    sys.exit(main())
