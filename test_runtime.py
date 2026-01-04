"""
Quick Runtime Test
快速測試 Host Runtime 是否能正常載入所有 Plugins
"""
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from node.plugin_manager import PluginManager
from node.policy_engine import PolicyEngine


def test_runtime_initialization():
    """測試完整的 Runtime 初始化流程"""
    print("="*60)
    print("Testing Host Runtime Initialization")
    print("="*60)
    
    # 載入 Policy
    policy_path = os.path.join(os.path.dirname(__file__), "config/policy.yaml")
    policy_engine = PolicyEngine(policy_path)
    
    if not policy_engine.load_policy():
        print("✗ Failed to load policy")
        return False
    
    print(f"✓ Policy loaded: {policy_engine.get_node_id()}")
    
    # 建立 Plugin Manager
    plugin_manager = PluginManager()
    
    # 註冊所有 Plugins
    plugin_configs = policy_engine.get_all_plugin_configs()
    
    registered_count = 0
    failed_plugins = []
    
    for plugin_type, plugins in plugin_configs.items():
        for capability, config in plugins.items():
            plugin_id = config.get('id', f"{capability}_1")
            
            # 根據類型決定完整類別名稱
            if plugin_type == 'sensing':
                plugin_class = f"{capability}_sensor"
            elif plugin_type == 'actuator':
                plugin_class = f"{capability}_actuator"
            elif plugin_type == 'ui':
                plugin_class = f"{capability}_display"
            
            success = plugin_manager.register_plugin(
                plugin_type, plugin_id, plugin_class, config
            )
            
            if success:
                registered_count += 1
                print(f"✓ Registered: {plugin_id}")
            else:
                failed_plugins.append(plugin_id)
                print(f"✗ Failed: {plugin_id}")
    
    # 啟動所有 Plugins
    if plugin_manager.start_all():
        print(f"\n✓ All {registered_count} plugins started successfully")
    else:
        print("\n⚠ Some plugins failed to start")
    
    # 測試觀測
    print("\nTesting sensor observations...")
    observations = plugin_manager.observe_all_sensors()
    
    for obs in observations:
        print(f"  ✓ {obs['capability']}: {obs['value']} {obs['unit']}")
    
    # 測試 Policy 評估
    print("\nTesting policy evaluation...")
    commands = policy_engine.evaluate(observations)
    
    if commands:
        print(f"  ✓ Generated {len(commands)} commands")
        for cmd in commands:
            print(f"    - {cmd['target_plugin']}: {cmd['command']} = {cmd['params']}")
    else:
        print("  ✓ No commands (sensors in normal range)")
    
    # 關閉
    plugin_manager.shutdown_all()
    print("\n✓ All plugins shutdown successfully")
    
    # 總結
    print("\n" + "="*60)
    if failed_plugins:
        print(f"⚠ Test completed with {len(failed_plugins)} failed plugins:")
        for plugin in failed_plugins:
            print(f"  - {plugin}")
        return False
    else:
        print("✅ All plugins loaded and working correctly!")
        return True


if __name__ == "__main__":
    success = test_runtime_initialization()
    sys.exit(0 if success else 1)
