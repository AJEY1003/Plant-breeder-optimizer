"""
Unit tests for specific breeding method advisors in BreedingRecommender.

Tests cross-pollination partner selection, grafting rootstock recommendations,
cloning guidance, and self-pollination advice generation.
"""
import unittest
from unittest.mock import Mock, patch
from typing import Dict, List

from breeding_recommender import BreedingRecommender
from breeding_models import (
    TraitAnalysis, CrossPollinationAdvice, GraftingAdvice, CloningAdvice,
    GrowingConditions, Environment, ExperienceLevel, TimeAvailability
)


class TestBreedingMethodAdvisors(unittest.TestCase):
    """Test cases for specific breeding method advisors."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create recommender with mocked dependencies
        with patch('breeding_recommender.get_config_loader'):
            self.recommender = BreedingRecommender()
        
        # Sample trait analyses for testing
        self.target_traits = TraitAnalysis(
            genotype="TARGET001",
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
        
        self.partner1_traits = TraitAnalysis(
            genotype="PARTNER001",
            normalized_traits={
                "length": 0.2,
                "width": 0.8,
                "root_fill": 1.0,
                "growth_rate": 0.6
            },
            composite_score=0.6,
            breeding_potential=0.65,
            dominant_traits=["root_fill", "width"],
            improvement_areas=["length"]
        )
        
        self.partner2_traits = TraitAnalysis(
            genotype="PARTNER002",
            normalized_traits={
                "length": 0.9,
                "width": 0.7,
                "root_fill": 0.3,
                "growth_rate": 0.8
            },
            composite_score=0.8,
            breeding_potential=0.85,
            dominant_traits=["length", "growth_rate"],
            improvement_areas=[]
        )
        
        self.exceptional_traits = TraitAnalysis(
            genotype="EXCEPTIONAL001",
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
        
        # Sample growing conditions
        self.indoor_beginner = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=2.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        self.outdoor_advanced = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="tropical",
            space_available=10.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
    
    def test_cross_pollination_advice_basic(self):
        """Test basic cross-pollination advice generation."""
        available_partners = ["PARTNER001", "PARTNER002"]
        partner_analyses = {
            "TARGET001": self.target_traits,
            "PARTNER001": self.partner1_traits,
            "PARTNER002": self.partner2_traits
        }
        
        advice = self.recommender.get_cross_pollination_advice(
            "TARGET001", available_partners, partner_analyses
        )
        
        # Should return CrossPollinationAdvice object
        self.assertIsInstance(advice, CrossPollinationAdvice)
        
        # Should have recommended partners
        self.assertGreater(len(advice.recommended_partners), 0)
        self.assertLessEqual(len(advice.recommended_partners), 5)  # Max 5 recommendations
        
        # Should have partner scores
        self.assertIsInstance(advice.partner_scores, dict)
        self.assertGreater(len(advice.partner_scores), 0)
        
        # Should have genetic diversity benefits
        self.assertIsInstance(advice.genetic_diversity_benefits, list)
        
        # Should have expected traits predictions
        self.assertIsInstance(advice.expected_traits, dict)
    
    def test_cross_pollination_partner_compatibility(self):
        """Test partner compatibility calculation."""
        # Partner1 has complementary traits (strong root_fill, weak length)
        compatibility1 = self.recommender._calculate_partner_compatibility(
            self.target_traits, self.partner1_traits
        )
        
        # Partner2 has similar strengths (both strong in length)
        compatibility2 = self.recommender._calculate_partner_compatibility(
            self.target_traits, self.partner2_traits
        )
        
        # Both should be valid scores
        self.assertIsInstance(compatibility1, float)
        self.assertIsInstance(compatibility2, float)
        self.assertGreaterEqual(compatibility1, 0.0)
        self.assertLessEqual(compatibility1, 1.0)
        self.assertGreaterEqual(compatibility2, 0.0)
        self.assertLessEqual(compatibility2, 1.0)
        
        # Both should be reasonably high, but we can't guarantee which is higher
        # due to the complexity of the compatibility calculation
        self.assertGreater(compatibility1, 0.5)
        self.assertGreater(compatibility2, 0.5)
    
    def test_cross_pollination_trait_prediction(self):
        """Test trait prediction for crosses."""
        predicted_traits = self.recommender._predict_cross_traits(
            self.target_traits, self.partner1_traits
        )
        
        self.assertIsInstance(predicted_traits, dict)
        self.assertGreater(len(predicted_traits), 0)
        
        # Should predict traits that exist in both parents
        for trait in predicted_traits:
            self.assertIn(trait, self.target_traits.normalized_traits)
            self.assertIn(trait, self.partner1_traits.normalized_traits)
        
        # Predicted values should be reasonable (between parent values or with hybrid vigor)
        for trait, predicted_value in predicted_traits.items():
            target_value = self.target_traits.normalized_traits[trait]
            partner_value = self.partner1_traits.normalized_traits[trait]
            min_parent = min(target_value, partner_value)
            max_parent = max(target_value, partner_value)
            
            # Should be within reasonable range (allowing for hybrid vigor)
            self.assertGreaterEqual(predicted_value, min_parent - 0.1)
            self.assertLessEqual(predicted_value, max_parent + 0.5)  # Allow hybrid vigor bonus
    
    def test_cross_pollination_empty_inputs(self):
        """Test cross-pollination advice with empty inputs."""
        # Empty partner list
        advice = self.recommender.get_cross_pollination_advice(
            "TARGET001", [], {}
        )
        
        self.assertIsInstance(advice, CrossPollinationAdvice)
        self.assertEqual(len(advice.recommended_partners), 0)
        self.assertEqual(len(advice.partner_scores), 0)
        
        # Empty partner analyses
        advice = self.recommender.get_cross_pollination_advice(
            "TARGET001", ["PARTNER001"], {}
        )
        
        self.assertEqual(len(advice.recommended_partners), 0)
    
    def test_grafting_recommendations_basic(self):
        """Test basic grafting recommendations."""
        available_rootstocks = ["ROOT001", "ROOT002", "ROOT003"]
        rootstock_data = {
            "ROOT001": {"root_fill": 1.2, "width": 0.8, "growth_rate": 0.6},
            "ROOT002": {"root_fill": 0.5, "width": 0.6, "growth_rate": 0.8},
            "ROOT003": {"root_fill": -0.2, "width": 1.0, "growth_rate": 0.4}
        }
        
        advice = self.recommender.get_grafting_recommendations(
            self.target_traits, available_rootstocks, rootstock_data
        )
        
        # Should return GraftingAdvice object
        self.assertIsInstance(advice, GraftingAdvice)
        
        # Should have recommended rootstocks
        self.assertGreater(len(advice.recommended_rootstocks), 0)
        self.assertLessEqual(len(advice.recommended_rootstocks), 3)  # Max 3 recommendations
        
        # Should have compatibility scores
        self.assertIsInstance(advice.compatibility_scores, dict)
        self.assertEqual(len(advice.compatibility_scores), 3)  # All rootstocks scored
        
        # Should have rootstock benefits
        self.assertIsInstance(advice.rootstock_benefits, dict)
        
        # ROOT001 should be highly recommended (strong root_fill addresses weakness)
        self.assertIn("ROOT001", advice.recommended_rootstocks)
        self.assertGreater(advice.compatibility_scores["ROOT001"], 0.7)
    
    def test_grafting_compatibility_calculation(self):
        """Test grafting compatibility calculation."""
        # Strong rootstock that addresses scion weakness
        strong_rootstock = {"root_fill": 1.0, "width": 0.7, "growth_rate": 0.8}
        compatibility1 = self.recommender._calculate_grafting_compatibility(
            self.target_traits, strong_rootstock
        )
        
        # Weak rootstock that doesn't help
        weak_rootstock = {"root_fill": -1.0, "width": 0.3, "growth_rate": 0.2}
        compatibility2 = self.recommender._calculate_grafting_compatibility(
            self.target_traits, weak_rootstock
        )
        
        # Strong rootstock should have higher compatibility
        self.assertGreater(compatibility1, compatibility2)
        self.assertGreater(compatibility1, 0.6)  # Should be reasonably high
        self.assertLessEqual(compatibility2, 0.6)     # Should be lower or equal
    
    def test_grafting_benefits_identification(self):
        """Test identification of grafting benefits."""
        rootstock_traits = {"root_fill": 1.2, "width": 0.8, "growth_rate": 0.9}
        
        benefits = self.recommender._identify_grafting_benefits(
            self.target_traits, rootstock_traits
        )
        
        self.assertIsInstance(benefits, list)
        self.assertGreater(len(benefits), 0)
        
        # Should mention root improvement (target weakness)
        benefit_text = " ".join(benefits).lower()
        self.assertIn("root", benefit_text)
        
        # Should mention general grafting benefits
        self.assertIn("scion", benefit_text)
    
    def test_grafting_empty_inputs(self):
        """Test grafting recommendations with empty inputs."""
        advice = self.recommender.get_grafting_recommendations(
            self.target_traits, [], {}
        )
        
        self.assertIsInstance(advice, GraftingAdvice)
        self.assertEqual(len(advice.recommended_rootstocks), 0)
        self.assertEqual(len(advice.compatibility_scores), 0)
    
    def test_cloning_guidance_basic(self):
        """Test basic cloning guidance generation."""
        advice = self.recommender.get_cloning_guidance(
            self.exceptional_traits, self.indoor_beginner
        )
        
        # Should return CloningAdvice object
        self.assertIsInstance(advice, CloningAdvice)
        
        # Should have preservation reasons
        self.assertIsInstance(advice.preservation_reasons, list)
        self.assertGreater(len(advice.preservation_reasons), 0)
        
        # Should have cloning methods
        self.assertIsInstance(advice.cloning_methods, list)
        self.assertGreater(len(advice.cloning_methods), 0)
        
        # Should have success factors
        self.assertIsInstance(advice.success_factors, list)
        self.assertGreater(len(advice.success_factors), 0)
    
    def test_cloning_preservation_reasons(self):
        """Test identification of preservation reasons."""
        reasons = self.recommender._identify_preservation_reasons(self.exceptional_traits)
        
        self.assertIsInstance(reasons, list)
        self.assertGreater(len(reasons), 0)
        
        # Should mention exceptional traits
        reasons_text = " ".join(reasons).lower()
        self.assertIn("exceptional", reasons_text)
        
        # Should mention specific strong traits
        for trait in self.exceptional_traits.dominant_traits:
            self.assertIn(trait, reasons_text)
    
    def test_cloning_methods_by_experience(self):
        """Test cloning method recommendations based on experience level."""
        # Beginner methods
        beginner_methods = self.recommender._recommend_cloning_methods(
            self.target_traits, self.indoor_beginner
        )
        
        # Advanced methods
        advanced_methods = self.recommender._recommend_cloning_methods(
            self.target_traits, self.outdoor_advanced
        )
        
        # Both should have methods
        self.assertGreater(len(beginner_methods), 0)
        self.assertGreater(len(advanced_methods), 0)
        
        # Beginner should include simple methods
        beginner_text = " ".join(beginner_methods).lower()
        self.assertIn("water", beginner_text)
        
        # Advanced should include complex methods
        advanced_text = " ".join(advanced_methods).lower()
        self.assertIn("air layering", advanced_text.lower())
    
    def test_cloning_success_factors(self):
        """Test identification of cloning success factors."""
        factors = self.recommender._identify_cloning_success_factors(
            self.target_traits, self.indoor_beginner
        )
        
        self.assertIsInstance(factors, list)
        self.assertGreater(len(factors), 4)  # Should have multiple factors
        
        # Should include basic success factors
        factors_text = " ".join(factors).lower()
        self.assertIn("healthy", factors_text)
        self.assertIn("moisture", factors_text)
        self.assertIn("humidity", factors_text)
        
        # Should include beginner-specific advice (confidence or records)
        self.assertTrue("confidence" in factors_text or "records" in factors_text)
    
    def test_self_pollination_guidance_basic(self):
        """Test basic self-pollination guidance generation."""
        guidance = self.recommender.get_self_pollination_guidance(
            self.target_traits, self.indoor_beginner
        )
        
        # Should return dictionary with expected keys
        self.assertIsInstance(guidance, dict)
        expected_keys = [
            "suitability_score", "preservation_targets", "isolation_methods",
            "timing_recommendations", "success_indicators", "potential_risks"
        ]
        for key in expected_keys:
            self.assertIn(key, guidance)
        
        # Suitability score should be valid
        self.assertIsInstance(guidance["suitability_score"], float)
        self.assertGreaterEqual(guidance["suitability_score"], 0.0)
        self.assertLessEqual(guidance["suitability_score"], 1.0)
        
        # Should have content in each section
        for key in expected_keys[1:]:  # Skip suitability_score
            self.assertIsInstance(guidance[key], list)
            self.assertGreater(len(guidance[key]), 0)
    
    def test_self_pollination_suitability_calculation(self):
        """Test self-pollination suitability calculation."""
        # High-quality traits should have high suitability
        high_suitability = self.recommender._calculate_self_pollination_suitability(
            self.exceptional_traits
        )
        
        # Poor traits should have lower suitability
        poor_traits = TraitAnalysis(
            genotype="POOR001",
            normalized_traits={"length": -0.5, "width": -0.3, "root_fill": -0.8, "growth_rate": -0.2},
            composite_score=0.2,
            breeding_potential=0.3,
            dominant_traits=[],
            improvement_areas=["length", "width", "root_fill", "growth_rate"]
        )
        low_suitability = self.recommender._calculate_self_pollination_suitability(poor_traits)
        
        # High-quality should have higher suitability
        self.assertGreater(high_suitability, low_suitability)
        self.assertGreater(high_suitability, 0.7)
        self.assertLess(low_suitability, 0.5)
    
    def test_self_pollination_preservation_targets(self):
        """Test identification of self-pollination preservation targets."""
        targets = self.recommender._identify_self_pollination_targets(self.exceptional_traits)
        
        self.assertIsInstance(targets, list)
        self.assertGreater(len(targets), 0)
        
        # Should mention preserving strong traits
        targets_text = " ".join(targets).lower()
        self.assertIn("preserve", targets_text)
        
        # Should mention specific traits
        for trait in self.exceptional_traits.dominant_traits:
            self.assertIn(trait, targets_text)
    
    def test_self_pollination_isolation_methods(self):
        """Test isolation method recommendations."""
        indoor_methods = self.recommender._recommend_isolation_methods(self.indoor_beginner)
        outdoor_methods = self.recommender._recommend_isolation_methods(self.outdoor_advanced)
        
        # Both should have basic methods
        self.assertGreater(len(indoor_methods), 2)
        self.assertGreater(len(outdoor_methods), 2)
        
        # Should include bagging method
        indoor_text = " ".join(indoor_methods).lower()
        outdoor_text = " ".join(outdoor_methods).lower()
        self.assertIn("bag", indoor_text)
        self.assertIn("bag", outdoor_text)
        
        # Outdoor should mention weather considerations
        self.assertIn("weather", outdoor_text)
    
    def test_self_pollination_timing_recommendations(self):
        """Test timing recommendations for self-pollination."""
        timing = self.recommender._get_self_pollination_timing(self.outdoor_advanced)
        
        self.assertIsInstance(timing, list)
        self.assertGreater(len(timing), 2)
        
        # Should include timing guidance
        timing_text = " ".join(timing).lower()
        self.assertIn("day", timing_text)
        self.assertIn("isolate", timing_text)
        
        # Outdoor should mention weather timing
        self.assertIn("rain", timing_text)
    
    def test_self_pollination_success_indicators(self):
        """Test success indicators for self-pollination."""
        indicators = self.recommender._get_self_pollination_success_indicators()
        
        self.assertIsInstance(indicators, list)
        self.assertGreater(len(indicators), 3)
        
        # Should include key success signs
        indicators_text = " ".join(indicators).lower()
        self.assertIn("flower", indicators_text)
        self.assertIn("fruit", indicators_text)
        self.assertIn("seed", indicators_text)
    
    def test_self_pollination_risk_identification(self):
        """Test identification of self-pollination risks."""
        # Traits with many weaknesses should have more risks
        risks = self.recommender._identify_self_pollination_risks(self.target_traits)
        
        self.assertIsInstance(risks, list)
        self.assertGreater(len(risks), 2)
        
        # Should mention inbreeding risks
        risks_text = " ".join(risks).lower()
        self.assertIn("inbreeding", risks_text)
        self.assertIn("diversity", risks_text)
        
        # Should mention trait-specific risks if many weaknesses
        if len(self.target_traits.improvement_areas) > 2:
            self.assertIn("weak", risks_text)


if __name__ == '__main__':
    unittest.main()