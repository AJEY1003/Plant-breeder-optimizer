"""
Integration tests for YieldForecaster with existing breeding system components.

Tests integration with TraitAnalyzer and BreedingRecommender components.
"""
import unittest
import tempfile
import json
from pathlib import Path

from yield_forecaster import YieldForecaster
from trait_analyzer import TraitAnalyzer
from breeding_models import (
    TraitAnalysis, GrowingConditions, BreedingTechnique,
    Environment, ExperienceLevel, TimeAvailability
)


class TestYieldForecasterIntegration(unittest.TestCase):
    """Integration test cases for YieldForecaster."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        
        # Create test configuration files
        self._create_test_configs()
        
        # Initialize components
        self.yield_forecaster = YieldForecaster(config_dir=str(self.config_dir))
        self.trait_analyzer = TraitAnalyzer()
        
        # Test data
        self.test_predictions = {
            "length": 6.2,
            "width": 3.8,
            "root_fill": 2.1
        }
        
        self.test_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=8.0,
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
    
    def test_integration_with_trait_analyzer(self):
        """Test YieldForecaster integration with TraitAnalyzer output."""
        # Analyze traits using TraitAnalyzer
        trait_analysis = self.trait_analyzer.analyze_traits(
            genotype="INTEGRATION_TEST_001",
            raw_predictions=self.test_predictions
        )
        
        # Generate yield forecast using analyzed traits
        forecast = self.yield_forecaster.forecast_yield(
            trait_analysis,
            self.test_conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        # Validate integration results
        self.assertIsNotNone(forecast)
        self.assertGreater(forecast.estimated_yield, 0)
        self.assertIsInstance(forecast.productivity_gain_percent, (int, float))
        self.assertEqual(len(forecast.harvest_time_months), 2)
        self.assertGreater(len(forecast.assumptions), 0)
        
        # Check that trait analysis data is properly used
        self.assertIn("INTEGRATION_TEST_001", trait_analysis.genotype)
        self.assertIn("length", trait_analysis.normalized_traits)
        self.assertIn("width", trait_analysis.normalized_traits)
    
    def test_yield_forecast_with_different_breeding_techniques(self):
        """Test yield forecasting with different breeding techniques."""
        # Analyze traits
        trait_analysis = self.trait_analyzer.analyze_traits(
            genotype="TECHNIQUE_TEST_001",
            raw_predictions=self.test_predictions
        )
        
        # Test all breeding techniques
        forecasts = {}
        for technique in BreedingTechnique:
            forecast = self.yield_forecaster.forecast_yield(
                trait_analysis,
                self.test_conditions,
                technique
            )
            forecasts[technique] = forecast
        
        # Validate that all techniques produce valid forecasts
        for technique, forecast in forecasts.items():
            self.assertGreater(forecast.estimated_yield, 0,
                             f"Technique {technique} should have positive yield")
            self.assertGreater(forecast.harvest_time_months[1], 
                             forecast.harvest_time_months[0],
                             f"Technique {technique} should have valid time range")
        
        # Validate that different techniques have different timing
        cloning_time = forecasts[BreedingTechnique.CLONING].harvest_time_months[0]
        cross_time = forecasts[BreedingTechnique.CROSS_POLLINATION].harvest_time_months[0]
        
        # Cloning should be faster than cross-pollination
        self.assertLess(cloning_time, cross_time,
                       "Cloning should be faster than cross-pollination")
    
    def test_yield_forecast_with_varying_trait_quality(self):
        """Test yield forecasting with different trait quality levels."""
        # High-quality traits
        high_quality_predictions = {
            "length": 8.5,
            "width": 4.2,
            "root_fill": 3.8
        }
        
        high_traits = self.trait_analyzer.analyze_traits(
            genotype="HIGH_QUALITY_001",
            raw_predictions=high_quality_predictions
        )
        
        high_forecast = self.yield_forecaster.forecast_yield(
            high_traits,
            self.test_conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        # Low-quality traits
        low_quality_predictions = {
            "length": 3.2,
            "width": 2.1,
            "root_fill": 1.5
        }
        
        low_traits = self.trait_analyzer.analyze_traits(
            genotype="LOW_QUALITY_001",
            raw_predictions=low_quality_predictions
        )
        
        low_forecast = self.yield_forecaster.forecast_yield(
            low_traits,
            self.test_conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        # High-quality traits should generally produce better forecasts
        self.assertGreater(high_forecast.estimated_yield, low_forecast.estimated_yield,
                          "High-quality traits should have higher estimated yield")
        
        # High-quality traits should have better productivity gains
        self.assertGreater(high_forecast.productivity_gain_percent,
                          low_forecast.productivity_gain_percent,
                          "High-quality traits should have better productivity gains")
    
    def test_yield_forecast_with_extreme_conditions(self):
        """Test yield forecasting with extreme growing conditions."""
        # Analyze standard traits
        trait_analysis = self.trait_analyzer.analyze_traits(
            genotype="EXTREME_TEST_001",
            raw_predictions=self.test_predictions
        )
        
        # Test extreme conditions
        extreme_conditions = [
            # Very small space, beginner, low time
            GrowingConditions(
                environment=Environment.INDOOR,
                climate_zone="arid",
                space_available=0.2,
                experience_level=ExperienceLevel.BEGINNER,
                available_time=TimeAvailability.LOW
            ),
            # Very large space, advanced, high time
            GrowingConditions(
                environment=Environment.GREENHOUSE,
                climate_zone="tropical",
                space_available=50.0,
                experience_level=ExperienceLevel.ADVANCED,
                available_time=TimeAvailability.HIGH
            )
        ]
        
        forecasts = []
        for conditions in extreme_conditions:
            forecast = self.yield_forecaster.forecast_yield(
                trait_analysis,
                conditions,
                BreedingTechnique.GRAFTING
            )
            forecasts.append(forecast)
        
        # Both should produce valid forecasts
        for i, forecast in enumerate(forecasts):
            self.assertGreater(forecast.estimated_yield, 0,
                             f"Extreme condition {i} should have positive yield")
            self.assertGreater(forecast.harvest_time_months[1],
                             forecast.harvest_time_months[0],
                             f"Extreme condition {i} should have valid time range")
        
        # Optimal conditions should generally be better than challenging ones
        challenging_forecast, optimal_forecast = forecasts
        self.assertGreater(optimal_forecast.estimated_yield,
                          challenging_forecast.estimated_yield,
                          "Optimal conditions should have higher yield")
    
    def test_forecast_assumptions_accuracy(self):
        """Test that forecast assumptions accurately reflect input conditions."""
        # Analyze traits
        trait_analysis = self.trait_analyzer.analyze_traits(
            genotype="ASSUMPTION_TEST_001",
            raw_predictions=self.test_predictions
        )
        
        # Test specific conditions
        test_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="mediterranean",
            space_available=12.5,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        forecast = self.yield_forecaster.forecast_yield(
            trait_analysis,
            test_conditions,
            BreedingTechnique.CROSS_POLLINATION
        )
        
        # Check that assumptions reflect the input conditions
        assumption_text = " ".join(forecast.assumptions).lower()
        
        self.assertIn("outdoor", assumption_text,
                     "Assumptions should mention outdoor environment")
        self.assertIn("12.5 square meters", assumption_text,
                     "Assumptions should mention space available")
        self.assertIn("cross_pollination", assumption_text,
                     "Assumptions should mention breeding technique")
    
    def test_productivity_gain_calculation_accuracy(self):
        """Test that productivity gain calculations are consistent."""
        # Test with different trait sets to ensure consistent behavior
        trait_set_1 = {
            "length": 6.0,
            "width": 3.5,
            "root_fill": 2.0
        }
        
        traits_1 = self.trait_analyzer.analyze_traits(
            genotype="TRAIT_SET_1",
            raw_predictions=trait_set_1
        )
        
        forecast_1 = self.yield_forecaster.forecast_yield(
            traits_1,
            self.test_conditions
        )
        
        # Test with different trait set
        trait_set_2 = {
            "length": 4.0,
            "width": 3.0,
            "root_fill": 1.5
        }
        
        traits_2 = self.trait_analyzer.analyze_traits(
            genotype="TRAIT_SET_2",
            raw_predictions=trait_set_2
        )
        
        forecast_2 = self.yield_forecaster.forecast_yield(
            traits_2,
            self.test_conditions
        )
        
        # Both forecasts should be valid
        self.assertGreater(forecast_1.estimated_yield, 0,
                          "First forecast should have positive yield")
        self.assertGreater(forecast_2.estimated_yield, 0,
                          "Second forecast should have positive yield")
        
        # Productivity gains should be numeric
        self.assertIsInstance(forecast_1.productivity_gain_percent, (int, float),
                             "Productivity gain should be numeric")
        self.assertIsInstance(forecast_2.productivity_gain_percent, (int, float),
                             "Productivity gain should be numeric")


if __name__ == '__main__':
    unittest.main()