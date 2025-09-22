"""
Integration test to verify the breeding configuration system works with the existing API.
"""
import unittest
import tempfile
import shutil
import os
from pathlib import Path

from breeding_config import BreedingConfigLoader, load_all_configs
from breeding_models import (
    TraitAnalysis, GrowingConditions, YieldForecast, BreedingAdvice,
    TechniqueRecommendation, BreedingTechnique, Environment, 
    ExperienceLevel, TimeAvailability
)


class TestBreedingSystemIntegration(unittest.TestCase):
    """Integration tests for the breeding recommendation system."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.config_loader = BreedingConfigLoader(self.test_dir)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)
    
    def test_complete_workflow_simulation(self):
        """Test a complete workflow from configuration to breeding advice."""
        # Load configurations
        breeding_rules, growth_models, variety_baselines = load_all_configs(self.test_dir)
        
        # Verify configurations are loaded
        self.assertIsNotNone(breeding_rules)
        self.assertIsNotNone(growth_models)
        self.assertIsNotNone(variety_baselines)
        
        # Create sample trait analysis (simulating QML predictor output)
        trait_analysis = TraitAnalysis(
            genotype="test_genotype_123",
            normalized_traits={
                "length": 0.85,
                "width": 0.72,
                "root_fill": 0.45,
                "composite_score": 0.78
            },
            composite_score=0.78,
            breeding_potential=0.82,
            dominant_traits=["length", "composite_score"],
            improvement_areas=["root_fill"]
        )
        
        # Create growing conditions
        growing_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=15.5,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Create yield forecast
        yield_forecast = YieldForecast(
            estimated_yield=125.0,
            productivity_gain_percent=18.5,
            harvest_time_months=(3.2, 4.1),
            confidence_interval=(0.75, 0.92),
            assumptions=[
                "Optimal greenhouse conditions maintained",
                "No major pest issues",
                "Regular monitoring and care"
            ]
        )
        
        # Create technique recommendation
        technique_recommendation = TechniqueRecommendation(
            technique=BreedingTechnique.CROSS_POLLINATION,
            confidence=0.87,
            reasoning="High breeding potential with complementary traits available",
            steps=[
                "Identify compatible breeding partners",
                "Prepare pollination materials",
                "Perform controlled cross-pollination",
                "Monitor seed development",
                "Harvest and plant F1 generation"
            ],
            resources_needed=[
                "Pollination brushes",
                "Isolation bags",
                "Labels and markers",
                "Growing medium"
            ],
            success_rate=0.78,
            time_to_results="3.5-4 months"
        )
        
        # Create complete breeding advice
        breeding_advice = BreedingAdvice(
            primary_recommendation=technique_recommendation,
            alternative_options=[],
            yield_forecast=yield_forecast,
            user_friendly_summary="Cross this variety with high-performing partners to improve root characteristics while maintaining excellent length traits. Expected 18.5% productivity gain with harvest in 3.5-4 months.",
            detailed_steps=[
                "Select breeding partners with strong root fill characteristics",
                "Set up controlled pollination environment",
                "Perform cross-pollination during optimal flowering period",
                "Monitor seed development and collect mature seeds",
                "Plant F1 generation and evaluate offspring traits"
            ],
            warnings_and_tips=[
                "Monitor for genetic incompatibility signs",
                "Maintain detailed breeding records",
                "Consider backup pollination attempts"
            ]
        )
        
        # Verify the complete breeding advice structure
        self.assertEqual(breeding_advice.primary_recommendation.technique, BreedingTechnique.CROSS_POLLINATION)
        self.assertGreater(breeding_advice.yield_forecast.productivity_gain_percent, 0)
        self.assertTrue(len(breeding_advice.detailed_steps) > 0)
        self.assertTrue(len(breeding_advice.warnings_and_tips) > 0)
        
        print("✅ Complete breeding recommendation workflow simulation successful")
    
    def test_configuration_file_creation(self):
        """Test that all configuration files are created with valid content."""
        # Load configurations (this should create default files)
        breeding_rules, growth_models, variety_baselines = load_all_configs(self.test_dir)
        
        # Verify files exist
        config_dir = Path(self.test_dir)
        self.assertTrue((config_dir / "breeding_rules.json").exists())
        self.assertTrue((config_dir / "growth_models.json").exists())
        self.assertTrue((config_dir / "variety_baselines.json").exists())
        
        # Verify content structure
        self.assertIn('composite_score_threshold', breeding_rules.cross_pollination_rules)
        self.assertIn('trait_stability_threshold', breeding_rules.self_pollination_rules)
        self.assertIn('root_fill_threshold', breeding_rules.grafting_rules)
        self.assertIn('exceptional_trait_threshold', breeding_rules.cloning_rules)
        
        self.assertIn('length_factor', growth_models.base_growth_rates)
        self.assertIn('indoor', growth_models.environmental_modifiers)
        self.assertIn('cross_pollination', growth_models.technique_time_modifiers)
        
        self.assertTrue(len(variety_baselines.baseline_varieties) > 0)
        self.assertIn('excellent', variety_baselines.productivity_standards)
        
        print("✅ Configuration file creation and validation successful")
    
    def test_data_model_interoperability(self):
        """Test that data models work together correctly."""
        # Test enum conversions
        env_from_string = Environment("greenhouse")
        self.assertEqual(env_from_string, Environment.GREENHOUSE)
        
        technique_from_string = BreedingTechnique("cloning")
        self.assertEqual(technique_from_string, BreedingTechnique.CLONING)
        
        # Test data model validation chains
        conditions = GrowingConditions(
            environment="indoor",  # String conversion
            climate_zone="tropical",
            space_available=8.0,
            experience_level="beginner",  # String conversion
            available_time="low"  # String conversion
        )
        
        self.assertEqual(conditions.environment, Environment.INDOOR)
        self.assertEqual(conditions.experience_level, ExperienceLevel.BEGINNER)
        self.assertEqual(conditions.available_time, TimeAvailability.LOW)
        
        print("✅ Data model interoperability test successful")


if __name__ == '__main__':
    unittest.main()