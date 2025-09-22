"""
Unit tests for the TraitAnalyzer class.

Tests trait normalization, composite scoring, and trait categorization algorithms.
"""
import unittest
import math
from typing import Dict, List
from trait_analyzer import TraitAnalyzer
from breeding_models import TraitAnalysis


class TestTraitAnalyzer(unittest.TestCase):
    """Test cases for TraitAnalyzer functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Custom population stats for testing
        self.test_stats = {
            "length": {"mean": 5.0, "std": 1.0, "min": 2.0, "max": 8.0},
            "width": {"mean": 3.0, "std": 0.5, "min": 1.0, "max": 5.0},
            "root_fill": {"mean": 0.0, "std": 1.0, "min": -3.0, "max": 3.0},
            "growth_rate": {"mean": 1.0, "std": 0.2, "min": 0.5, "max": 1.5}
        }
        
        self.analyzer = TraitAnalyzer(population_stats=self.test_stats)
    
    def test_initialization_with_custom_stats(self):
        """Test TraitAnalyzer initialization with custom population stats."""
        analyzer = TraitAnalyzer(population_stats=self.test_stats)
        self.assertEqual(analyzer.population_stats, self.test_stats)
    
    def test_initialization_with_default_stats(self):
        """Test TraitAnalyzer initialization with default stats."""
        analyzer = TraitAnalyzer()
        self.assertIsInstance(analyzer.population_stats, dict)
        self.assertIn("length", analyzer.population_stats)
        self.assertIn("width", analyzer.population_stats)
    
    def test_normalize_trait_basic(self):
        """Test basic trait normalization."""
        # Test exact mean (should be 0)
        z_score = self.analyzer.normalize_trait("length", 5.0)
        self.assertAlmostEqual(z_score, 0.0, places=6)
        
        # Test one standard deviation above mean (should be 1)
        z_score = self.analyzer.normalize_trait("length", 6.0)
        self.assertAlmostEqual(z_score, 1.0, places=6)
        
        # Test one standard deviation below mean (should be -1)
        z_score = self.analyzer.normalize_trait("length", 4.0)
        self.assertAlmostEqual(z_score, -1.0, places=6)
    
    def test_normalize_trait_edge_cases(self):
        """Test trait normalization edge cases."""
        # Test unknown trait
        with self.assertRaises(ValueError):
            self.analyzer.normalize_trait("unknown_trait", 5.0)
        
        # Test extreme values (should be clamped)
        z_score = self.analyzer.normalize_trait("length", 15.0)  # Very high value
        self.assertEqual(z_score, 4.0)  # Should be clamped to 4.0
        
        z_score = self.analyzer.normalize_trait("length", -10.0)  # Very low value
        self.assertEqual(z_score, -4.0)  # Should be clamped to -4.0
    
    def test_normalize_trait_zero_std(self):
        """Test trait normalization when standard deviation is zero."""
        # Create analyzer with zero std for one trait
        zero_std_stats = self.test_stats.copy()
        zero_std_stats["length"]["std"] = 0.0
        analyzer = TraitAnalyzer(population_stats=zero_std_stats)
        
        z_score = analyzer.normalize_trait("length", 5.0)
        self.assertEqual(z_score, 0.0)
    
    def test_normalize_traits_multiple(self):
        """Test normalization of multiple traits."""
        raw_predictions = {
            "length": 6.0,  # +1 std
            "width": 2.5,   # -1 std
            "root_fill": 1.0,  # +1 std
            "unknown_trait": 5.0  # Should be skipped
        }
        
        normalized = self.analyzer.normalize_traits(raw_predictions)
        
        self.assertAlmostEqual(normalized["length"], 1.0, places=6)
        self.assertAlmostEqual(normalized["width"], -1.0, places=6)
        self.assertAlmostEqual(normalized["root_fill"], 1.0, places=6)
        self.assertNotIn("unknown_trait", normalized)
    
    def test_calculate_composite_score(self):
        """Test composite score calculation."""
        # Test with all traits at mean (z-score = 0)
        normalized_traits = {
            "length": 0.0,
            "width": 0.0,
            "root_fill": 0.0,
            "growth_rate": 0.0
        }
        
        composite = self.analyzer.calculate_composite_score(normalized_traits)
        self.assertAlmostEqual(composite, 0.0, places=6)
        
        # Test with positive z-scores
        normalized_traits = {
            "length": 1.0,
            "width": 1.0,
            "root_fill": 1.0,
            "growth_rate": 1.0
        }
        
        composite = self.analyzer.calculate_composite_score(normalized_traits)
        self.assertAlmostEqual(composite, 1.0, places=6)
    
    def test_calculate_composite_score_weighted(self):
        """Test composite score calculation with different weights."""
        # Growth rate has highest weight (0.30)
        normalized_traits = {
            "length": 0.0,
            "width": 0.0,
            "root_fill": 0.0,
            "growth_rate": 2.0  # Only growth_rate is high
        }
        
        composite = self.analyzer.calculate_composite_score(normalized_traits)
        expected = 2.0 * 0.30  # Only growth_rate contributes
        self.assertAlmostEqual(composite, expected, places=6)
    
    def test_calculate_composite_score_unknown_traits(self):
        """Test composite score with unknown traits."""
        normalized_traits = {
            "unknown_trait1": 1.0,
            "unknown_trait2": 2.0
        }
        
        # Should use equal weighting for unknown traits
        composite = self.analyzer.calculate_composite_score(normalized_traits)
        expected = (1.0 + 2.0) / 2.0
        self.assertAlmostEqual(composite, expected, places=6)
    
    def test_calculate_composite_score_empty(self):
        """Test composite score with empty traits."""
        composite = self.analyzer.calculate_composite_score({})
        self.assertEqual(composite, 0.0)
    
    def test_calculate_breeding_potential(self):
        """Test breeding potential calculation."""
        # Test with z-score = 0 (should be ~0.5)
        normalized_traits = {"length": 0.0}
        potential = self.analyzer.calculate_breeding_potential(normalized_traits)
        self.assertAlmostEqual(potential, 0.5, places=2)
        
        # Test with positive z-score (should be > 0.5)
        normalized_traits = {"length": 2.0}
        potential = self.analyzer.calculate_breeding_potential(normalized_traits)
        self.assertGreater(potential, 0.5)
        self.assertLessEqual(potential, 1.0)
        
        # Test with negative z-score (should be < 0.5)
        normalized_traits = {"length": -2.0}
        potential = self.analyzer.calculate_breeding_potential(normalized_traits)
        self.assertLess(potential, 0.5)
        self.assertGreaterEqual(potential, 0.0)
    
    def test_identify_dominant_traits(self):
        """Test identification of dominant traits."""
        normalized_traits = {
            "length": 1.0,      # Above threshold (0.75)
            "width": 0.5,       # Below threshold
            "root_fill": -0.5,  # Below threshold
            "growth_rate": 2.0  # Above threshold
        }
        
        dominant = self.analyzer.identify_dominant_traits(normalized_traits)
        
        # Should identify length and growth_rate as dominant
        self.assertIn("length", dominant)
        self.assertIn("growth_rate", dominant)
        self.assertNotIn("width", dominant)
        self.assertNotIn("root_fill", dominant)
        
        # Should be sorted by z-score (growth_rate first)
        self.assertEqual(dominant[0], "growth_rate")
        self.assertEqual(dominant[1], "length")
    
    def test_identify_improvement_areas(self):
        """Test identification of improvement areas."""
        normalized_traits = {
            "length": 1.0,      # Above weakness threshold
            "width": 0.0,       # Above weakness threshold
            "root_fill": -1.0,  # Below threshold (-0.5)
            "growth_rate": -2.0 # Below threshold
        }
        
        improvements = self.analyzer.identify_improvement_areas(normalized_traits)
        
        # Should identify root_fill and growth_rate as needing improvement
        self.assertIn("root_fill", improvements)
        self.assertIn("growth_rate", improvements)
        self.assertNotIn("length", improvements)
        self.assertNotIn("width", improvements)
        
        # Should be sorted by z-score (growth_rate first, most negative)
        self.assertEqual(improvements[0], "growth_rate")
        self.assertEqual(improvements[1], "root_fill")
    
    def test_analyze_traits_complete(self):
        """Test complete trait analysis."""
        genotype = "TEST_001"
        raw_predictions = {
            "length": 6.0,    # +1 std (dominant)
            "width": 2.5,     # -1 std (improvement area)
            "root_fill": 0.0, # mean
            "growth_rate": 1.2 # +1 std (dominant)
        }
        
        analysis = self.analyzer.analyze_traits(genotype, raw_predictions)
        
        # Check basic properties
        self.assertIsInstance(analysis, TraitAnalysis)
        self.assertEqual(analysis.genotype, genotype)
        
        # Check normalized traits
        self.assertAlmostEqual(analysis.normalized_traits["length"], 1.0, places=6)
        self.assertAlmostEqual(analysis.normalized_traits["width"], -1.0, places=6)
        
        # Check composite score and breeding potential
        self.assertIsInstance(analysis.composite_score, float)
        self.assertIsInstance(analysis.breeding_potential, float)
        self.assertGreaterEqual(analysis.breeding_potential, 0.0)
        self.assertLessEqual(analysis.breeding_potential, 1.0)
        
        # Check trait categorization
        self.assertIn("length", analysis.dominant_traits)
        self.assertIn("growth_rate", analysis.dominant_traits)
        self.assertIn("width", analysis.improvement_areas)
    
    def test_update_population_stats(self):
        """Test updating population statistics."""
        new_stats = {
            "length": {"mean": 6.0, "std": 1.5, "min": 3.0, "max": 9.0}
        }
        
        self.analyzer.update_population_stats(new_stats)
        
        # Check that stats were updated
        self.assertEqual(self.analyzer.population_stats["length"]["mean"], 6.0)
        self.assertEqual(self.analyzer.population_stats["length"]["std"], 1.5)
        
        # Check that other stats remain unchanged
        self.assertEqual(self.analyzer.population_stats["width"]["mean"], 3.0)
    
    def test_get_trait_percentile(self):
        """Test trait percentile calculation."""
        # Test mean value (should be ~50th percentile)
        percentile = self.analyzer.get_trait_percentile("length", 5.0)
        self.assertAlmostEqual(percentile, 50.0, places=1)
        
        # Test value above mean (should be > 50th percentile)
        percentile = self.analyzer.get_trait_percentile("length", 6.0)
        self.assertGreater(percentile, 50.0)
        self.assertLessEqual(percentile, 100.0)
        
        # Test value below mean (should be < 50th percentile)
        percentile = self.analyzer.get_trait_percentile("length", 4.0)
        self.assertLess(percentile, 50.0)
        self.assertGreaterEqual(percentile, 0.0)
        
        # Test unknown trait
        with self.assertRaises(ValueError):
            self.analyzer.get_trait_percentile("unknown_trait", 5.0)
    
    def test_compare_genotypes(self):
        """Test genotype comparison functionality."""
        # Create two analyses with complementary traits
        analysis1 = TraitAnalysis(
            genotype="GEN_001",
            normalized_traits={"length": 1.0, "width": -1.0, "root_fill": 0.5},
            composite_score=0.5,
            breeding_potential=0.6,
            dominant_traits=["length"],
            improvement_areas=["width"]
        )
        
        analysis2 = TraitAnalysis(
            genotype="GEN_002", 
            normalized_traits={"length": -1.0, "width": 1.0, "root_fill": 0.5},
            composite_score=0.3,
            breeding_potential=0.4,
            dominant_traits=["width"],
            improvement_areas=["length"]
        )
        
        comparison = self.analyzer.compare_genotypes(analysis1, analysis2)
        
        # Check basic structure
        self.assertEqual(comparison["genotype1"], "GEN_001")
        self.assertEqual(comparison["genotype2"], "GEN_002")
        
        # Should identify complementary traits (length and width)
        self.assertIn("length", comparison["complementary_traits"])
        self.assertIn("width", comparison["complementary_traits"])
        
        # Check combined potential calculation
        self.assertIsInstance(comparison["combined_potential"], float)
        self.assertGreaterEqual(comparison["combined_potential"], 0.0)
        self.assertLessEqual(comparison["combined_potential"], 1.0)
    
    def test_trait_weights_configuration(self):
        """Test that trait weights are properly configured."""
        # Check that all expected traits have weights
        expected_traits = ["length", "width", "root_fill", "growth_rate"]
        for trait in expected_traits:
            self.assertIn(trait, self.analyzer.trait_weights)
            self.assertIsInstance(self.analyzer.trait_weights[trait], float)
            self.assertGreater(self.analyzer.trait_weights[trait], 0.0)
        
        # Check that weights sum to 1.0 (approximately)
        total_weight = sum(self.analyzer.trait_weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=2)
    
    def test_threshold_configuration(self):
        """Test that thresholds are properly configured."""
        self.assertIsInstance(self.analyzer.strength_threshold, float)
        self.assertIsInstance(self.analyzer.weakness_threshold, float)
        self.assertGreater(self.analyzer.strength_threshold, self.analyzer.weakness_threshold)
    
    def test_detect_trait_patterns(self):
        """Test advanced trait pattern detection."""
        # Test balanced profile (low variance, all traits near average)
        balanced_traits = {
            "length": 0.1,
            "width": -0.1,
            "root_fill": 0.2,
            "growth_rate": -0.2
        }
        
        patterns = self.analyzer.detect_trait_patterns(balanced_traits)
        self.assertTrue(patterns["balanced_profile"])
        self.assertFalse(patterns["specialist_profile"])
        self.assertGreater(patterns["trait_stability"], 0.5)
        
        # Test specialist profile (high variance, some very strong traits)
        specialist_traits = {
            "length": 2.0,    # Very strong
            "width": -1.5,    # Very weak
            "root_fill": 0.0, # Average
            "growth_rate": 1.8 # Very strong
        }
        
        patterns = self.analyzer.detect_trait_patterns(specialist_traits)
        self.assertFalse(patterns["balanced_profile"])
        self.assertTrue(patterns["specialist_profile"])
        self.assertLess(patterns["trait_stability"], 0.5)
        self.assertGreater(len(patterns["high_variance_traits"]), 0)
        self.assertGreater(len(patterns["correlated_strengths"]), 0)
    
    def test_categorize_trait_importance(self):
        """Test trait importance categorization."""
        normalized_traits = {
            "length": 1.0,      # Excellent performance, critical importance (weight 0.25)
            "width": 0.5,       # Good performance, critical importance (weight 0.25)
            "root_fill": -1.0,  # Poor performance, important (weight 0.20)
            "growth_rate": 0.0  # Average performance, critical importance (weight 0.30)
        }
        
        categories = self.analyzer.categorize_trait_importance(normalized_traits)
        
        self.assertEqual(categories["length"], "excellent_critical")
        self.assertEqual(categories["width"], "good_critical")
        self.assertEqual(categories["root_fill"], "poor_important")
        self.assertEqual(categories["growth_rate"], "average_critical")
    
    def test_identify_breeding_priorities(self):
        """Test breeding priority identification."""
        normalized_traits = {
            "length": 1.0,      # Excellent -> preserve
            "width": 0.5,       # Good -> enhance
            "root_fill": -1.0,  # Poor + important -> improve
            "growth_rate": 0.0  # Average -> monitor
        }
        
        priorities = self.analyzer.identify_breeding_priorities(normalized_traits)
        
        self.assertIn("length", priorities["preserve"])
        self.assertIn("width", priorities["enhance"])
        self.assertIn("root_fill", priorities["improve"])
        self.assertIn("growth_rate", priorities["monitor"])
        
        # Check that lists are sorted by importance (weight)
        if len(priorities["preserve"]) > 1:
            weights = [self.analyzer.trait_weights.get(t, 0.1) for t in priorities["preserve"]]
            self.assertEqual(weights, sorted(weights, reverse=True))
    
    def test_calculate_trait_complementarity(self):
        """Test trait complementarity calculation."""
        # Highly complementary traits (one strong, other weak)
        traits1 = {"length": 1.5, "width": -1.0, "root_fill": 0.0}
        traits2 = {"length": -1.0, "width": 1.5, "root_fill": 0.0}
        
        complementarity = self.analyzer.calculate_trait_complementarity(traits1, traits2)
        self.assertGreater(complementarity, 0.5)  # Should be high complementarity
        
        # Low complementarity (similar traits)
        traits3 = {"length": 1.0, "width": 1.0, "root_fill": 1.0}
        traits4 = {"length": 1.1, "width": 0.9, "root_fill": 1.0}
        
        complementarity_low = self.analyzer.calculate_trait_complementarity(traits3, traits4)
        self.assertLess(complementarity_low, 0.3)  # Should be low complementarity
        
        # Empty traits
        complementarity_empty = self.analyzer.calculate_trait_complementarity({}, traits1)
        self.assertEqual(complementarity_empty, 0.0)
    
    def test_analyze_genetic_diversity_potential(self):
        """Test genetic diversity potential analysis."""
        # High diversity genotype (varied trait performance)
        diverse_traits = {
            "length": 2.5,    # Unique strength
            "width": -1.0,    # Weakness
            "root_fill": 1.0, # Strength
            "growth_rate": 0.0 # Average
        }
        
        diversity = self.analyzer.analyze_genetic_diversity_potential(diverse_traits)
        
        self.assertGreater(diversity["diversity_score"], 0.0)
        self.assertIn("length", diversity["unique_strengths"])
        self.assertGreater(diversity["breeding_versatility"], 0.0)
        self.assertGreater(diversity["outcrossing_potential"], 0.0)
        self.assertGreater(diversity["inbreeding_risk"], 0.0)
        
        # Low diversity genotype (all traits similar)
        uniform_traits = {
            "length": 0.1,
            "width": 0.0,
            "root_fill": -0.1,
            "growth_rate": 0.05
        }
        
        diversity_low = self.analyzer.analyze_genetic_diversity_potential(uniform_traits)
        self.assertLess(diversity_low["diversity_score"], 0.3)
        self.assertEqual(len(diversity_low["unique_strengths"]), 0)
    
    def test_enhanced_compare_genotypes(self):
        """Test enhanced genotype comparison with new metrics."""
        analysis1 = TraitAnalysis(
            genotype="GEN_001",
            normalized_traits={"length": 1.5, "width": -1.0, "root_fill": 0.5},
            composite_score=0.5,
            breeding_potential=0.6,
            dominant_traits=["length"],
            improvement_areas=["width"]
        )
        
        analysis2 = TraitAnalysis(
            genotype="GEN_002", 
            normalized_traits={"length": -1.0, "width": 1.5, "root_fill": 0.5},
            composite_score=0.3,
            breeding_potential=0.4,
            dominant_traits=["width"],
            improvement_areas=["length"]
        )
        
        comparison = self.analyzer.compare_genotypes(analysis1, analysis2)
        
        # Check new metrics
        self.assertIn("complementarity_score", comparison)
        self.assertIn("breeding_synergy", comparison)
        
        # Should have high complementarity due to opposite strengths/weaknesses
        self.assertGreater(comparison["complementarity_score"], 0.5)
        self.assertGreater(comparison["breeding_synergy"], 0.3)
        
        # Check that all expected fields are present
        expected_fields = [
            "genotype1", "genotype2", "complementary_traits", "shared_strengths",
            "combined_potential", "complementarity_score", "breeding_synergy"
        ]
        for field in expected_fields:
            self.assertIn(field, comparison)
    
    def test_empty_traits_handling(self):
        """Test handling of empty trait dictionaries."""
        # Test pattern detection with empty traits
        patterns = self.analyzer.detect_trait_patterns({})
        self.assertFalse(patterns["balanced_profile"])
        self.assertFalse(patterns["specialist_profile"])
        self.assertEqual(patterns["trait_stability"], 0.0)
        
        # Test diversity analysis with empty traits
        diversity = self.analyzer.analyze_genetic_diversity_potential({})
        self.assertEqual(diversity["diversity_score"], 0.0)
        self.assertEqual(len(diversity["unique_strengths"]), 0)
        
        # Test complementarity with empty traits
        complementarity = self.analyzer.calculate_trait_complementarity({}, {"length": 1.0})
        self.assertEqual(complementarity, 0.0)


if __name__ == "__main__":
    unittest.main()