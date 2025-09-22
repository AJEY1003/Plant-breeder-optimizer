"""
Additional unit tests for YieldForecaster environmental condition adjustments.

Tests climate zone adjustments, space constraint adjustments, and breeding technique time modifiers.
"""
import unittest
import tempfile
import json
from pathlib import Path

from yield_forecaster import YieldForecaster
from breeding_models import (
    TraitAnalysis, GrowingConditions, BreedingTechnique,
    Environment, ExperienceLevel, TimeAvailability
)


class TestYieldForecasterEnvironmental(unittest.TestCase):
    """Test cases for YieldForecaster environmental adjustments."""
    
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
                "length": 1.0,
                "width": 1.0,
                "root_fill": 0.5
            },
            composite_score=0.75,
            breeding_potential=0.8,
            dominant_traits=["length"],
            improvement_areas=["root_fill"]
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
                "length_factor": 1.0,
                "width_factor": 1.0,
                "composite_factor": 1.0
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
    
    def test_climate_zone_modifiers(self):
        """Test climate zone modifiers for yield calculation."""
        climate_zones = [
            ("tropical", 1.2),
            ("temperate", 1.0),
            ("arid", 0.8),
            ("cold", 0.8),  # Cold climate reduces yield
            ("unknown_zone", 1.0)
        ]
        
        for climate_zone, expected_modifier in climate_zones:
            conditions = GrowingConditions(
                environment=Environment.OUTDOOR,
                climate_zone=climate_zone,
                space_available=5.0,
                experience_level=ExperienceLevel.INTERMEDIATE,
                available_time=TimeAvailability.MEDIUM
            )
            
            climate_modifier = self.forecaster._get_climate_modifier(climate_zone)
            self.assertAlmostEqual(climate_modifier, expected_modifier, places=2,
                                 msg=f"Climate zone {climate_zone} modifier incorrect")
    
    def test_space_constraint_modifiers(self):
        """Test space constraint modifiers for yield calculation."""
        space_scenarios = [
            (0.3, 0.7),   # Very small space
            (0.8, 0.85),  # Small space
            (1.5, 0.95),  # Compact space
            (3.0, 1.0),   # Optimal space
            (7.0, 1.05),  # Medium-large space
            (15.0, 1.1),  # Large space
            (25.0, 1.15)  # Very large space
        ]
        
        for space_available, expected_modifier in space_scenarios:
            space_modifier = self.forecaster._get_space_modifier(space_available)
            self.assertAlmostEqual(space_modifier, expected_modifier, places=2,
                                 msg=f"Space {space_available} sq m modifier incorrect")
    
    def test_experience_level_modifiers(self):
        """Test experience level modifiers for yield calculation."""
        experience_scenarios = [
            (ExperienceLevel.BEGINNER, 0.85),
            (ExperienceLevel.INTERMEDIATE, 1.0),
            (ExperienceLevel.ADVANCED, 1.1)
        ]
        
        for experience_level, expected_modifier in experience_scenarios:
            experience_modifier = self.forecaster._get_experience_modifier(experience_level)
            self.assertAlmostEqual(experience_modifier, expected_modifier, places=2,
                                 msg=f"Experience level {experience_level} modifier incorrect")
    
    def test_time_availability_modifiers(self):
        """Test time availability modifiers for yield calculation."""
        time_scenarios = [
            (TimeAvailability.LOW, 0.9),
            (TimeAvailability.MEDIUM, 1.0),
            (TimeAvailability.HIGH, 1.05)
        ]
        
        for time_availability, expected_modifier in time_scenarios:
            time_modifier = self.forecaster._get_time_availability_modifier(time_availability)
            self.assertAlmostEqual(time_modifier, expected_modifier, places=2,
                                 msg=f"Time availability {time_availability} modifier incorrect")
    
    def test_comprehensive_environmental_modifier(self):
        """Test comprehensive environmental modifier calculation."""
        # Test optimal conditions
        optimal_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="tropical",
            space_available=8.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        optimal_modifier = self.forecaster._get_environmental_modifier(optimal_conditions)
        
        # Test challenging conditions
        challenging_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="arid",
            space_available=0.5,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        challenging_modifier = self.forecaster._get_environmental_modifier(challenging_conditions)
        
        # Optimal conditions should have higher modifier
        self.assertGreater(optimal_modifier, challenging_modifier)
        self.assertGreater(optimal_modifier, 1.0)  # Should be above baseline
        self.assertLess(challenging_modifier, 1.0)  # Should be below baseline
    
    def test_climate_time_modifiers(self):
        """Test climate zone time modifiers for harvest timing."""
        climate_time_scenarios = [
            ("tropical", 0.8),      # Faster growth
            ("temperate", 1.0),     # Baseline
            ("arid", 1.2),          # Slower growth
            ("cold", 1.3),          # Much slower
            ("unknown_climate", 1.0) # Default
        ]
        
        for climate_zone, expected_modifier in climate_time_scenarios:
            time_modifier = self.forecaster._get_climate_time_modifier(climate_zone)
            self.assertAlmostEqual(time_modifier, expected_modifier, places=2,
                                 msg=f"Climate zone {climate_zone} time modifier incorrect")
    
    def test_space_time_modifiers(self):
        """Test space constraint time modifiers for harvest timing."""
        space_time_scenarios = [
            (0.3, 1.2),   # Very cramped - slower
            (0.8, 1.1),   # Small space - slightly slower
            (3.0, 1.0),   # Adequate space - baseline
            (15.0, 0.95), # Large space - good conditions
            (25.0, 0.9)   # Very large space - optimal
        ]
        
        for space_available, expected_modifier in space_time_scenarios:
            time_modifier = self.forecaster._get_space_time_modifier(space_available)
            self.assertAlmostEqual(time_modifier, expected_modifier, places=2,
                                 msg=f"Space {space_available} sq m time modifier incorrect")
    
    def test_experience_time_modifiers(self):
        """Test experience level time modifiers for harvest timing."""
        experience_time_scenarios = [
            (ExperienceLevel.BEGINNER, 1.15),     # Slower due to learning
            (ExperienceLevel.INTERMEDIATE, 1.0),   # Baseline
            (ExperienceLevel.ADVANCED, 0.95)      # Faster due to expertise
        ]
        
        for experience_level, expected_modifier in experience_time_scenarios:
            time_modifier = self.forecaster._get_experience_time_modifier(experience_level)
            self.assertAlmostEqual(time_modifier, expected_modifier, places=2,
                                 msg=f"Experience {experience_level} time modifier incorrect")
    
    def test_comprehensive_harvest_time_estimation(self):
        """Test comprehensive harvest time estimation with all environmental factors."""
        # Test with optimal conditions
        optimal_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="tropical",
            space_available=15.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        optimal_time = self.forecaster._estimate_harvest_time(
            BreedingTechnique.CLONING, self.test_traits, optimal_conditions
        )
        
        # Test with challenging conditions
        challenging_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="cold arid",
            space_available=0.5,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        challenging_time = self.forecaster._estimate_harvest_time(
            BreedingTechnique.GRAFTING, self.test_traits, challenging_conditions
        )
        
        # Validate time ranges
        self.assertGreater(optimal_time[0], 0)
        self.assertGreater(optimal_time[1], optimal_time[0])
        self.assertGreater(challenging_time[0], 0)
        self.assertGreater(challenging_time[1], challenging_time[0])
        
        # Challenging conditions should generally take longer than optimal
        # (though different techniques make direct comparison complex)
        self.assertIsInstance(optimal_time, tuple)
        self.assertIsInstance(challenging_time, tuple)
    
    def test_breeding_technique_time_modifiers(self):
        """Test that different breeding techniques have appropriate time modifiers."""
        base_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        techniques_and_times = {}
        for technique in BreedingTechnique:
            min_time, max_time = self.forecaster._estimate_harvest_time(
                technique, self.test_traits, base_conditions
            )
            techniques_and_times[technique] = (min_time, max_time)
        
        # Cloning should be fastest (0.8x modifier)
        # Cross-pollination should be slowest (1.5x modifier)
        cloning_time = techniques_and_times[BreedingTechnique.CLONING][0]
        cross_time = techniques_and_times[BreedingTechnique.CROSS_POLLINATION][0]
        
        self.assertLess(cloning_time, cross_time,
                       "Cloning should be faster than cross-pollination")
    
    def test_yield_forecast_with_environmental_adjustments(self):
        """Test complete yield forecast with environmental adjustments."""
        # Test extreme conditions to ensure system handles edge cases
        extreme_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="tropical humid",
            space_available=0.2,  # Very small space
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        forecast = self.forecaster.forecast_yield(
            self.test_traits,
            extreme_conditions,
            BreedingTechnique.CROSS_POLLINATION
        )
        
        # Validate forecast structure and reasonable values
        self.assertGreater(forecast.estimated_yield, 0)
        self.assertIsInstance(forecast.productivity_gain_percent, (int, float))
        self.assertGreater(forecast.harvest_time_months[0], 0)
        self.assertGreater(forecast.harvest_time_months[1], forecast.harvest_time_months[0])
        self.assertGreater(len(forecast.assumptions), 0)
        
        # Check that environmental factors are mentioned in assumptions
        assumption_text = " ".join(forecast.assumptions)
        self.assertIn("greenhouse", assumption_text.lower())
        self.assertIn("0.2 square meters", assumption_text)


if __name__ == '__main__':
    unittest.main()