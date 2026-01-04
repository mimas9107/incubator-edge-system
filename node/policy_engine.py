"""
Policy Engine
評估 Policy YAML 規則並產生控制命令
"""
from typing import Dict, Any, List, Optional
import yaml


class PolicyEngine:
    """Policy 評估引擎"""
    
    def __init__(self, policy_path: str):
        self.policy_path = policy_path
        self.policy: Dict[str, Any] = {}
        self.rules: List[Dict[str, Any]] = []
        self.targets: Dict[str, Dict[str, float]] = {}
        
    def load_policy(self) -> bool:
        """載入 Policy YAML"""
        try:
            with open(self.policy_path, 'r', encoding='utf-8') as f:
                self.policy = yaml.safe_load(f)
            
            self.rules = self.policy.get('spec', {}).get('rules', [])
            self.targets = self.policy.get('spec', {}).get('targets', {})
            
            # 按 priority 排序規則
            self.rules.sort(key=lambda r: r.get('priority', 999))
            
            print(f"[PolicyEngine] Loaded policy: {self.policy.get('metadata', {}).get('name')}")
            print(f"[PolicyEngine] Rules count: {len(self.rules)}")
            return True
            
        except Exception as e:
            print(f"[PolicyEngine] Error loading policy: {e}")
            return False
    
    def evaluate(self, observations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        評估觀測數據並產生命令（支援複合條件與衝突解決）
        
        Args:
            observations: 感測器觀測數據列表
            
        Returns:
            commands: 命令列表（已解決衝突）
        """
        all_commands = []
        matched_rules = []
        
        # 建立感測器數據映射
        sensor_data = {}
        for obs in observations:
            capability = obs.get('capability')
            if capability:
                sensor_data[capability] = obs
        
        # 評估所有規則（改為 all-match）
        for rule in self.rules:
            # 支援單一條件或複合條件
            when_clause = rule.get('when', {})
            
            # 檢查是否為複合條件（list 格式）
            if isinstance(when_clause, list):
                # 複合條件：所有條件都要滿足 (AND)
                if all(self._evaluate_condition(cond, sensor_data) for cond in when_clause):
                    rule_commands = self._generate_commands(rule.get('then', []), rule)
                    all_commands.extend(rule_commands)
                    matched_rules.append(rule.get('name'))
            else:
                # 單一條件
                if self._evaluate_condition(when_clause, sensor_data):
                    rule_commands = self._generate_commands(rule.get('then', []), rule)
                    all_commands.extend(rule_commands)
                    matched_rules.append(rule.get('name'))
        
        # 衝突解決：同一 plugin 的命令，取優先級最高的
        resolved_commands = self._resolve_conflicts(all_commands)
        
        if matched_rules:
            print(f"[PolicyEngine] Matched rules: {', '.join(matched_rules)}")
        
        return resolved_commands
    
    def _evaluate_condition(self, condition: Dict[str, Any], 
                          sensor_data: Dict[str, Dict[str, Any]]) -> bool:
        """評估單一條件"""
        try:
            sensor = condition.get('sensor')
            if sensor not in sensor_data:
                return False
            
            value = sensor_data[sensor].get('value')
            condition_type = condition.get('condition')
            threshold = condition.get('threshold')
            
            if condition_type == 'value_gt':
                return value > threshold
            elif condition_type == 'value_lt':
                return value < threshold
            elif condition_type == 'value_between':
                return threshold[0] <= value <= threshold[1]
            elif condition_type == 'value_eq':
                return value == threshold
            else:
                return False
                
        except Exception as e:
            print(f"[PolicyEngine] Error evaluating condition: {e}")
            return False
    
    def _generate_commands(self, actions: List[Dict[str, Any]], rule: Dict[str, Any]) -> List[Dict[str, Any]]:
        """根據 action 產生命令（包含優先級資訊）"""
        commands = []
        rule_priority = rule.get('priority', 999)
        
        for action in actions:
            plugin = action.get('plugin') or action.get('actuator')
            command = action.get('action')
            value = action.get('value')
            
            cmd = {
                'target_plugin': plugin,
                'command': command,
                'params': {'value': value},
                'priority': rule_priority,  # 記錄優先級用於衝突解決
                'rule_name': rule.get('name', 'unknown')
            }
            commands.append(cmd)
        
        return commands
    
    def _resolve_conflicts(self, commands: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        解決命令衝突：同一 plugin 只保留優先級最高的命令
        
        Args:
            commands: 原始命令列表
            
        Returns:
            resolved_commands: 解決衝突後的命令列表
        """
        if not commands:
            return []
        
        # 按 plugin 分組
        plugin_commands = {}
        for cmd in commands:
            target = cmd['target_plugin']
            if target not in plugin_commands:
                plugin_commands[target] = []
            plugin_commands[target].append(cmd)
        
        # 每個 plugin 選擇優先級最高的命令
        resolved = []
        for target, cmds in plugin_commands.items():
            # 按優先級排序（數字越小優先級越高）
            cmds.sort(key=lambda x: x['priority'])
            best_cmd = cmds[0]
            
            # 如果有衝突，記錄警告
            if len(cmds) > 1:
                conflicting_rules = [c['rule_name'] for c in cmds]
                print(f"[PolicyEngine] Conflict resolved for '{target}': {conflicting_rules} → using '{best_cmd['rule_name']}'")
            
            resolved.append(best_cmd)
        
        return resolved
    
    def get_targets(self) -> Dict[str, Dict[str, float]]:
        """取得目標值"""
        return self.targets
    
    def get_plugin_config(self, plugin_type: str) -> Dict[str, Any]:
        """取得 Plugin 配置"""
        return self.policy.get('spec', {}).get('plugins', {}).get(plugin_type, {})
    
    def get_all_plugin_configs(self) -> Dict[str, Any]:
        """取得所有 Plugin 配置"""
        return self.policy.get('spec', {}).get('plugins', {})
    
    def get_node_id(self) -> str:
        """取得 Node ID"""
        return self.policy.get('metadata', {}).get('nodeId', 'unknown')
    
    def get_reporting_config(self) -> Dict[str, Any]:
        """取得上報配置"""
        return self.policy.get('spec', {}).get('reporting', {})
    
    def reload_policy(self) -> bool:
        """重新載入 Policy"""
        print("[PolicyEngine] Reloading policy...")
        return self.load_policy()
