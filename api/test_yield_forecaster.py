"""
Unit tests for the YieldForecaster class.

Tests yield calculation accuracy, productivity gain calculations, and harvest time estimates.
"""
import unittest
import tempfile
import json
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

from yield_forecaster import YieldForecaster
from breeding_models import (
    TraitAnalysis, GrowingConditions, YieldForecast, BreedingTechnique,
    Environment, ExperienceLevel, TimeAvailability
)


class TestYieldForecaster(unittest.TestCase):
    """Test cases for YieldForecaster class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        
        # Create test configuration files
        self._create_test_configs()
        
        # Initialize forecaster with test config
        self.forecaster = YieldForecaster(config_dir=str(self.config_dir))
        
        # Create test trait analysis
        self.test_traits = TraitAnalysis(
            genotype="TEST001",
            normalized_traits={
                "length": 1.2,
                "width": 0.8,
                "root_fill": 0.5
            },
            composite_score=0.75,
            breeding_potential=0.8,
            dominant_traits=["length"],
            improvement_areas=["root_fill"]
        )
        
        # Create test growing conditions
        self.test_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_configs(self):
        """Create test configuration files."""
        # Growth models config
        growth_config = {
            "base_growth_rates": {
                "length_factor": 1.2,
                "width_factor": 1.0,
                "composite_factor": 1.1
            },
            "environmental_modifiers": {
                "indoor": {
                    "growth_rate_modifier": 0.9,
                    "harvest_time_modifier": 1.1
                },
                "outdoor": {
                    "growth_rate_modifier": 1.0,
                    "harvest_time_modifier": 1.0
                },
                "greenhouse": {
                    "growth_rate_modifier": 1.2,
                    "harvest_time_modifier": 0.9
                }
            },
            "technique_time_modifiers": {
                "cross_pollination": 1.5,
                "self_pollination": 1.0,
                "grafting": 1.3,
                "cloning": 0.8
            }
        }
        
        with open(self.config_dir / "growth_models.json", 'w') as f:
            json.dump(growth_config, f)
        
        # Variety baselines config
        baseline_config = {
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
        
        with open(self.config_dir / "variety_baselines.json", 'w') as f:
            json.dump(baseline_config, f)
    
    def test_initialization_with_valid_config(self):
        """Test YieldForecaster initialization with valid configuration."""
        forecaster = YieldForecaster(config_dir=str(self.config_dir))
        
        self.assertIsNotNone(forecaster.growth_config)
        self.assertIsNotNone(forecaster.baseline_config)
        self.assertEqual(
            forecaster.growth_config.base_growth_rates["length_factor"], 1.2
        )
    
    def test_initialization_with_missing_config(self):
        """Test YieldForecaster initialization with missing configuration files."""
        # Create empty directory
        empty_dir = tempfile.mkdtemp()
        
        try:
            forecaster = YieldForecaster(config_dir=empty_dir)
            
            # Should use default configuration
            self.assertIsNotNone(forecaster.growth_config)
            self.assertIsNotNone(forecaster.baseline_config)
            
        finally:
            import shutil
            shutil.rmtree(empty_dir)
    
    def test_calculate_base_yield_basic(self):
        """Test basic yield calculation using length × width × growth rate."""
        yield_value = self.forecaster._calculate_base_yield(
            self.test_traits, self.test_conditions
        )
        
        # With the new calculation method:
        # length_z = 1.2, converted to 1.0 + (1.2 * 0.2) = 1.24
        # width_z = 0.8, converted to 1.0 + (0.8 * 0.2) = 1.16
        # root_fill_z = 0.5 (kept as z-score)
        
        # Expected calculation:
        # length (1.24) * length_factor (1.2) * width (1.16) * width_factor (1.0) * composite_factor (1.1)
        # = 1.24 * 1.2 * 1.16 * 1.0 * 1.1 = 1.896576
        # Plus root fill bonus: 1.896576 * (1 + 0.5 * 0.1) = 1.896576 * 1.05 = 1.9914048
        # Plus environmental modifier for outdoor (1.0): 1.9914048
        
        length_converted = 1.0 + (1.2 * 0.2)  # 1.24
        width_converted = 1.0 + (0.8 * 0.2)   # 1.16
        expected_base = length_converted * 1.2 * width_converted * 1.0 * 1.1
        expected_with_root = expected_base * (1 + 0.5 * 0.1)
        
        self.assertAlmostEqual(yield_value, expected_with_root, places=4)
        self.assertGreater(yield_value, 0)
    
    def test_calculate_base_yield_with_different_environments(self):
        """Test yield calculation with different environmental conditions."""
        # Test indoor environment
        indoor_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        indoor_yield = self.forecaster._calculate_base_yield(
            self.test_traits, indoor_conditions
        )
        
        # Test greenhouse environment
        greenhouse_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        greenhouse_yield = self.forecaster._calculate_base_yield(
            self.test_traits, greenhouse_conditions
        )
        
        outdoor_yield = self.forecaster._calculate_base_yield(
            self.test_traits, self.test_conditions
        )
        
        # Greenhouse should have highest yield (1.2x modifier)
        # Outdoor should be baseline (1.0x modifier)
        # Indoor should be lowest (0.9x modifier)
        self.assertGreater(greenhouse_yield, outdoor_yield)
        self.assertGreater(outdoor_yield, indoor_yield)
    
    def test_calculate_productivity_gain(self):
        """Test productivity gain calculation against baseline varieties."""
        # Test with yield higher than baseline
        high_yield = 120.0
        gain = self.forecaster._calculate_productivity_gain(self.test_traits, high_yield)
        
        # Baseline average is (100 + 95) / 2 = 97.5
        # Gain should be (120 - 97.5) / 97.5 * 100 = 23.08%
        expected_gain = ((120.0 - 97.5) / 97.5) * 100
        self.assertAlmostEqual(gain, expected_gain, places=1)
        
        # Test with yield lower than baseline
        low_yield = 80.0
        loss = self.forecaster._calculate_productivity_gain(self.test_traits, low_yield)
        
        expected_loss = ((80.0 - 97.5) / 97.5) * 100
        self.assertAlmostEqual(loss, expected_loss, places=1)
        self.assertLess(loss, 0)  # Should be negative (loss)
    
    def test_estimate_harvest_time_different_techniques(self):
        """Test harvest time estimation for different breeding techniques."""
        techniques_to_test = [
            BreedingTechnique.CROSS_POLLINATION,
            BreedingTechnique.SELF_POLLINATION,
            BreedingTechnique.GRAFTING,
            BreedingTechnique.CLONING
        ]
        
        harvest_times = {}
        for technique in techniques_to_test:
            min_time, max_time = self.forecaster._estimate_harvest_time(
                technique, self.test_traits, self.test_conditions
            )
            harvest_times[technique] = (min_time, max_time)
            
            # Validate time range
            self.assertGreater(min_time, 0)
            self.assertGreater(max_time, min_time)
        
        # Cross-pollination should take longest (1.5x modifier)
        # Cloning should be fastest (0.8x modifier)
        cross_time = harvest_times[BreedingTechnique.CROSS_POLLINATION][0]
        clone_time = harvest_times[BreedingTechnique.CLONING][0]
        self.assertGreater(cross_time, clone_time)
    
    def test_forecast_yield_complete(self):
        """Test complete yield forecasting functionality."""
        forecast = self.forecaster.forecast_yield(
            self.test_traits, 
            self.test_conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        # Validate forecast structure
        self.assertIsInstance(forecast, YieldForecast)
        self.assertGreater(forecast.estimated_yield, 0)
        self.assertIsInstance(forecast.productivity_gain_percent, (int, float))
        self.assertEqual(len(forecast.harvest_time_months), 2)
        self.assertGreater(forecast.harvest_time_months[1], forecast.harvest_time_months[0])
        self.assertEqual(len(forecast.confidence_interval), 2)
        self.assertIsInstance(forecast.assumptions, list)
        self.assertGreater(len(forecast.assumptions), 0)
    
    def test_confidence_interval_calculation(self):
        """Test confidence interval calculation based on data quality."""
        # Test with high-quality traits (more traits, high breeding potential)
        high_quality_traits = TraitAnalysis(
            genotype="HIGH001",
            normalized_traits={
                "length": 1.2,
                "width": 0.8,
                "root_fill": 0.5,
                "growth_rate": 1.1
            },
            composite_score=0.85,
            breeding_potential=0.9,
            dominant_traits=["length", "growth_rate"],
            improvement_areas=[]
        )
        
        high_yield = 100.0
        high_ci = self.forecaster._calculate_confidence_interval(
            high_yield, high_quality_traits, self.test_conditions
        )
        
        # Test with low-quality traits (fewer traits, low breeding potential)
        low_quality_traits = TraitAnalysis(
            genotype="LOW001",
            normalized_traits={
                "length": 0.5
            },
            composite_score=0.3,
            breeding_potential=0.2,
            dominant_traits=[],
            improvement_areas=["length", "width"]
        )
        
        low_ci = self.forecaster._calculate_confidence_interval(
            high_yield, low_quality_traits, self.test_conditions
        )
        
        # High-quality data should have narrower confidence interval
        high_range = high_ci[1] - high_ci[0]
        low_range = low_ci[1] - low_ci[0]
        self.assertLess(high_range, low_range)
    
    def test_environmental_modifier_space_constraints(self):
        """Test environmental modifier with different space constraints."""
        # Small space (< 1 sq meter)
        small_space_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=0.5,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Large space (> 10 sq meters)
        large_space_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=15.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        small_modifier = self.forecaster._get_environmental_modifier(small_space_conditions)
        normal_modifier = self.forecaster._get_environmental_modifier(self.test_conditions)
        large_modifier = self.forecaster._get_environmental_modifier(large_space_conditions)
        
        # Large space should have highest modifier, small space lowest
        self.assertGreater(large_modifier, normal_modifier)
        self.assertGreater(normal_modifier, small_modifier)
    
    def test_assumptions_generation(self):
        """Test generation of forecast assumptions."""
        assumptions = self.forecaster._generate_assumptions(
            self.test_traits, 
            self.test_conditions,
            BreedingTechnique.CROSS_POLLINATION
        )
        
        # Check that key assumptions are included
        assumption_text = " ".join(assumptions)
        self.assertIn("length × width × growth rate", assumption_text)
        self.assertIn("outdoor", assumption_text)
        self.assertIn("cross_pollination", assumption_text)
        self.assertIn("5.0 square meters", assumption_text)
    
    def test_yield_calculation_with_missing_traits(self):
        """Test yield calculation when some traits are missing."""
        incomplete_traits = TraitAnalysis(
            genotype="INCOMPLETE001",
            normalized_traits={
                "length": 1.0
                # Missing width and root_fill
            },
            composite_score=0.5,
            breeding_potential=0.6,
            dominant_traits=["length"],
            improvement_areas=["width"]
        )
        
        yield_value = self.forecaster._calculate_base_yield(
            incomplete_traits, self.test_conditions
        )
        
        # Should still calculate yield with default values for missing traits
        self.assertGreater(yield_value, 0)
    
    def test_negative_yield_prevention(self):
        """Test that yield calculations never return negative values."""
        # Create traits with very low values
        low_traits = TraitAnalysis(
            genotype="LOW001",
            normalized_traits={
                "length": -2.0,
                "width": -1.5,
                "root_fill": -1.0
            },
            composite_score=0.1,
            breeding_potential=0.1,
            dominant_traits=[],
            improvement_areas=["length", "width", "root_fill"]
        )
        
        yield_value = self.forecaster._calculate_base_yield(low_traits, self.test_conditions)
        
        # Yield should never be negative
        self.assertGreaterEqual(yield_value, 0.0)


if __name__ == '__main__':
    unittest.main()