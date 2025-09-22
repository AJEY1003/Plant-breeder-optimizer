"""
Configuration loading system for breeding rules and growth models.
Includes JSON schema validation for configuration files.
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import jsonschema
from jsonschema import validate, ValidationError

from breeding_models import BreedingRuleConfig, GrowthModelConfig, VarietyBaselineConfig


class ConfigurationError(Exception):
    """Raised when configuration loading or validation fails."""
    pass


class BreedingConfigLoader:
    """Loads and validates breeding recommendation configuration files."""
    
    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the configuration loader.
        
        Args:
            config_dir: Directory containing configuration files. 
                       Defaults to 'config' directory relative to this file.
        """
        if config_dir is None:
            config_dir = os.path.join(os.path.dirname(__file__), "config")
        
        self.config_dir = Path(config_dir)
        self._ensure_config_directory()
        
        # Configuration file paths
        self.breeding_rules_path = self.config_dir / "breeding_rules.json"
        self.growth_models_path = self.config_dir / "growth_models.json"
        self.variety_baselines_path = self.config_dir / "variety_baselines.json"
        
        # JSON schemas for validation
        self._breeding_rules_schema = self._get_breeding_rules_schema()
        self._growth_models_schema = self._get_growth_models_schema()
        self._variety_baselines_schema = self._get_variety_baselines_schema()
    
    def _ensure_config_directory(self):
        """Create config directory if it doesn't exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def load_breeding_rules(self) -> BreedingRuleConfig:
        """Load and validate breeding rules configuration."""
        try:
            if not self.breeding_rules_path.exists():
                self._create_default_breeding_rules()
            
            with open(self.breeding_rules_path, 'r') as f:
                data = json.load(f)
            
            # Validate against schema
            validate(instance=data, schema=self._breeding_rules_schema)
            
            return BreedingRuleConfig.from_dict(data)
            
        except (json.JSONDecodeError, ValidationError) as e:
            raise ConfigurationError(f"Invalid breeding rules configuration: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load breeding rules: {e}")
    
    def load_growth_models(self) -> GrowthModelConfig:
        """Load and validate growth models configuration."""
        try:
            if not self.growth_models_path.exists():
                self._create_default_growth_models()
            
            with open(self.growth_models_path, 'r') as f:
                data = json.load(f)
            
            # Validate against schema
            validate(instance=data, schema=self._growth_models_schema)
            
            return GrowthModelConfig.from_dict(data)
            
        except (json.JSONDecodeError, ValidationError) as e:
            raise ConfigurationError(f"Invalid growth models configuration: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load growth models: {e}")
    
    def load_variety_baselines(self) -> VarietyBaselineConfig:
        """Load and validate variety baselines configuration."""
        try:
            if not self.variety_baselines_path.exists():
                self._create_default_variety_baselines()
            
            with open(self.variety_baselines_path, 'r') as f:
                data = json.load(f)
            
            # Validate against schema
            validate(instance=data, schema=self._variety_baselines_schema)
            
            return VarietyBaselineConfig.from_dict(data)
            
        except (json.JSONDecodeError, ValidationError) as e:
            raise ConfigurationError(f"Invalid variety baselines configuration: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load variety baselines: {e}")
    
    def save_breeding_rules(self, config: BreedingRuleConfig):
        """Save breeding rules configuration to file."""
        try:
            data = {
                'cross_pollination_rules': config.cross_pollination_rules,
                'self_pollination_rules': config.self_pollination_rules,
                'grafting_rules': config.grafting_rules,
                'cloning_rules': config.cloning_rules
            }
            
            # Validate before saving
            validate(instance=data, schema=self._breeding_rules_schema)
            
            with open(self.breeding_rules_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except ValidationError as e:
            raise ConfigurationError(f"Invalid breeding rules data: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to save breeding rules: {e}")
    
    def _create_default_breeding_rules(self):
        """Create default breeding rules configuration file."""
        default_config = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.7,
                "genetic_diversity_min": 0.3,
                "trait_complementarity_weight": 0.4,
                "partner_count_max": 5
            },
            "self_pollination_rules": {
                "trait_stability_threshold": 0.8,
                "desired_trait_count_min": 3,
                "composite_score_min": 0.6
            },
            "grafting_rules": {
                "root_fill_threshold": -1.0,
                "structural_advantage_min": 0.6,
                "compatibility_score_min": 0.7
            },
            "cloning_rules": {
                "exceptional_trait_threshold": 0.9,
                "genetic_uniformity_desired": True,
                "preservation_score_min": 0.8
            }
        }
        
        with open(self.breeding_rules_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    def _create_default_growth_models(self):
        """Create default growth models configuration file."""
        default_config = {
            "base_growth_rates": {
                "length_factor": 1.2,
                "width_factor": 1.0,
                "composite_factor": 1.1
            },
            "environmental_modifiers": {
                "indoor": {
                    "growth_rate_modifier": 0.9,
                    "harvest_time_modifier": 1.1,
                    "success_rate_modifier": 1.0
                },
                "outdoor": {
                    "growth_rate_modifier": 1.0,
                    "harvest_time_modifier": 1.0,
                    "success_rate_modifier": 0.9
                },
                "greenhouse": {
                    "growth_rate_modifier": 1.2,
                    "harvest_time_modifier": 0.9,
                    "success_rate_modifier": 1.1
                }
            },
            "technique_time_modifiers": {
                "cross_pollination": 1.5,
                "self_pollination": 1.0,
                "grafting": 1.3,
                "cloning": 0.8
            }
        }
        
        with open(self.growth_models_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    def _create_default_variety_baselines(self):
        """Create default variety baselines configuration file."""
        default_config = {
            "baseline_varieties": {
                "standard_variety_1": {
                    "length": 5.0,
                    "width": 3.0,
                    "root_fill": 2.5,
                    "productivity": 100.0
                },
                "standard_variety_2": {
                    "length": 4.5,
                    "width": 3.2,
                    "root_fill": 2.8,
                    "productivity": 95.0
                }
            },
            "productivity_standards": {
                "excellent": 120.0,
                "good": 110.0,
                "average": 100.0,
                "below_average": 90.0
            }
        }
        
        with open(self.variety_baselines_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    def _get_breeding_rules_schema(self) -> Dict[str, Any]:
        """Get JSON schema for breeding rules validation."""
        return {
            "type": "object",
            "properties": {
                "cross_pollination_rules": {
                    "type": "object",
                    "properties": {
                        "composite_score_threshold": {"type": "number", "minimum": 0, "maximum": 1},
                        "genetic_diversity_min": {"type": "number", "minimum": 0, "maximum": 1},
                        "trait_complementarity_weight": {"type": "number", "minimum": 0, "maximum": 1},
                        "partner_count_max": {"type": "integer", "minimum": 1}
                    },
                    "required": ["composite_score_threshold", "genetic_diversity_min"]
                },
                "self_pollination_rules": {
                    "type": "object",
                    "properties": {
                        "trait_stability_threshold": {"type": "number", "minimum": 0, "maximum": 1},
                        "desired_trait_count_min": {"type": "integer", "minimum": 1},
                        "composite_score_min": {"type": "number", "minimum": 0, "maximum": 1}
                    },
                    "required": ["trait_stability_threshold", "desired_trait_count_min"]
                },
                "grafting_rules": {
                    "type": "object",
                    "properties": {
                        "root_fill_threshold": {"type": "number"},
                        "structural_advantage_min": {"type": "number", "minimum": 0, "maximum": 1},
                        "compatibility_score_min": {"type": "number", "minimum": 0, "maximum": 1}
                    },
                    "required": ["root_fill_threshold", "structural_advantage_min"]
                },
                "cloning_rules": {
                    "type": "object",
                    "properties": {
                        "exceptional_trait_threshold": {"type": "number", "minimum": 0, "maximum": 1},
                        "genetic_uniformity_desired": {"type": "boolean"},
                        "preservation_score_min": {"type": "number", "minimum": 0, "maximum": 1}
                    },
                    "required": ["exceptional_trait_threshold", "genetic_uniformity_desired"]
                }
            },
            "required": ["cross_pollination_rules", "self_pollination_rules", "grafting_rules", "cloning_rules"]
        }
    
    def _get_growth_models_schema(self) -> Dict[str, Any]:
        """Get JSON schema for growth models validation."""
        return {
            "type": "object",
            "properties": {
                "base_growth_rates": {
                    "type": "object",
                    "patternProperties": {
                        ".*": {"type": "number", "minimum": 0}
                    }
                },
                "environmental_modifiers": {
                    "type": "object",
                    "properties": {
                        "indoor": {"$ref": "#/definitions/environment_modifier"},
                        "outdoor": {"$ref": "#/definitions/environment_modifier"},
                        "greenhouse": {"$ref": "#/definitions/environment_modifier"}
                    },
                    "required": ["indoor", "outdoor", "greenhouse"]
                },
                "technique_time_modifiers": {
                    "type": "object",
                    "properties": {
                        "cross_pollination": {"type": "number", "minimum": 0},
                        "self_pollination": {"type": "number", "minimum": 0},
                        "grafting": {"type": "number", "minimum": 0},
                        "cloning": {"type": "number", "minimum": 0}
                    },
                    "required": ["cross_pollination", "self_pollination", "grafting", "cloning"]
                }
            },
            "required": ["base_growth_rates", "environmental_modifiers", "technique_time_modifiers"],
            "definitions": {
                "environment_modifier": {
                    "type": "object",
                    "properties": {
                        "growth_rate_modifier": {"type": "number", "minimum": 0},
                        "harvest_time_modifier": {"type": "number", "minimum": 0},
                        "success_rate_modifier": {"type": "number", "minimum": 0}
                    },
                    "required": ["growth_rate_modifier", "harvest_time_modifier", "success_rate_modifier"]
                }
            }
        }
    
    def _get_variety_baselines_schema(self) -> Dict[str, Any]:
        """Get JSON schema for variety baselines validation."""
        return {
            "type": "object",
            "properties": {
                "baseline_varieties": {
                    "type": "object",
                    "patternProperties": {
                        ".*": {
                            "type": "object",
                            "properties": {
                                "length": {"type": "number", "minimum": 0},
                                "width": {"type": "number", "minimum": 0},
                                "root_fill": {"type": "number"},
                                "productivity": {"type": "number", "minimum": 0}
                            },
                            "required": ["length", "width", "root_fill", "productivity"]
                        }
                    }
                },
                "productivity_standards": {
                    "type": "object",
                    "patternProperties": {
                        ".*": {"type": "number", "minimum": 0}
                    }
                }
            },
            "required": ["baseline_varieties", "productivity_standards"]
        }


# Global configuration loader instance
_config_loader = None


def get_config_loader(config_dir: Optional[str] = None) -> BreedingConfigLoader:
    """Get the global configuration loader instance."""
    global _config_loader
    if _config_loader is None or config_dir is not None:
        _config_loader = BreedingConfigLoader(config_dir)
    return _config_loader


def load_all_configs(config_dir: Optional[str] = None) -> tuple[BreedingRuleConfig, GrowthModelConfig, VarietyBaselineConfig]:
    """Load all configuration files at once."""
    loader = get_config_loader(config_dir)
    
    breeding_rules = loader.load_breeding_rules()
    growth_models = loader.load_growth_models()
    variety_baselines = loader.load_variety_baselines()
    
    return breeding_rules, growth_models, variety_baselines