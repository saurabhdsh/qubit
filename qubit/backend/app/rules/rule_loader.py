"""Load and parse YAML rules"""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
import os


class RuleLoader:
    """Load rules from YAML file"""
    
    def __init__(self, rule_file: Optional[str] = None):
        """Initialize rule loader"""
        if rule_file is None:
            # Default to rule.yaml in project root (QuBit/)
            # Go up from: qubit/backend/app/rules/rule_loader.py
            # To: QuBit/rule.yaml
            current_file = Path(__file__)
            project_root = current_file.parent.parent.parent.parent.parent
            rule_file = str(project_root / "rule.yaml")
        
        self.rule_file = rule_file
        self.rules: Dict[str, Any] = {}
        self.loaded = False
    
    def load(self) -> Dict[str, Any]:
        """Load rules from YAML file"""
        try:
            with open(self.rule_file, 'r') as f:
                self.rules = yaml.safe_load(f)
            self.loaded = True
            return self.rules
        except FileNotFoundError:
            raise FileNotFoundError(f"Rule file not found: {self.rule_file}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML: {e}")
    
    def get_field_schema(self) -> Dict[str, str]:
        """Get field schema definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("field_schema", {})
    
    def get_insight_agents(self) -> List[Dict[str, Any]]:
        """Get insight agent definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("insight_agents", [])
    
    def get_signal_agents(self) -> List[Dict[str, Any]]:
        """Get signal agent definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("signal_agents", [])
    
    def get_lead_agents(self) -> List[Dict[str, Any]]:
        """Get lead agent definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("lead_agents", [])
    
    def get_action_agents(self) -> List[Dict[str, Any]]:
        """Get action agent definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("action_agents", [])
    
    def get_flows(self) -> List[Dict[str, Any]]:
        """Get flow definitions"""
        if not self.loaded:
            self.load()
        return self.rules.get("flows", [])
    
    def get_default_flow(self) -> Optional[Dict[str, Any]]:
        """Get default flow"""
        flows = self.get_flows()
        for flow in flows:
            if flow.get("id") == "default_flow":
                return flow
        return flows[0] if flows else None

