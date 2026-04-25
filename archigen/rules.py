"""Architectural rules engine for detecting violations"""

from typing import Dict, List, Tuple, Optional
from pathlib import Path
import re
import yaml

class Layer:
    """Represents an architectural layer (e.g., presentation, domain, data)"""
    
    def __init__(self, name: str, patterns: List[str]):
        self.name = name
        self.patterns = patterns  # List of regex patterns for file paths
        
    def matches(self, file_path: str) -> bool:
        """Check if a file belongs to this layer"""
        for pattern in self.patterns:
            if re.search(pattern, file_path, re.IGNORECASE):
                return True
        return False

class Rule:
    """Defines a rule between layers"""
    
    def __init__(self, from_layer: str, to_layer: str, level: str = "error"):
        self.from_layer = from_layer
        self.to_layer = to_layer
        self.level = level  # "error" or "warning"
        
    def __repr__(self):
        return f"{self.from_layer} → {self.to_layer} ({self.level})"

class RulesEngine:
    """Detects layer violations in dependencies"""
    
    def __init__(self):
        self.layers: Dict[str, Layer] = {}
        self.rules: List[Rule] = []
        
    def add_layer(self, name: str, patterns: List[str]):
        """Add a new architectural layer"""
        self.layers[name] = Layer(name, patterns)
        
    def add_rule(self, from_layer: str, to_layer: str, level: str = "error"):
        """Add a rule: from_layer should not depend on to_layer"""
        self.rules.append(Rule(from_layer, to_layer, level))
        
    def load_from_yaml(self, config_path: str):
        """Load layers and rules from a YAML config file"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Clear existing layers and rules
        self.layers = {}
        self.rules = []
        
        # Load layers
        for layer_name, patterns in config.get('layers', {}).items():
            self.add_layer(layer_name, patterns)
        
        # Load rules
        for rule in config.get('rules', []):
            self.add_rule(
                rule['from'], 
                rule['to'], 
                rule.get('level', 'error')
            )
        
        print(f"✅ Loaded {len(self.layers)} layers and {len(self.rules)} rules from {config_path}")
        
    def get_layer_for_file(self, file_path: str) -> Optional[str]:
        """Determine which layer a file belongs to"""
        for layer_name, layer in self.layers.items():
            if layer.matches(file_path):
                return layer_name
        return None  # File doesn't belong to any defined layer
        
    def check_dependency(self, source_file: str, target_module: str) -> Optional[Dict]:
        """
        Check if a dependency violates any rule.
        Returns violation info or None.
        """
        source_layer = self.get_layer_for_file(source_file)
        
        # If source doesn't belong to a layer, ignore
        if source_layer is None:
            return None
            
        # Check if target module matches any layer pattern
        for rule in self.rules:
            if source_layer == rule.from_layer:
                # Check if target is in forbidden layer
                target_layer = self.get_layer_for_file(target_module)
                if target_layer == rule.to_layer:
                    return {
                        "source": source_file,
                        "source_layer": source_layer,
                        "target": target_module,
                        "target_layer": target_layer,
                        "level": rule.level,
                        "rule": f"{rule.from_layer} → {rule.to_layer}"
                    }
        
        return None
    
    def scan_all_dependencies(self, dependencies: Dict[str, List[str]]) -> List[Dict]:
        """Check all dependencies for violations"""
        violations = []
        
        for source_file, imports in dependencies.items():
            for target_module in imports:
                violation = self.check_dependency(source_file, target_module)
                if violation:
                    violations.append(violation)
                    
        return violations
    
    def load_default_config(self):
        """Load a sensible default architecture configuration"""
        # Define typical clean architecture layers
        self.add_layer("presentation", [
            r"views?\.py$",
            r"templates?/",
            r"routes?\.py$",
            r"controllers?\.py$",
            r"api\.py$"
        ])
        
        self.add_layer("application", [
            r"services?\.py$",
            r"use_cases?\.py$",
            r"handlers?\.py$",
            r"commands?\.py$"
        ])
        
        self.add_layer("domain", [
            r"models?\.py$",
            r"entities?\.py$",
            r"domain/",
            r"core/",
            r"value_objects?\.py$"
        ])
        
        self.add_layer("infrastructure", [
            r"repositories?\.py$",
            r"db/",
            r"database/",
            r"cache/",
            r"external/",
            r"clients?\.py$"
        ])
        
        # Define rules (which layers can depend on which)
        # Format: from_layer → to_layer (lower layers shouldn't depend on higher layers)
        
        # Presentation can depend on application and domain, but NOT infrastructure directly
        self.add_rule("presentation", "infrastructure", "error")
        
        # Application can depend on domain, but NOT infrastructure directly
        self.add_rule("application", "infrastructure", "error")
        
        # Domain should NOT depend on anything outside itself
        self.add_rule("domain", "infrastructure", "error")
        self.add_rule("domain", "application", "warning")
        self.add_rule("domain", "presentation", "error")
        
        # Infrastructure can depend on anything (lowest layer)