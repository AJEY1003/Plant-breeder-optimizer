"""
Integration test for the complete BreedingRecommender system.

Tests the full workflow from trait analysis to specific breeding recommendations.
"""
import unittest
from unittest.mock import patch

from breeding_recommender import BreedingRecommender
from breeding_models import (
    TraitAnalysis, BreedingRecommendation, BreedingTechnique,
    GrowingConditions, Environment, ExperienceLevel, TimeAvailability
)
from breeding_rule_engine import BreedingRuleEngine


class TestBreedingRecommenderIntegration(unittest.TestCase):
    """Integration tests for the complete breeding recommendation system."""
    
    def setUp(self):
        """Set up test fixtures."""
        with patch('breeding_recommender.get_config_loader'):
            self.recommender = BreedingRecommender()
        
        # Sample trait analysis for a plant with mixed characteristics
        self.sample_traits = TraitAnalysis(
            genotype="INTEGRATION_TEST_001",
            normalized_traits={
                "length": 0.8,      # Strong
                "width": 0.6,       # Good
                "root_fill": -0.5,  # Weak
                "growth_rate": 0.4  # Average
            },
            composite_score=0.7,
            breeding_potential=0.75,
            dominant_traits=["length"],
            improvement_areas=["root_fill"]
        )
        
        # Sample growing conditions
        self.growing_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Sample rule results that would come from the rule engine
        self.rule_results = [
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
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CLONING,
                score=0.5,
                rule_matches=["preservation_worthiness"],
                confidence=0.6
            )
        ]
    
    def test_complete_recommendation_workflow(self):
        """Test the complete recommendation generation workflow."""
        # Generate technique recommendations
        recommendations = self.recommender.recommend_techniques(
            self.sample_traits,
            self.rule_results,
            self.growing_conditions
        )
        
        # Should generate recommendations for all rule results
        self.assertEqual(len(recommendations), 3)
        
        # Each recommendation should be complete and valid
        for rec in recommendations:
            self.assertIsNotNone(rec.technique)
            self.assertGreater(rec.confidence, 0.0)
            self.assertLessEqual(rec.confidence, 1.0)
            self.assertIsInstance(rec.reasoning, str)
            self.assertGreater(len(rec.reasoning), 10)
            self.assertIsInstance(rec.steps, list)
            self.assertGreater(len(rec.steps), 3)
            self.assertIsInstance(rec.resources_needed, list)
            self.assertGreater(len(rec.resources_needed), 2)
            self.assertGreater(rec.success_rate, 0.0)
            self.assertLessEqual(rec.success_rate, 1.0)
            self.assertIsInstance(rec.time_to_results, str)
            self.assertIn("month", rec.time_to_results.lower())
        
        # Should be sorted by confidence (highest first)
        for i in range(len(recommendations) - 1):
            self.assertGreaterEqual(recommendations[i].confidence, recommendations[i + 1].confidence)
    
    def test_cross_pollination_advice_integration(self):
        """Test cross-pollination advice generation with realistic data."""
        # Sample partner data
        available_partners = ["PARTNER_A", "PARTNER_B", "PARTNER_C"]
        partner_analyses = {
            "INTEGRATION_TEST_001": self.sample_traits,
            "PARTNER_A": TraitAnalysis(
                genotype="PARTNER_A",
                normalized_traits={"length": 0.2, "width": 0.8, "root_fill": 1.0, "growth_rate": 0.6},
                composite_score=0.6,
                breeding_potential=0.65,
                dominant_traits=["root_fill", "width"],
                improvement_areas=["length"]
            ),
            "PARTNER_B": TraitAnalysis(
                genotype="PARTNER_B",
                normalized_traits={"length": 0.9, "width": 0.7, "root_fill": 0.3, "growth_rate": 0.8},
                composite_score=0.8,
                breeding_potential=0.85,
                dominant_traits=["length", "growth_rate"],
                improvement_areas=[]
            ),
            "PARTNER_C": TraitAnalysis(
                genotype="PARTNER_C",
                normalized_traits={"length": -0.2, "width": 0.4, "root_fill": -0.8, "growth_rate": 0.2},
                composite_score=0.3,
                breeding_potential=0.35,
                dominant_traits=[],
                improvement_areas=["length", "root_fill"]
            )
        }
        
        advice = self.recommender.get_cross_pollination_advice(
            "INTEGRATION_TEST_001", available_partners, partner_analyses
        )
        
        # Should provide comprehensive advice
        self.assertGreater(len(advice.recommended_partners), 0)
        self.assertLessEqual(len(advice.recommended_partners), 3)
        
        # Should score all available partners
        self.assertEqual(len(advice.partner_scores), 3)
        
        # PARTNER_A should score highly due to complementary root_fill trait
        self.assertIn("PARTNER_A", advice.recommended_partners)
        self.assertGreater(advice.partner_scores["PARTNER_A"], 0.6)
        
        # PARTNER_C should score lowest due to poor overall performance
        self.assertLess(advice.partner_scores["PARTNER_C"], advice.partner_scores["PARTNER_A"])
        
        # Should identify genetic diversity benefits
        self.assertGreater(len(advice.genetic_diversity_benefits), 0)
        
        # Should predict traits for recommended partners
        for partner in advice.recommended_partners:
            if partner in advice.expected_traits:
                expected = advice.expected_traits[partner]
                self.assertIsInstance(expected, dict)
                self.assertGreater(len(expected), 0)
    
    def test_grafting_recommendations_integration(self):
        """Test grafting recommendations with realistic rootstock data."""
        available_rootstocks = ["ROOTSTOCK_STRONG", "ROOTSTOCK_MEDIUM", "ROOTSTOCK_WEAK"]
        rootstock_data = {
            "ROOTSTOCK_STRONG": {
                "root_fill": 1.5,      # Excellent roots
                "width": 0.8,          # Good structure
                "growth_rate": 0.7     # Good growth
            },
            "ROOTSTOCK_MEDIUM": {
                "root_fill": 0.3,      # Decent roots
                "width": 0.6,          # Average structure
                "growth_rate": 0.5     # Average growth
            },
            "ROOTSTOCK_WEAK": {
                "root_fill": -0.8,     # Poor roots
                "width": 0.2,          # Weak structure
                "growth_rate": 0.3     # Slow growth
            }
        }
        
        advice = self.recommender.get_grafting_recommendations(
            self.sample_traits, available_rootstocks, rootstock_data
        )
        
        # Should recommend the strong rootstock first
        self.assertIn("ROOTSTOCK_STRONG", advice.recommended_rootstocks)
        self.assertEqual(advice.recommended_rootstocks[0], "ROOTSTOCK_STRONG")
        
        # Strong rootstock should have highest compatibility
        self.assertGreater(
            advice.compatibility_scores["ROOTSTOCK_STRONG"],
            advice.compatibility_scores["ROOTSTOCK_WEAK"]
        )
        
        # Should identify specific benefits for strong rootstock
        strong_benefits = advice.rootstock_benefits["ROOTSTOCK_STRONG"]
        self.assertGreater(len(strong_benefits), 2)
        
        # Should mention root improvement (addresses scion weakness)
        benefits_text = " ".join(strong_benefits).lower()
        self.assertIn("root", benefits_text)
    
    def test_cloning_guidance_integration(self):
        """Test cloning guidance for exceptional traits."""
        exceptional_traits = TraitAnalysis(
            genotype="EXCEPTIONAL_CLONE_CANDIDATE",
            normalized_traits={
                "length": 1.5,
                "width": 1.2,
                "root_fill": 0.8,
                "growth_rate": 1.0
            },
            composite_score=1.2,
            breeding_potential=0.95,
            dominant_traits=["length", "width", "root_fill", "growth_rate"],
            improvement_areas=[]
        )
        
        advice = self.recommender.get_cloning_guidance(
            exceptional_traits, self.growing_conditions
        )
        
        # Should have strong preservation reasons
        self.assertGreater(len(advice.preservation_reasons), 2)
        
        # Should mention exceptional traits
        reasons_text = " ".join(advice.preservation_reasons).lower()
        self.assertIn("exceptional", reasons_text)
        
        # Should recommend multiple cloning methods
        self.assertGreater(len(advice.cloning_methods), 2)
        
        # Should include indoor-specific methods
        methods_text = " ".join(advice.cloning_methods).lower()
        self.assertIn("hydroponic", methods_text)
        
        # Should provide comprehensive success factors
        self.assertGreater(len(advice.success_factors), 4)
    
    def test_self_pollination_guidance_integration(self):
        """Test self-pollination guidance for stable traits."""
        stable_traits = TraitAnalysis(
            genotype="STABLE_SELF_POLLINATION_CANDIDATE",
            normalized_traits={
                "length": 0.8,
                "width": 0.7,
                "root_fill": 0.6,
                "growth_rate": 0.5
            },
            composite_score=0.8,
            breeding_potential=0.75,
            dominant_traits=["length", "width", "root_fill"],
            improvement_areas=[]
        )
        
        guidance = self.recommender.get_self_pollination_guidance(
            stable_traits, self.growing_conditions
        )
        
        # Should have high suitability score
        self.assertGreater(guidance["suitability_score"], 0.7)
        
        # Should identify preservation targets
        self.assertGreater(len(guidance["preservation_targets"]), 0)
        
        # Should provide isolation methods
        self.assertGreater(len(guidance["isolation_methods"]), 2)
        
        # Should include timing recommendations
        self.assertGreater(len(guidance["timing_recommendations"]), 2)
        
        # Should identify success indicators
        self.assertGreater(len(guidance["success_indicators"]), 3)
        
        # Should have minimal risks for stable traits
        self.assertGreater(len(guidance["potential_risks"]), 0)  # Always some risks
    
    def test_confidence_scoring_consistency(self):
        """Test that confidence scoring is consistent across techniques."""
        recommendations = self.recommender.recommend_techniques(
            self.sample_traits,
            self.rule_results,
            self.growing_conditions
        )
        
        # All confidence scores should be reasonable
        for rec in recommendations:
            self.assertGreaterEqual(rec.confidence, 0.3)  # Not too low
            self.assertLessEqual(rec.confidence, 1.0)     # Not above maximum
        
        # Higher rule scores should generally lead to higher confidence
        # (though other factors also influence confidence)
        rule_by_technique = {r.technique: r for r in self.rule_results}
        
        for rec in recommendations:
            rule_result = rule_by_technique[rec.technique]
            
            # Confidence should be influenced by rule score and confidence
            expected_min_confidence = min(0.9, rule_result.confidence * 0.8)
            self.assertGreaterEqual(rec.confidence, expected_min_confidence * 0.7)  # Allow some variance
    
    def test_resource_requirements_completeness(self):
        """Test that resource requirements are complete and appropriate."""
        recommendations = self.recommender.recommend_techniques(
            self.sample_traits,
            self.rule_results,
            self.growing_conditions
        )
        
        for rec in recommendations:
            # Should have reasonable number of resources
            self.assertGreaterEqual(len(rec.resources_needed), 3)
            self.assertLessEqual(len(rec.resources_needed), 10)
            
            # Resources should be technique-appropriate
            resources_text = " ".join(rec.resources_needed).lower()
            
            if rec.technique == BreedingTechnique.CROSS_POLLINATION:
                self.assertIn("parent", resources_text)
                self.assertIn("pollination", resources_text)
            elif rec.technique == BreedingTechnique.GRAFTING:
                self.assertIn("rootstock", resources_text)
                self.assertIn("graft", resources_text)
            elif rec.technique == BreedingTechnique.CLONING:
                self.assertIn("cutting", resources_text)
                self.assertIn("root", resources_text)
            
            # Indoor environment should add growing lights
            if self.growing_conditions.environment == Environment.INDOOR:
                self.assertIn("light", resources_text)


if __name__ == '__main__':
    unittest.main()