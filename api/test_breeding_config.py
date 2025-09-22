"""
Unit tests for the breeding configuration system.
"""
import unittest
import tempfile
import shutil
import json
import os
from pathlib import Path

from breeding_config import BreedingConfigLoader, ConfigurationError, load_all_configs
from breeding_models import BreedingRuleConfig, GrowthModelConfig, VarietyBaselineConfig


class TestBreedingConfigLoader(unittest.TestCase):
    """Test cases for BreedingConfigLoader."""
    
    def setUp(self):
        """Set up test environment with temporary directory."""
        self.test_dir = tempfile.mkdtemp()
        self.config_loader = BreedingConfigLoader(self.test_dir)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)
    
    def test_config_directory_creation(self):
        """Test that config directory is created if it doesn't exist."""
        self.assertTrue(Path(self.test_dir).exists())
    
    def test_load_default_breeding_rules(self):
        """Test loading default breeding rules configuration."""
        config = self.config_loader.load_breeding_rules()
        
        self.assertIsInstance(config, BreedingRuleConfig)
        self.assertIn('composite_score_threshold', config.cross_pollination_rules)
        self.assertIn('trait_stability_threshold', config.self_pollination_rules)
        self.assertIn('root_fill_threshold', config.grafting_rules)
        self.assertIn('exceptional_trait_threshold', config.cloning_rules)
    
    def test_load_default_growth_models(self):
        """Test loading default growth models configuration."""
        config = self.config_loader.load_growth_models()
        
        self.assertIsInstance(config, GrowthModelConfig)
        self.assertIn('length_factor', config.base_growth_rates)
        self.assertIn('indoor', config.environmental_modifiers)
        self.assertIn('cross_pollination', config.technique_time_modifiers)
    
    def test_load_default_variety_baselines(self):
        """Test loading default variety baselines configuration."""
        config = self.config_loader.load_variety_baselines()
        
        self.assertIsInstance(config, VarietyBaselineConfig)
        self.assertTrue(len(config.baseline_varieties) > 0)
        self.assertIn('excellent', config.productivity_standards)
    
    def test_invalid_json_handling(self):
        """Test handling of invalid JSON files."""
        # Create invalid JSON file
        invalid_json_path = Path(self.test_dir) / "breeding_rules.json"
        with open(invalid_json_path, 'w') as f:
            f.write("{ invalid json }")
        
        with self.assertRaises(ConfigurationError):
            self.config_loader.load_breeding_rules()
    
    def test_schema_validation(self):
        """Test JSON schema validation."""
        # Create invalid config (missing required fields)
        invalid_config = {"cross_pollination_rules": {}}
        
        invalid_config_path = Path(self.test_dir) / "breeding_rules.json"
        with open(invalid_config_path, 'w') as f:
            json.dump(invalid_config, f)
        
        with self.assertRaises(ConfigurationError):
            self.config_loader.load_breeding_rules()
    
    def test_save_and_load_breeding_rules(self):
        """Test saving and loading breeding rules."""
        # Load default config
        original_config = self.config_loader.load_breeding_rules()
        
        # Modify config
        original_config.cross_pollination_rules['composite_score_threshold'] = 0.5
        
        # Save modified config
        self.config_loader.save_breeding_rules(original_config)
        
        # Load and verify
        loaded_config = self.config_loader.load_breeding_rules()
        self.assertEqual(
            loaded_config.cross_pollination_rules['composite_score_threshold'], 
            0.5
        )
    
    def test_load_all_configs(self):
        """Test loading all configurations at once."""
        breeding_rules, growth_models, variety_baselines = load_all_configs(self.test_dir)
        
        self.assertIsInstance(breeding_rules, BreedingRuleConfig)
        self.assertIsInstance(growth_models, GrowthModelConfig)
        self.assertIsInstance(variety_baselines, VarietyBaselineConfig)


class TestDataModelValidation(unittest.TestCase):
    """Test cases for data model validation."""
    
    def test_trait_analysis_validation(self):
        """Test TraitAnalysis validation."""
        from breeding_models import TraitAnalysis
        
        # Valid data
        valid_analysis = TraitAnalysis(
            genotype="test_123",
            normalized_traits={"length": 0.8, "width": 0.6},
            composite_score=0.7,
            breeding_potential=0.8,
            dominant_traits=["length"],
            improvement_areas=["width"]
        )
        self.assertEqual(valid_analysis.genotype, "test_123")
        
        # Invalid genotype
        with self.assertRaises(ValueError):
            TraitAnalysis(
                genotype="",
                normalized_traits={"length": 0.8},
                composite_score=0.7,
                breeding_potential=0.8,
                dominant_traits=[],
                improvement_areas=[]
            )
    
    def test_growing_conditions_validation(self):
        """Test GrowingConditions validation."""
        from breeding_models import GrowingConditions, Environment, ExperienceLevel, TimeAvailability
        
        # Valid data
        valid_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=10.5,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.MEDIUM
        )
        self.assertEqual(valid_conditions.environment, Environment.INDOOR)
        
        # Test string conversion
        string_conditions = GrowingConditions(
            environment="outdoor",
            climate_zone="tropical",
            space_available=5.0,
            experience_level="intermediate",
            available_time="high"
        )
        self.assertEqual(string_conditions.environment, Environment.OUTDOOR)
        
        # Invalid space
        with self.assertRaises(ValueError):
            GrowingConditions(
                environment=Environment.INDOOR,
                climate_zone="temperate",
                space_available=-1.0,
                experience_level=ExperienceLevel.BEGINNER,
                available_time=TimeAvailability.MEDIUM
            )
    
    def test_yield_forecast_validation(self):
        """Test YieldForecast validation."""
        from breeding_models import YieldForecast
        
        # Valid data
        valid_forecast = YieldForecast(
            estimated_yield=150.0,
            productivity_gain_percent=25.0,
            harvest_time_months=(3.0, 4.5),
            confidence_interval=(0.8, 0.95),
            assumptions=["Optimal conditions", "No pests"]
        )
        self.assertEqual(valid_forecast.estimated_yield, 150.0)
        
        # Invalid harvest time (min > max)
        with self.assertRaises(ValueError):
            YieldForecast(
                estimated_yield=150.0,
                productivity_gain_percent=25.0,
                harvest_time_months=(5.0, 3.0),
                confidence_interval=(0.8, 0.95),
                assumptions=[]
            )


if __name__ == '__main__':
    unittest.main()