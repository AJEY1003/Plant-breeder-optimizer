"""
Configuration loader and validator for breeding recommendation system.
Handles loading and validation of breeding rules, growth models, and baseline data.
"""

import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

class ConfigurationError(Exception):
    """Raised when configuration files are invalid or missing."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class ConfigLoader:
    """Loads and validates configuration files for the breeding recommendation system."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self._breeding_rules = None
        self._growth_models = None
        self._variety_baselines = None
    
    def load_breeding_rules(self) -> Dict[str, Any]:
        """Load and validate breeding rules configuration."""
        if self._breeding_rules is None:
            self._breeding_rules = self._load_and_validate_json(
                "breeding_rules.json", 
                self._validate_breeding_rules
            )
        return self._breeding_rules
    
    def load_growth_models(self) -> Dict[str, Any]:
        """Load and validate growth models configuration."""
        if self._growth_models is None:
            self._growth_models = self._load_and_validate_json(
                "growth_models.json",
                self._validate_growth_models
            )
        return self._growth_models
    
    def load_variety_baselines(self) -> Dict[str, Any]:
        """Load and validate variety baselines configuration."""
        if self._variety_baselines is None:
            self._variety_baselines = self._load_and_validate_json(
                "variety_baselines.json",
                self._validate_variety_baselines
            )
        return self._variety_baselines
    
    def reload_all(self) -> None:
        """Reload all configuration files."""
        self._breeding_rules = None
        self._growth_models = None
        self._variety_baselines = None
        
        # Force reload
        self.load_breeding_rules()
        self.load_growth_models()
        self.load_variety_baselines()
    
    def _load_and_validate_json(self, filename: str, validator_func) -> Dict[str, Any]:
        """Load JSON file and validate its structure."""
        filepath = os.path.join(self.config_dir, filename)
        
        if not os.path.exists(filepath):
            raise ConfigurationError(f"Configuration file not found: {filepath}")
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in {filename}: {e}")
        except Exception as e:
            raise ConfigurationError(f"Error loading {filename}: {e}")
        
        # Validate the loaded data
        validator_func(data, filename)
        
        logger.info(f"Successfully loaded and validated {filename}")
        return data
    
    def _validate_breeding_rules(self, data: Dict[str, Any], filename: str) -> None:
        """Validate breeding rules configuration structure."""
        required_sections = [
            "cross_pollination_rules",
            "self_pollination_rules", 
            "grafting_rules",
            "cloning_rules"
        ]
        
        for section in required_sections:
            if section not in data:
                raise ConfigurationError(f"Missing required section '{section}' in {filename}")
        
        # Validate cross-pollination rules
        cross_rules = data["cross_pollination_rules"]
        required_cross_fields = ["composite_score_threshold", "genetic_diversity_min", "success_rate_base"]
        self._validate_required_fields(cross_rules, required_cross_fields, f"{filename}:cross_pollination_rules")
        
        # Validate self-pollination rules
        self_rules = data["self_pollination_rules"]
        required_self_fields = ["trait_stability_threshold", "desired_trait_count_min", "success_rate_base"]
        self._validate_required_fields(self_rules, required_self_fields, f"{filename}:self_pollination_rules")
        
        # Validate grafting rules
        graft_rules = data["grafting_rules"]
        required_graft_fields = ["root_fill_threshold", "structural_advantage_min", "success_rate_base"]
        self._validate_required_fields(graft_rules, required_graft_fields, f"{filename}:grafting_rules")
        
        # Validate cloning rules
        clone_rules = data["cloning_rules"]
        required_clone_fields = ["exceptional_trait_threshold", "clone_success_rate"]
        self._validate_required_fields(clone_rules, required_clone_fields, f"{filename}:cloning_rules")
    
    def _validate_growth_models(self, data: Dict[str, Any], filename: str) -> None:
        """Validate growth models configuration structure."""
        required_sections = [
            "environmental_factors",
            "climate_zones",
            "breeding_technique_modifiers"
        ]
        
        for section in required_sections:
            if section not in data:
                raise ConfigurationError(f"Missing required section '{section}' in {filename}")
        
        # Validate environmental factors
        env_factors = data["environmental_factors"]
        required_environments = ["indoor", "outdoor", "greenhouse"]
        for env in required_environments:
            if env not in env_factors:
                raise ConfigurationError(f"Missing environment '{env}' in {filename}")
            
            env_data = env_factors[env]
            required_env_fields = ["base_growth_rate", "temperature_stability"]
            self._validate_required_fields(env_data, required_env_fields, f"{filename}:environmental_factors:{env}")
        
        # Validate breeding technique modifiers
        technique_mods = data["breeding_technique_modifiers"]
        required_techniques = ["cross_pollination", "self_pollination", "grafting", "cloning"]
        for technique in required_techniques:
            if technique not in technique_mods:
                raise ConfigurationError(f"Missing technique '{technique}' in {filename}")
            
            tech_data = technique_mods[technique]
            required_tech_fields = ["time_to_maturity_months", "success_rate_modifier"]
            self._validate_required_fields(tech_data, required_tech_fields, f"{filename}:breeding_technique_modifiers:{technique}")
    
    def _validate_variety_baselines(self, data: Dict[str, Any], filename: str) -> None:
        """Validate variety baselines configuration structure."""
        required_sections = ["baseline_varieties", "performance_categories", "trait_benchmarks"]
        
        for section in required_sections:
            if section not in data:
                raise ConfigurationError(f"Missing required section '{section}' in {filename}")
        
        # Validate baseline varieties
        baselines = data["baseline_varieties"]
        if not baselines:
            raise ConfigurationError(f"No baseline varieties defined in {filename}")
        
        for variety_name, variety_data in baselines.items():
            required_variety_fields = ["average_length", "average_width", "average_yield_kg", "maturity_months"]
            self._validate_required_fields(variety_data, required_variety_fields, f"{filename}:baseline_varieties:{variety_name}")
        
        # Validate performance categories
        perf_cats = data["performance_categories"]
        required_categories = ["exceptional", "above_average", "average", "below_average", "poor"]
        for category in required_categories:
            if category not in perf_cats:
                raise ConfigurationError(f"Missing performance category '{category}' in {filename}")
            
            cat_data = perf_cats[category]
            required_cat_fields = ["percentile_threshold", "yield_multiplier"]
            self._validate_required_fields(cat_data, required_cat_fields, f"{filename}:performance_categories:{category}")
    
    def _validate_required_fields(self, data: Dict[str, Any], required_fields: list, context: str) -> None:
        """Validate that all required fields are present in the data."""
        for field in required_fields:
            if field not in data:
                raise ConfigurationError(f"Missing required field '{field}' in {context}")
            
            # Validate that numeric fields are actually numbers
            if isinstance(data[field], str) and any(keyword in field.lower() for keyword in ['threshold', 'rate', 'multiplier', 'weight', 'months']):
                try:
                    float(data[field])
                except ValueError:
                    raise ConfigurationError(f"Field '{field}' in {context} must be numeric, got: {data[field]}")

# Global configuration loader instance
config_loader = ConfigLoader()