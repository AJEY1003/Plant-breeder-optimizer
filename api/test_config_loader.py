"""
Tests for configuration loader and validation system.
"""

import pytest
import json
import os
import tempfile
import shutil
from unittest.mock import patch, mock_open

from config_loader import ConfigLoader, ConfigurationError


class TestConfigLoader:
    """Test suite for ConfigLoader class."""
    
    def setup_method(self):
        """Set up test environment with temporary directory."""
        self.test_dir = tempfile.mkdtemp()
        self.config_loader = ConfigLoader(self.test_dir)
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)
    
    def create_test_file(self, filename: str, content: dict):
        """Helper to create test configuration files."""
        filepath = os.path.join(self.test_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(content, f)
    
    def test_load_valid_breeding_rules(self):
        """Test loading valid breeding rules configuration."""
        valid_rules = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.7,
                "genetic_diversity_min": 0.3,
                "success_rate_base": 0.75
            },
            "self_pollination_rules": {
                "trait_stability_threshold": 0.8,
                "desired_trait_count_min": 3,
                "success_rate_base": 0.85
            },
            "grafting_rules": {
                "root_fill_threshold": -1.0,
                "structural_advantage_min": 0.6,
                "success_rate_base": 0.65
            },
            "cloning_rules": {
                "exceptional_trait_threshold": 0.9,
                "clone_success_rate": 0.8
            }
        }
        
        self.create_test_file("breeding_rules.json", valid_rules)
        
        loaded_rules = self.config_loader.load_breeding_rules()
        assert loaded_rules == valid_rules
        assert loaded_rules["cross_pollination_rules"]["composite_score_threshold"] == 0.7
    
    def test_load_invalid_breeding_rules_missing_section(self):
        """Test loading breeding rules with missing required section."""
        invalid_rules = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.7,
                "genetic_diversity_min": 0.3,
                "success_rate_base": 0.75
            }
            # Missing other required sections
        }
        
        self.create_test_file("breeding_rules.json", invalid_rules)
        
        with pytest.raises(ConfigurationError, match="Missing required section"):
            self.config_loader.load_breeding_rules()
    
    def test_load_invalid_breeding_rules_missing_field(self):
        """Test loading breeding rules with missing required field."""
        invalid_rules = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.7
                # Missing genetic_diversity_min and success_rate_base
            },
            "self_pollination_rules": {
                "trait_stability_threshold": 0.8,
                "desired_trait_count_min": 3,
                "success_rate_base": 0.85
            },
            "grafting_rules": {
                "root_fill_threshold": -1.0,
                "structural_advantage_min": 0.6,
                "success_rate_base": 0.65
            },
            "cloning_rules": {
                "exceptional_trait_threshold": 0.9,
                "clone_success_rate": 0.8
            }
        }
        
        self.create_test_file("breeding_rules.json", invalid_rules)
        
        with pytest.raises(ConfigurationError, match="Missing required field"):
            self.config_loader.load_breeding_rules()
    
    def test_load_valid_growth_models(self):
        """Test loading valid growth models configuration."""
        valid_models = {
            "environmental_factors": {
                "indoor": {
                    "base_growth_rate": 0.85,
                    "temperature_stability": 0.95
                },
                "outdoor": {
                    "base_growth_rate": 1.0,
                    "temperature_stability": 0.7
                },
                "greenhouse": {
                    "base_growth_rate": 1.1,
                    "temperature_stability": 0.9
                }
            },
            "climate_zones": {
                "tropical": {
                    "growth_multiplier": 1.2
                }
            },
            "breeding_technique_modifiers": {
                "cross_pollination": {
                    "time_to_maturity_months": 4.5,
                    "success_rate_modifier": 1.0
                },
                "self_pollination": {
                    "time_to_maturity_months": 3.5,
                    "success_rate_modifier": 1.2
                },
                "grafting": {
                    "time_to_maturity_months": 5.0,
                    "success_rate_modifier": 0.8
                },
                "cloning": {
                    "time_to_maturity_months": 2.5,
                    "success_rate_modifier": 1.1
                }
            }
        }
        
        self.create_test_file("growth_models.json", valid_models)
        
        loaded_models = self.config_loader.load_growth_models()
        assert loaded_models == valid_models
        assert loaded_models["environmental_factors"]["indoor"]["base_growth_rate"] == 0.85
    
    def test_load_invalid_growth_models_missing_environment(self):
        """Test loading growth models with missing required environment."""
        invalid_models = {
            "environmental_factors": {
                "indoor": {
                    "base_growth_rate": 0.85,
                    "temperature_stability": 0.95
                }
                # Missing outdoor and greenhouse
            },
            "climate_zones": {},
            "breeding_technique_modifiers": {
                "cross_pollination": {
                    "time_to_maturity_months": 4.5,
                    "success_rate_modifier": 1.0
                },
                "self_pollination": {
                    "time_to_maturity_months": 3.5,
                    "success_rate_modifier": 1.2
                },
                "grafting": {
                    "time_to_maturity_months": 5.0,
                    "success_rate_modifier": 0.8
                },
                "cloning": {
                    "time_to_maturity_months": 2.5,
                    "success_rate_modifier": 1.1
                }
            }
        }
        
        self.create_test_file("growth_models.json", invalid_models)
        
        with pytest.raises(ConfigurationError, match="Missing environment"):
            self.config_loader.load_growth_models()
    
    def test_load_valid_variety_baselines(self):
        """Test loading valid variety baselines configuration."""
        valid_baselines = {
            "baseline_varieties": {
                "standard_tomato": {
                    "average_length": 15.2,
                    "average_width": 12.8,
                    "average_yield_kg": 2.5,
                    "maturity_months": 4.0
                }
            },
            "performance_categories": {
                "exceptional": {
                    "percentile_threshold": 90,
                    "yield_multiplier": 1.5
                },
                "above_average": {
                    "percentile_threshold": 75,
                    "yield_multiplier": 1.2
                },
                "average": {
                    "percentile_threshold": 50,
                    "yield_multiplier": 1.0
                },
                "below_average": {
                    "percentile_threshold": 25,
                    "yield_multiplier": 0.8
                },
                "poor": {
                    "percentile_threshold": 10,
                    "yield_multiplier": 0.6
                }
            },
            "trait_benchmarks": {
                "length": {
                    "excellent": 20.0
                }
            }
        }
        
        self.create_test_file("variety_baselines.json", valid_baselines)
        
        loaded_baselines = self.config_loader.load_variety_baselines()
        assert loaded_baselines == valid_baselines
        assert loaded_baselines["baseline_varieties"]["standard_tomato"]["average_length"] == 15.2
    
    def test_load_invalid_variety_baselines_empty_varieties(self):
        """Test loading variety baselines with empty baseline varieties."""
        invalid_baselines = {
            "baseline_varieties": {},  # Empty
            "performance_categories": {
                "exceptional": {
                    "percentile_threshold": 90,
                    "yield_multiplier": 1.5
                },
                "above_average": {
                    "percentile_threshold": 75,
                    "yield_multiplier": 1.2
                },
                "average": {
                    "percentile_threshold": 50,
                    "yield_multiplier": 1.0
                },
                "below_average": {
                    "percentile_threshold": 25,
                    "yield_multiplier": 0.8
                },
                "poor": {
                    "percentile_threshold": 10,
                    "yield_multiplier": 0.6
                }
            },
            "trait_benchmarks": {}
        }
        
        self.create_test_file("variety_baselines.json", invalid_baselines)
        
        with pytest.raises(ConfigurationError, match="No baseline varieties defined"):
            self.config_loader.load_variety_baselines()
    
    def test_file_not_found(self):
        """Test behavior when configuration file doesn't exist."""
        with pytest.raises(ConfigurationError, match="Configuration file not found"):
            self.config_loader.load_breeding_rules()
    
    def test_invalid_json(self):
        """Test behavior with invalid JSON file."""
        invalid_json_path = os.path.join(self.test_dir, "breeding_rules.json")
        with open(invalid_json_path, 'w') as f:
            f.write("{ invalid json content")
        
        with pytest.raises(ConfigurationError, match="Invalid JSON"):
            self.config_loader.load_breeding_rules()
    
    def test_reload_all_configurations(self):
        """Test reloading all configuration files."""
        # Create initial valid configurations
        valid_rules = {
            "cross_pollination_rules": {"composite_score_threshold": 0.7, "genetic_diversity_min": 0.3, "success_rate_base": 0.75},
            "self_pollination_rules": {"trait_stability_threshold": 0.8, "desired_trait_count_min": 3, "success_rate_base": 0.85},
            "grafting_rules": {"root_fill_threshold": -1.0, "structural_advantage_min": 0.6, "success_rate_base": 0.65},
            "cloning_rules": {"exceptional_trait_threshold": 0.9, "clone_success_rate": 0.8}
        }
        
        valid_models = {
            "environmental_factors": {
                "indoor": {"base_growth_rate": 0.85, "temperature_stability": 0.95},
                "outdoor": {"base_growth_rate": 1.0, "temperature_stability": 0.7},
                "greenhouse": {"base_growth_rate": 1.1, "temperature_stability": 0.9}
            },
            "climate_zones": {},
            "breeding_technique_modifiers": {
                "cross_pollination": {"time_to_maturity_months": 4.5, "success_rate_modifier": 1.0},
                "self_pollination": {"time_to_maturity_months": 3.5, "success_rate_modifier": 1.2},
                "grafting": {"time_to_maturity_months": 5.0, "success_rate_modifier": 0.8},
                "cloning": {"time_to_maturity_months": 2.5, "success_rate_modifier": 1.1}
            }
        }
        
        valid_baselines = {
            "baseline_varieties": {
                "standard_tomato": {"average_length": 15.2, "average_width": 12.8, "average_yield_kg": 2.5, "maturity_months": 4.0}
            },
            "performance_categories": {
                "exceptional": {"percentile_threshold": 90, "yield_multiplier": 1.5},
                "above_average": {"percentile_threshold": 75, "yield_multiplier": 1.2},
                "average": {"percentile_threshold": 50, "yield_multiplier": 1.0},
                "below_average": {"percentile_threshold": 25, "yield_multiplier": 0.8},
                "poor": {"percentile_threshold": 10, "yield_multiplier": 0.6}
            },
            "trait_benchmarks": {}
        }
        
        self.create_test_file("breeding_rules.json", valid_rules)
        self.create_test_file("growth_models.json", valid_models)
        self.create_test_file("variety_baselines.json", valid_baselines)
        
        # Load configurations
        self.config_loader.load_breeding_rules()
        self.config_loader.load_growth_models()
        self.config_loader.load_variety_baselines()
        
        # Modify files
        valid_rules["cross_pollination_rules"]["composite_score_threshold"] = 0.8
        self.create_test_file("breeding_rules.json", valid_rules)
        
        # Reload all
        self.config_loader.reload_all()
        
        # Verify changes were loaded
        reloaded_rules = self.config_loader.load_breeding_rules()
        assert reloaded_rules["cross_pollination_rules"]["composite_score_threshold"] == 0.8
    
    def test_caching_behavior(self):
        """Test that configurations are cached and not reloaded unnecessarily."""
        valid_rules = {
            "cross_pollination_rules": {"composite_score_threshold": 0.7, "genetic_diversity_min": 0.3, "success_rate_base": 0.75},
            "self_pollination_rules": {"trait_stability_threshold": 0.8, "desired_trait_count_min": 3, "success_rate_base": 0.85},
            "grafting_rules": {"root_fill_threshold": -1.0, "structural_advantage_min": 0.6, "success_rate_base": 0.65},
            "cloning_rules": {"exceptional_trait_threshold": 0.9, "clone_success_rate": 0.8}
        }
        
        self.create_test_file("breeding_rules.json", valid_rules)
        
        # Load twice - should return same object (cached)
        rules1 = self.config_loader.load_breeding_rules()
        rules2 = self.config_loader.load_breeding_rules()
        
        assert rules1 is rules2  # Same object reference due to caching


if __name__ == "__main__":
    pytest.main([__file__])