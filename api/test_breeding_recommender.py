"""
Unit tests for the BreedingRecommender class.

Tests the technique recommendation logic, confidence scoring system,
and recommendation generation functionality.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, List

from breeding_recommender import BreedingRecommender, RecommendationConfidence, SuccessRate
from breeding_models import (
    TraitAnalysis, BreedingRecommendation, TechniqueRecommendation,
    BreedingTechnique, GrowingConditions, Environment, ExperienceLevel, TimeAvailability
)
from breeding_rule_engine import BreedingRuleEngine


class TestBreedingRecommender(unittest.TestCase):
    """Test cases for BreedingRecommender class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock rule engine to avoid configuration dependencies
        self.mock_rule_engine = Mock(spec=BreedingRuleEngine)
        
        # Create recommender with mocked rule engine
        with patch('breeding_recommender.get_config_loader'):
            self.recommender = BreedingRecommender(rule_engine=self.mock_rule_engine)
        
        # Sample trait analysis
        self.sample_trait_analysis = TraitAnalysis(
            genotype="TEST001",
            normalized_traits={
                "length": 0.8,
                "width": 0.6,
                "root_fill": -0.5,
                "growth_rate": 0.4
            },
            composite_score=0.7,
            breeding_potential=0.75,
            dominant_traits=["length"],
            improvement_areas=["root_fill"]
        )
        
        # Sample growing conditions
        self.sample_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Sample rule results
        self.sample_rule_results = [
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.8,
                rule_matches=["composite_score_threshold", "genetic_diversity_potential"],
                confidence=0.7
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.GRAFTING,
                score=0.6,
                rule_matches=["poor_root_performance"],
                confidence=0.8
            )
        ]
    
    def test_initialization_with_rule_engine(self):
        """Test BreedingRecommender initialization with provided rule engine."""
        recommender = BreedingRecommender(rule_engine=self.mock_rule_engine)
        self.assertEqual(recommender.rule_engine, self.mock_rule_engine)
        self.assertIsNotNone(recommender.base_success_rates)
        self.assertIsNotNone(recommender.base_time_to_results)
        self.assertIsNotNone(recommender.resource_requirements)
    
    @patch('breeding_recommender.get_config_loader')
    def test_initialization_without_rule_engine(self, mock_config_loader):
        """Test BreedingRecommender initialization without rule engine."""
        mock_config_loader.return_value.load_breeding_knowledge.return_value = {}
        
        recommender = BreedingRecommender()
        self.assertIsInstance(recommender.rule_engine, BreedingRuleEngine)
    
    def test_recommend_techniques_with_rule_results(self):
        """Test technique recommendation generation with provided rule results."""
        recommendations = self.recommender.recommend_techniques(
            self.sample_trait_analysis,
            self.sample_rule_results,
            self.sample_conditions
        )
        
        # Should generate recommendations for each rule result
        self.assertEqual(len(recommendations), 2)
        
        # Check that recommendations are TechniqueRecommendation objects
        for rec in recommendations:
            self.assertIsInstance(rec, TechniqueRecommendation)
            self.assertIsInstance(rec.technique, BreedingTechnique)
            self.assertIsInstance(rec.confidence, float)
            self.assertIsInstance(rec.reasoning, str)
            self.assertIsInstance(rec.steps, list)
            self.assertIsInstance(rec.resources_needed, list)
            self.assertIsInstance(rec.success_rate, float)
            self.assertIsInstance(rec.time_to_results, str)
        
        # Should be sorted by confidence (highest first)
        if len(recommendations) > 1:
            self.assertGreaterEqual(recommendations[0].confidence, recommendations[1].confidence)
    
    def test_recommend_techniques_without_rule_results(self):
        """Test technique recommendation when rule results are not provided."""
        # Mock rule engine to return sample results
        self.mock_rule_engine.evaluate_rules.return_value = self.sample_rule_results
        
        recommendations = self.recommender.recommend_techniques(
            self.sample_trait_analysis,
            growing_conditions=self.sample_conditions
        )
        
        # Should call rule engine and generate recommendations
        self.mock_rule_engine.evaluate_rules.assert_called_once_with(self.sample_trait_analysis)
        self.assertEqual(len(recommendations), 2)
    
    def test_confidence_score_calculation(self):
        """Test confidence score calculation logic."""
        rule_result = self.sample_rule_results[0]  # Cross-pollination with high score
        
        confidence = self.recommender._calculate_confidence_score(
            rule_result, self.sample_trait_analysis, self.sample_conditions
        )
        
        # Should be a valid confidence score
        self.assertIsInstance(confidence, float)
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
        
        # Should be reasonably high for good rule result
        self.assertGreater(confidence, 0.5)
    
    def test_confidence_score_with_incomplete_traits(self):
        """Test confidence adjustment for incomplete trait data."""
        incomplete_traits = TraitAnalysis(
            genotype="TEST002",
            normalized_traits={"length": 0.5},  # Only one trait
            composite_score=0.5,
            breeding_potential=0.5,
            dominant_traits=[],
            improvement_areas=[]
        )
        
        rule_result = self.sample_rule_results[0]
        
        confidence = self.recommender._calculate_confidence_score(
            rule_result, incomplete_traits, None
        )
        
        # Should have lower confidence due to incomplete data
        self.assertLess(confidence, 0.75)
    
    def test_conditions_confidence_factor(self):
        """Test growing conditions confidence factor calculation."""
        # Test beginner with easy technique (cloning)
        beginner_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=2.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        factor = self.recommender._get_conditions_confidence_factor(
            BreedingTechnique.CLONING, beginner_conditions
        )
        self.assertGreater(factor, 1.0)  # Should boost confidence for easy technique
        
        # Test beginner with hard technique (cross-pollination)
        factor = self.recommender._get_conditions_confidence_factor(
            BreedingTechnique.CROSS_POLLINATION, beginner_conditions
        )
        self.assertLess(factor, 1.0)  # Should reduce confidence for hard technique
        
        # Test advanced user
        advanced_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=10.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        factor = self.recommender._get_conditions_confidence_factor(
            BreedingTechnique.GRAFTING, advanced_conditions
        )
        self.assertGreater(factor, 1.0)  # Should boost confidence for advanced user
    
    def test_reasoning_generation(self):
        """Test reasoning string generation."""
        rule_result = BreedingRecommendation(
            technique=BreedingTechnique.CROSS_POLLINATION,
            score=0.8,
            rule_matches=["composite_score_threshold", "genetic_diversity_potential"],
            confidence=0.7
        )
        
        reasoning = self.recommender._generate_reasoning(rule_result, self.sample_trait_analysis)
        
        self.assertIsInstance(reasoning, str)
        self.assertGreater(len(reasoning), 10)  # Should be meaningful text
        self.assertIn("Recommended because:", reasoning)
        
        # Should mention strong traits
        if self.sample_trait_analysis.dominant_traits:
            self.assertIn("length", reasoning)
    
    def test_cross_pollination_steps_generation(self):
        """Test cross-pollination step generation."""
        steps = self.recommender._get_cross_pollination_steps(
            self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(steps, list)
        self.assertGreater(len(steps), 5)  # Should have multiple steps
        
        # Should contain key cross-pollination steps
        step_text = " ".join(steps)
        self.assertIn("parent", step_text.lower())
        self.assertIn("pollen", step_text.lower())
        self.assertIn("isolate", step_text.lower())
        
        # Should include trait-specific guidance for root_fill improvement
        self.assertIn("root", step_text.lower())
    
    def test_self_pollination_steps_generation(self):
        """Test self-pollination step generation."""
        steps = self.recommender._get_self_pollination_steps(
            self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(steps, list)
        self.assertGreater(len(steps), 5)
        
        step_text = " ".join(steps)
        self.assertIn("self", step_text.lower())
        self.assertIn("isolate", step_text.lower())
        self.assertIn("seed", step_text.lower())
    
    def test_grafting_steps_generation(self):
        """Test grafting step generation."""
        steps = self.recommender._get_grafting_steps(
            self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(steps, list)
        self.assertGreater(len(steps), 5)
        
        step_text = " ".join(steps)
        self.assertIn("rootstock", step_text.lower())
        self.assertIn("scion", step_text.lower())
        self.assertIn("graft", step_text.lower())
        
        # Should include guidance for root improvement
        self.assertIn("root", step_text.lower())
    
    def test_cloning_steps_generation(self):
        """Test cloning step generation."""
        steps = self.recommender._get_cloning_steps(
            self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(steps, list)
        self.assertGreater(len(steps), 5)
        
        step_text = " ".join(steps)
        self.assertIn("cutting", step_text.lower())
        self.assertIn("root", step_text.lower())
        self.assertIn("humidity", step_text.lower())
        
        # Should mention preserving strong traits
        if self.sample_trait_analysis.dominant_traits:
            self.assertIn("length", step_text)
    
    def test_resource_requirements_basic(self):
        """Test basic resource requirement retrieval."""
        resources = self.recommender._get_technique_resources(
            BreedingTechnique.CROSS_POLLINATION, None
        )
        
        self.assertIsInstance(resources, list)
        self.assertGreater(len(resources), 3)
        
        # Should contain expected cross-pollination resources
        resource_text = " ".join(resources).lower()
        self.assertIn("parent", resource_text)
        self.assertIn("pollination", resource_text)
    
    def test_resource_requirements_with_conditions(self):
        """Test resource requirements adjusted for growing conditions."""
        indoor_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=2.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.MEDIUM
        )
        
        resources = self.recommender._get_technique_resources(
            BreedingTechnique.CLONING, indoor_conditions
        )
        
        # Should include growing lights for indoor environment
        resource_text = " ".join(resources).lower()
        self.assertIn("light", resource_text)
    
    def test_success_rate_calculation(self):
        """Test success rate calculation."""
        success_rate = self.recommender._calculate_success_rate(
            BreedingTechnique.CLONING, self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(success_rate, float)
        self.assertGreaterEqual(success_rate, 0.1)
        self.assertLessEqual(success_rate, 0.95)
        
        # Should be reasonably high for cloning (easy technique)
        self.assertGreater(success_rate, 0.6)
    
    def test_success_rate_with_high_potential(self):
        """Test success rate boost for high breeding potential."""
        high_potential_traits = TraitAnalysis(
            genotype="TEST003",
            normalized_traits={"length": 1.5, "width": 1.2, "root_fill": 0.8, "growth_rate": 1.0},
            composite_score=1.2,
            breeding_potential=0.9,  # Very high potential
            dominant_traits=["length", "width", "root_fill"],
            improvement_areas=[]
        )
        
        success_rate = self.recommender._calculate_success_rate(
            BreedingTechnique.CROSS_POLLINATION, high_potential_traits, self.sample_conditions
        )
        
        # Should be higher than base rate due to high potential
        base_rate = self.recommender.base_success_rates[BreedingTechnique.CROSS_POLLINATION]
        self.assertGreater(success_rate, base_rate)
    
    def test_time_estimate_generation(self):
        """Test time estimate generation."""
        time_estimate = self.recommender._generate_time_estimate(
            BreedingTechnique.CLONING, self.sample_trait_analysis, self.sample_conditions
        )
        
        self.assertIsInstance(time_estimate, str)
        self.assertIn("month", time_estimate.lower())
        
        # Should contain numeric values
        self.assertTrue(any(char.isdigit() for char in time_estimate))
    
    def test_time_estimate_indoor_adjustment(self):
        """Test time estimate adjustment for indoor growing."""
        indoor_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=3.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        time_estimate = self.recommender._generate_time_estimate(
            BreedingTechnique.GRAFTING, self.sample_trait_analysis, indoor_conditions
        )
        
        # Should be faster than base time due to controlled environment
        self.assertIsInstance(time_estimate, str)
        self.assertIn("month", time_estimate.lower())
    
    def test_confidence_level_descriptions(self):
        """Test confidence level description conversion."""
        # Test various confidence levels
        self.assertEqual(
            self.recommender.get_confidence_level_description(0.9),
            RecommendationConfidence.VERY_HIGH.value
        )
        self.assertEqual(
            self.recommender.get_confidence_level_description(0.7),
            RecommendationConfidence.HIGH.value
        )
        self.assertEqual(
            self.recommender.get_confidence_level_description(0.5),
            RecommendationConfidence.MODERATE.value
        )
        self.assertEqual(
            self.recommender.get_confidence_level_description(0.3),
            RecommendationConfidence.LOW.value
        )
        self.assertEqual(
            self.recommender.get_confidence_level_description(0.1),
            RecommendationConfidence.VERY_LOW.value
        )
    
    def test_success_rate_descriptions(self):
        """Test success rate description conversion."""
        # Test various success rates
        self.assertEqual(
            self.recommender.get_success_rate_description(0.9),
            SuccessRate.VERY_HIGH.value
        )
        self.assertEqual(
            self.recommender.get_success_rate_description(0.75),
            SuccessRate.HIGH.value
        )
        self.assertEqual(
            self.recommender.get_success_rate_description(0.6),
            SuccessRate.MODERATE.value
        )
        self.assertEqual(
            self.recommender.get_success_rate_description(0.4),
            SuccessRate.LOW.value
        )
        self.assertEqual(
            self.recommender.get_success_rate_description(0.2),
            SuccessRate.VERY_LOW.value
        )
    
    def test_empty_rule_results(self):
        """Test handling of empty rule results."""
        recommendations = self.recommender.recommend_techniques(
            self.sample_trait_analysis,
            rule_results=[],
            growing_conditions=self.sample_conditions
        )
        
        # Should return empty list for no rule results
        self.assertEqual(len(recommendations), 0)
    
    def test_invalid_technique_handling(self):
        """Test handling of invalid or unknown techniques."""
        # This should be handled gracefully without crashing
        invalid_rule_result = BreedingRecommendation(
            technique=BreedingTechnique.CLONING,  # Valid technique
            score=0.5,
            rule_matches=["unknown_rule"],
            confidence=0.5
        )
        
        # Should not crash and should generate some recommendation
        recommendations = self.recommender.recommend_techniques(
            self.sample_trait_analysis,
            rule_results=[invalid_rule_result],
            growing_conditions=self.sample_conditions
        )
        
        self.assertEqual(len(recommendations), 1)
        self.assertIsInstance(recommendations[0], TechniqueRecommendation)
    
    def test_recommendation_sorting(self):
        """Test that recommendations are properly sorted by confidence."""
        # Create rule results with different confidence levels
        rule_results = [
            BreedingRecommendation(
                technique=BreedingTechnique.GRAFTING,
                score=0.5,
                rule_matches=["poor_root_performance"],
                confidence=0.6
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.8,
                rule_matches=["composite_score_threshold"],
                confidence=0.9
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CLONING,
                score=0.7,
                rule_matches=["exceptional_traits"],
                confidence=0.7
            )
        ]
        
        recommendations = self.recommender.recommend_techniques(
            self.sample_trait_analysis,
            rule_results=rule_results,
            growing_conditions=self.sample_conditions
        )
        
        # Should be sorted by confidence (highest first)
        self.assertEqual(len(recommendations), 3)
        for i in range(len(recommendations) - 1):
            self.assertGreaterEqual(recommendations[i].confidence, recommendations[i + 1].confidence)


if __name__ == '__main__':
    unittest.main()