"""Rule Engine - Evaluate conditions and execute rules"""

from typing import Dict, Any, List, Optional
import re
import operator
from datetime import datetime


class ConditionEvaluator:
    """Evaluate rule conditions"""
    
    # Operator mapping
    OPERATORS = {
        '>': operator.gt,
        '<': operator.lt,
        '>=': operator.ge,
        '<=': operator.le,
        '==': operator.eq,
        '!=': operator.ne,
        'in': lambda x, y: x in y,
        'not in': lambda x, y: x not in y,
        'and': lambda x, y: x and y,
        'or': lambda x, y: x or y,
    }
    
    @staticmethod
    def evaluate_condition(condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate a condition string against context"""
        try:
            # Clean up condition - remove extra whitespace
            condition = condition.strip()
            
            # Handle multi-line conditions (YAML > syntax creates newlines)
            if '\n' in condition:
                # Split by newlines and join with 'and'
                lines = [line.strip() for line in condition.split('\n') if line.strip()]
                if len(lines) > 1:
                    # Join with 'and' and evaluate
                    combined = ' and '.join(lines)
                    return ConditionEvaluator._evaluate_single(combined, context)
            
            return ConditionEvaluator._evaluate_single(condition, context)
        except Exception as e:
            print(f"Error evaluating condition '{condition[:50]}...': {e}")
            return False
    
    @staticmethod
    def _evaluate_single(condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate a single condition"""
        condition = condition.strip()
        
        # Handle boolean values
        if condition.lower() == 'true':
            return True
        if condition.lower() == 'false':
            return False
        
        # Handle 'in' operator with lists (check before other operators)
        # But handle 'and'/'or' first to split complex conditions
        if ' and ' in condition:
            parts = [p.strip() for p in condition.split(' and ')]
            results = []
            for part in parts:
                results.append(ConditionEvaluator._evaluate_single(part, context))
            return all(results)
        
        if ' or ' in condition:
            parts = [p.strip() for p in condition.split(' or ')]
            results = []
            for part in parts:
                results.append(ConditionEvaluator._evaluate_single(part, context))
            return any(results)
        
        # Now handle 'in' operator for simple conditions
        if ' in ' in condition:
            parts = condition.split(' in ', 1)
            if len(parts) == 2:
                left = ConditionEvaluator._get_value(parts[0].strip(), context)
                right_expr = parts[1].strip()
                
                # Check if right is a list literal
                if right_expr.startswith('[') and ']' in right_expr:
                    # Find matching closing bracket
                    bracket_count = 0
                    list_end = 0
                    for i, char in enumerate(right_expr):
                        if char == '[':
                            bracket_count += 1
                        elif char == ']':
                            bracket_count -= 1
                            if bracket_count == 0:
                                list_end = i + 1
                                break
                    
                    list_expr = right_expr[:list_end]
                    try:
                        right_list = eval(list_expr)
                        return left in right_list if isinstance(right_list, list) else False
                    except Exception as e:
                        return False
        
        # Handle comparison operators
        for op in ['>=', '<=', '!=', '==', '>', '<']:
            if f' {op} ' in condition:
                parts = condition.split(f' {op} ', 1)
                if len(parts) == 2:
                    left = ConditionEvaluator._get_value(parts[0].strip(), context)
                    right = ConditionEvaluator._get_value(parts[1].strip(), context)
                    op_func = ConditionEvaluator.OPERATORS.get(op)
                    if op_func:
                        return op_func(left, right)
        
        # Handle 'and' / 'or'
        if ' and ' in condition:
            parts = condition.split(' and ')
            return all(ConditionEvaluator._evaluate_single(p.strip(), context) for p in parts)
        
        if ' or ' in condition:
            parts = condition.split(' or ')
            return any(ConditionEvaluator._evaluate_single(p.strip(), context) for p in parts)
        
        # Handle parentheses (simple case)
        if '(' in condition and ')' in condition:
            # Extract inner condition
            start = condition.find('(')
            end = condition.rfind(')')
            inner = condition[start+1:end]
            inner_result = ConditionEvaluator._evaluate_single(inner, context)
            # Replace with result
            new_condition = condition[:start] + str(inner_result) + condition[end+1:]
            return ConditionEvaluator._evaluate_single(new_condition, context)
        
        # If no operator found, check if it's a boolean variable
        value = ConditionEvaluator._get_value(condition, context)
        if isinstance(value, bool):
            return value
        
        return False
    
    @staticmethod
    def _get_value(expr: str, context: Dict[str, Any]) -> Any:
        """Get value from expression (variable or literal)"""
        expr = expr.strip()
        
        # Handle string literals
        if expr.startswith("'") and expr.endswith("'"):
            return expr[1:-1]
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        # Handle numbers
        try:
            if '.' in expr:
                return float(expr)
            return int(expr)
        except ValueError:
            pass
        
        # Handle boolean literals
        if expr.lower() == 'true':
            return True
        if expr.lower() == 'false':
            return False
        
        # Handle list literals
        if expr.startswith('[') and expr.endswith(']'):
            try:
                return eval(expr)
            except:
                pass
        
        # Get from context
        if expr in context:
            value = context[expr]
            # Ensure numeric values are not None
            if value is None and expr.endswith('_pct'):
                return 0.0
            return value
        
        # Try nested access (e.g., "signal.agent")
        if '.' in expr:
            parts = expr.split('.')
            value = context
            for part in parts:
                if isinstance(value, dict) and part in value:
                    value = value[part]
                else:
                    return 0.0 if expr.endswith('_pct') else None
            return value
        
        # Return default for numeric fields
        if expr.endswith('_pct') or expr.endswith('_dollars'):
            return 0.0
        
        return None


class RuleEngine:
    """Rule Engine for evaluating and executing rules"""
    
    def __init__(self, rule_loader):
        """Initialize rule engine"""
        self.rule_loader = rule_loader
        self.context: Dict[str, Any] = {}
    
    def set_context(self, context: Dict[str, Any]):
        """Set evaluation context"""
        self.context = context.copy()
    
    def update_context(self, updates: Dict[str, Any]):
        """Update context with new values"""
        self.context.update(updates)
    
    def evaluate_insight_triggers(self, insight_agent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate triggers for an insight agent"""
        triggered = []
        
        for trigger in insight_agent.get("triggers", []):
            condition = trigger.get("condition", "")
            if ConditionEvaluator.evaluate_condition(condition, self.context):
                # Render output template
                output = self._render_template(
                    trigger.get("output_template", ""),
                    self.context
                )
                
                triggered.append({
                    "trigger_id": trigger.get("id"),
                    "severity": trigger.get("severity", "medium"),
                    "output": output,
                    "agent_id": insight_agent.get("id"),
                    "agent_name": insight_agent.get("name")
                })
        
        return triggered
    
    def evaluate_signal_triggers(self, signal_agent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate triggers for a signal agent"""
        triggered = []
        
        for trigger in signal_agent.get("triggers", []):
            condition = trigger.get("condition", "")
            if ConditionEvaluator.evaluate_condition(condition, self.context):
                # Render output template
                output = self._render_template(
                    trigger.get("output_template", ""),
                    self.context
                )
                
                triggered.append({
                    "trigger_id": trigger.get("id"),
                    "priority": trigger.get("priority", "medium"),
                    "output": output,
                    "agent_id": signal_agent.get("id"),
                    "agent_name": signal_agent.get("name")
                })
        
        return triggered
    
    def evaluate_lead_triggers(self, lead_agent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate triggers for a lead agent"""
        triggered = []
        
        for trigger in lead_agent.get("triggers", []):
            condition = trigger.get("condition", "")
            if ConditionEvaluator.evaluate_condition(condition, self.context):
                # Render recommendation and reason
                recommendation = self._render_template(
                    trigger.get("recommendation", ""),
                    self.context
                )
                reason = self._render_template(
                    trigger.get("reason", ""),
                    self.context
                )
                
                triggered.append({
                    "trigger_id": trigger.get("id"),
                    "recommendation": recommendation,
                    "reason": reason,
                    "agent_id": lead_agent.get("id"),
                    "persona": lead_agent.get("persona", "")
                })
        
        return triggered
    
    def evaluate_action_triggers(self, action_agent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate triggers for an action agent"""
        triggered = []
        
        for trigger in action_agent.get("triggers", []):
            condition = trigger.get("condition", "")
            if ConditionEvaluator.evaluate_condition(condition, self.context):
                # Render actions
                actions = []
                for action in trigger.get("actions", []):
                    rendered_action = {
                        "type": action.get("type"),
                        "target_system": action.get("target_system", ""),
                        "payload": self._render_template(
                            action.get("payload_template", ""),
                            self.context
                        )
                    }
                    actions.append(rendered_action)
                
                triggered.append({
                    "trigger_id": trigger.get("id"),
                    "actions": actions,
                    "agent_id": action_agent.get("id"),
                    "persona": action_agent.get("persona", "")
                })
        
        return triggered
    
    def _render_template(self, template: str, context: Dict[str, Any]) -> str:
        """Render template with context variables"""
        if not template:
            return ""
        
        result = template
        
        # Find all {{ variable }} patterns
        pattern = r'\{\{\s*([^}]+)\s*\}\}'
        matches = re.findall(pattern, template)
        
        for match in matches:
            var_expr = match.strip()
            
            # Handle filters (e.g., "value | abs")
            if '|' in var_expr:
                var_name, filter_name = [x.strip() for x in var_expr.split('|', 1)]
                value = self._get_context_value(var_name, context)
                
                if filter_name == 'abs':
                    value = abs(value) if isinstance(value, (int, float)) else value
            else:
                value = self._get_context_value(var_expr, context)
            
            # Replace in template
            result = result.replace(f"{{{{ {match} }}}}", str(value))
        
        return result
    
    def _get_context_value(self, expr: str, context: Dict[str, Any]) -> Any:
        """Get value from context"""
        # Try direct access
        if expr in context:
            return context[expr]
        
        # Try nested access
        if '.' in expr:
            parts = expr.split('.')
            value = context
            for part in parts:
                if isinstance(value, dict) and part in value:
                    value = value[part]
                else:
                    return f"<{expr}>"  # Return placeholder if not found
            return value
        
        return f"<{expr}>"  # Return placeholder if not found

