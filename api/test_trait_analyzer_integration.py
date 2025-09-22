"""
Integration tests for TraitAnalyzer with the breeding system.

Tests the integration between TraitAnalyzer and existing breeding models.
"""
import unittest
from trait_analyzer import TraitAnalyzer
from breeding_models import TraitAnalysis, GrowingConditions, Environment, ExperienceLevel, TimeAvailability


class TestTraitAnalyzerIntegration(unittest.TestCase):
    """Integration test cases for TraitAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = TraitAnalyzer()
    
    def test_integration_with_breeding_models(self):
        """Test that TraitAnalyzer integrates properly with breeding models."""
        # Test data that might come from the QML predictor
        genotype = "TEST_142500"
        raw_predictions = {
            "pred_length": 6.2,
            "pred_width": 3.8,
            "pred_root_fill": -0.5,
            "pred_growth_rate": 1.3
        }
        
        # Clean up prediction names (remove 'pred_' prefix)
        clean_predictions = {
            key.replace('pred_', ''): value 
            for key, value in raw_predictions.items()
        }
        
        # Perform trait analysis
        analysis = self.analyzer.analyze_traits(genotype, clean_predictions)
        
        # Verify the analysis is a proper TraitAnalysis object
        self.assertIsInstance(analysis, TraitAnalysis)
        self.assertEqual(analysis.genotype, genotype)
        
        # Verify all required fields are present and valid
        self.assertIsInstance(analysis.normalized_traits, dict)
        self.assertIsInstance(analysis.composite_score, float)
        self.assertIsInstance(analysis.breeding_potential, float)
        self.assertIsInstance(analysis.dominant_traits, list)
        self.assertIsInstance(analysis.improvement_areas, list)
        
        # Verify breeding potential is in valid range
        self.assertGreaterEqual(analysis.breeding_potential, 0.0)
        self.assertLessEqual(analysis.breeding_potential, 1.0)
        
        # Verify trait categorization makes sense
        for trait in analysis.dominant_traits:
            self.assertIn(trait, analysis.normalized_traits)
            self.assertGreaterEqual(analysis.normalized_traits[trait], self.analyzer.strength_threshold)
        
        for trait in analysis.improvement_areas:
            self.assertIn(trait, analysis.normalized_traits)
            self.assertLessEqual(analysis.normalized_traits[trait], self.analyzer.weakness_threshold)
    
    def test_real_world_prediction_format(self):
        """Test with realistic prediction data format from the API."""
        # Simulate data that might come from the multi-trait prediction endpoint
        api_response = {
            "Genotype": "143934",
            "pred_length": 5.8,
            "pred_width": 4.2,
            "pred_root_fill": 0.3,
            "pred_growth_rate": 1.1,
            "composite_score": 0.75
        }
        
        # Extract trait predictions
        trait_predictions = {
            key.replace('pred_', ''): value 
            for key, value in api_response.items() 
            if key.startswith('pred_')
        }
        
        # Analyze traits
        analysis = self.analyzer.analyze_traits(api_response["Genotype"], trait_predictions)
        
        # Verify analysis is valid
        self.assertEqual(analysis.genotype, "143934")
        self.assertGreater(len(analysis.normalized_traits), 0)
        
        # Test advanced analysis features
        patterns = self.analyzer.detect_trait_patterns(analysis.normalized_traits)
        self.assertIsInstance(patterns, dict)
        self.assertIn("balanced_profile", patterns)
        self.assertIn("specialist_profile", patterns)
        
        priorities = self.analyzer.identify_breeding_priorities(analysis.normalized_traits)
        self.assertIsInstance(priorities, dict)
        self.assertIn("preserve", priorities)
        self.assertIn("improve", priorities)
    
    def test_cross_comparison_workflow(self):
        """Test the workflow for comparing two genotypes for breeding."""
        # Create two genotype analyses
        genotype1_predictions = {
            "length": 6.5,    # Strong
            "width": 2.8,     # Weak
            "root_fill": 0.2,
            "growth_rate": 1.4 # Strong
        }
        
        genotype2_predictions = {
            "length": 4.2,    # Weak
            "width": 4.8,     # Strong
            "root_fill": -0.3,
            "growth_rate": 0.9 # Weak
        }
        
        analysis1 = self.analyzer.analyze_traits("GEN_001", genotype1_predictions)
        analysis2 = self.analyzer.analyze_traits("GEN_002", genotype2_predictions)
        
        # Compare genotypes
        comparison = self.analyzer.compare_genotypes(analysis1, analysis2)
        
        # Verify comparison results
        self.assertEqual(comparison["genotype1"], "GEN_001")
        self.assertEqual(comparison["genotype2"], "GEN_002")
        
        # Should find complementary traits (length and width)
        self.assertGreater(len(comparison["complementary_traits"]), 0)
        
        # Should have reasonable complementarity score
        self.assertGreaterEqual(comparison["complementarity_score"], 0.0)
        self.assertLessEqual(comparison["complementarity_score"], 1.0)
        
        # Should have breeding synergy score
        self.assertGreaterEqual(comparison["breeding_synergy"], 0.0)
        self.assertLessEqual(comparison["breeding_synergy"], 1.0)
    
    def test_population_stats_update_workflow(self):
        """Test updating population statistics with new data."""
        # Initial analysis
        initial_predictions = {"length": 5.0, "width": 3.0}
        initial_analysis = self.analyzer.analyze_traits("TEST", initial_predictions)
        initial_z_score = initial_analysis.normalized_traits["length"]
        
        # Update population stats
        new_stats = {
            "length": {"mean": 6.0, "std": 1.0, "min": 3.0, "max": 9.0}
        }
        self.analyzer.update_population_stats(new_stats)
        
        # Re-analyze with updated stats
        updated_analysis = self.analyzer.analyze_traits("TEST", initial_predictions)
        updated_z_score = updated_analysis.normalized_traits["length"]
        
        # Z-score should be different due to updated population stats
        self.assertNotEqual(initial_z_score, updated_z_score)
        
        # With new mean of 6.0, a value of 5.0 should have negative z-score
        self.assertLess(updated_z_score, 0.0)
    
    def test_error_handling_integration(self):
        """Test error handling in integration scenarios."""
        # Test with missing traits
        incomplete_predictions = {"length": 5.0}  # Missing other traits
        
        analysis = self.analyzer.analyze_traits("TEST", incomplete_predictions)
        
        # Should still work with partial data
        self.assertEqual(analysis.genotype, "TEST")
        self.assertIn("length", analysis.normalized_traits)
        self.assertIsInstance(analysis.composite_score, float)
        
        # Test with invalid trait names
        invalid_predictions = {
            "length": 5.0,
            "invalid_trait": 10.0,  # Should be ignored
            "width": 3.0
        }
        
        analysis = self.analyzer.analyze_traits("TEST", invalid_predictions)
        
        # Should ignore invalid traits
        self.assertIn("length", analysis.normalized_traits)
        self.assertIn("width", analysis.normalized_traits)
        self.assertNotIn("invalid_trait", analysis.normalized_traits)


if __name__ == "__main__":
    unittest.main()