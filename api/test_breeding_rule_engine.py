"""
Unit tests for the BreedingRuleEngine class.

Tests rule parsing, evaluation logic, and various trait combinations
to ensure accurate breeding technique recommendations.
"""
import unittest
from unittest.mock import Mock, patch
import tempfile
import json
import os
from typing import Dict, Any

from breeding_rule_engine import (
    BreedingRuleEngine, RuleMatch, RuleType, RuleConflict, ConflictType, 
    BreedingGoal, ConflictResolution
)
from breeding_models import (
    TraitAnalysis, BreedingRecommendation, BreedingTechnique, 
    BreedingRuleConfig
)
from breeding_config import ConfigurationError


class TestBreedingRuleEngine(unittest.TestCase):
    """Test cases for BreedingRuleEngine functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create test rule configuration
        self.test_rules = BreedingRuleConfig(
            cross_pollination_rules={
                "composite_score_threshold": 0.7,
                "genetic_diversity_min": 0.3,
                "trait_complementarity_weight": 0.4,
                "partner_count_max": 5
            },
            self_pollination_rules={
                "trait_stability_threshold": 0.8,
                "desired_trait_count_min": 3,
                "composite_score_min": 0.6
            },
            grafting_rules={
                "root_fill_threshold": -1.0,
                "structural_advantage_min": 0.6,
                "compatibility_score_min": 0.7
            },
            cloning_rules={
                "exceptional_trait_threshold": 0.9,
                "genetic_uniformity_desired": True,
                "preservation_score_min": 0.8
            }
        )
        
        # Create rule engine with test configuration
        self.rule_engine = BreedingRuleEngine(self.test_rules)
        
        # Create test trait analysis objects
        self.high_performance_traits = TraitAnalysis(
            genotype="test_high_001",
            normalized_traits={
                "length": 1.5,
                "width": 1.2,
                "root_fill": 0.8,
                "growth_rate": 1.0
            },
            composite_score=1.1,
            breeding_potential=0.85,
            dominant_traits=["length", "width", "root_fill"],
            improvement_areas=[]
        )
        
        self.mixed_performance_traits = TraitAnalysis(
            genotype="test_mixed_002",
            normalized_traits={
                "length": 1.0,
                "width": -0.5,
                "root_fill": -1.5,
                "growth_rate": 0.8
            },
            composite_score=0.2,
            breeding_potential=0.45,
            dominant_traits=["length"],
            improvement_areas=["width", "root_fill"]
        )
        
        self.poor_performance_traits = TraitAnalysis(
            genotype="test_poor_003",
            normalized_traits={
                "length": -1.0,
                "width": -0.8,
                "root_fill": -2.0,
                "growth_rate": -0.5
            },
            composite_score=-0.8,
            breeding_potential=0.25,
            dominant_traits=[],
            improvement_areas=["length", "width", "root_fill", "growth_rate"]
        )
        
        self.exceptional_traits = TraitAnalysis(
            genotype="test_exceptional_004",
            normalized_traits={
                "length": 2.5,
                "width": 2.0,
                "root_fill": 1.8,
                "growth_rate": 2.2
            },
            composite_score=2.1,
            breeding_potential=0.95,
            dominant_traits=["length", "width", "root_fill", "growth_rate"],
            improvement_areas=[]
        )
    
    def test_initialization_with_config(self):
        """Test rule engine initialization with provided configuration."""
        engine = BreedingRuleEngine(self.test_rules)
        self.assertIsNotNone(engine.rules_config)
        self.assertEqual(
            engine.rules_config.cross_pollination_rules["composite_score_threshold"], 
            0.7
        )
    
    @patch('breeding_rule_engine.get_config_loader')
    def test_initialization_without_config(self, mock_get_loader):
        """Test rule engine initialization loading configuration from files."""
        mock_loader = Mock()
        mock_loader.load_breeding_rules.return_value = self.test_rules
        mock_get_loader.return_value = mock_loader
        
        engine = BreedingRuleEngine()
        self.assertIsNotNone(engine.rules_config)
        mock_loader.load_breeding_rules.assert_called_once()
    
    def test_evaluate_rules_high_performance(self):
        """Test rule evaluation for high-performance traits."""
        recommendations = self.rule_engine.evaluate_rules(self.high_performance_traits)
        
        # Should have multiple recommendations
        self.assertGreater(len(recommendations), 0)
        
        # Should be sorted by score (highest first)
        for i in range(len(recommendations) - 1):
            self.assertGreaterEqual(recommendations[i].score, recommendations[i + 1].score)
        
        # High performance should favor self-pollination and cloning
        technique_scores = {rec.technique: rec.score for rec in recommendations}
        self.assertIn(BreedingTechnique.SELF_POLLINATION, technique_scores)
        self.assertIn(BreedingTechnique.CLONING, technique_scores)
    
    def test_evaluate_rules_mixed_performance(self):
        """Test rule evaluation for mixed-performance traits."""
        recommendations = self.rule_engine.evaluate_rules(self.mixed_performance_traits)
        
        # Should have recommendations
        self.assertGreater(len(recommendations), 0)
        
        # Mixed performance should favor cross-pollination and grafting
        technique_scores = {rec.technique: rec.score for rec in recommendations}
        self.assertIn(BreedingTechnique.CROSS_POLLINATION, technique_scores)
        
        # Should recommend grafting due to poor root_fill
        self.assertIn(BreedingTechnique.GRAFTING, technique_scores)
    
    def test_evaluate_rules_poor_performance(self):
        """Test rule evaluation for poor-performance traits."""
        recommendations = self.rule_engine.evaluate_rules(self.poor_performance_traits)
        
        # Should still have some recommendations (likely cross-pollination)
        self.assertGreater(len(recommendations), 0)
        
        # Poor performance should primarily recommend cross-pollination
        technique_scores = {rec.technique: rec.score for rec in recommendations}
        self.assertIn(BreedingTechnique.CROSS_POLLINATION, technique_scores)
    
    def test_evaluate_rules_exceptional_traits(self):
        """Test rule evaluation for exceptional traits."""
        recommendations = self.rule_engine.evaluate_rules(self.exceptional_traits)
        
        # Should have multiple high-scoring recommendations
        self.assertGreater(len(recommendations), 0)
        
        # Exceptional traits should strongly favor cloning
        technique_scores = {rec.technique: rec.score for rec in recommendations}
        self.assertIn(BreedingTechnique.CLONING, technique_scores)
        
        # Cloning should have high score for exceptional traits
        cloning_rec = next(rec for rec in recommendations if rec.technique == BreedingTechnique.CLONING)
        self.assertGreater(cloning_rec.score, 0.7)
    
    def test_cross_pollination_rules(self):
        """Test cross-pollination specific rule evaluation."""
        # Test composite score threshold rule
        matches = self.rule_engine._evaluate_cross_pollination_rules(self.high_performance_traits)
        
        # Should match composite score threshold rule
        rule_names = [match.rule_name for match in matches]
        self.assertIn("composite_score_threshold", rule_names)
        
        # Test genetic diversity rule with mixed traits
        matches = self.rule_engine._evaluate_cross_pollination_rules(self.mixed_performance_traits)
        rule_names = [match.rule_name for match in matches]
        self.assertIn("genetic_diversity_potential", rule_names)
    
    def test_self_pollination_rules(self):
        """Test self-pollination specific rule evaluation."""
        matches = self.rule_engine._evaluate_self_pollination_rules(self.high_performance_traits)
        
        # Should match multiple rules for high-performance traits
        self.assertGreater(len(matches), 0)
        
        rule_names = [match.rule_name for match in matches]
        self.assertIn("trait_stability", rule_names)
        self.assertIn("desired_trait_count", rule_names)
    
    def test_grafting_rules(self):
        """Test grafting specific rule evaluation."""
        matches = self.rule_engine._evaluate_grafting_rules(self.mixed_performance_traits)
        
        # Should match poor root performance rule
        rule_names = [match.rule_name for match in matches]
        self.assertIn("poor_root_performance", rule_names)
        
        # Verify reasoning mentions root fill
        root_match = next(match for match in matches if match.rule_name == "poor_root_performance")
        self.assertIn("root fill", root_match.reasoning.lower())
    
    def test_cloning_rules(self):
        """Test cloning specific rule evaluation."""
        matches = self.rule_engine._evaluate_cloning_rules(self.exceptional_traits)
        
        # Should match exceptional traits rule
        rule_names = [match.rule_name for match in matches]
        self.assertIn("exceptional_traits", rule_names)
        
        # Should have high confidence for exceptional traits
        exceptional_match = next(match for match in matches if match.rule_name == "exceptional_traits")
        self.assertGreater(exceptional_match.confidence, 0.8)
    
    def test_get_technique_scores(self):
        """Test technique score calculation."""
        scores = self.rule_engine.get_technique_scores(self.high_performance_traits)
        
        # Should return scores for all techniques
        expected_techniques = [t.value for t in BreedingTechnique]
        for technique in expected_techniques:
            self.assertIn(technique, scores)
            self.assertIsInstance(scores[technique], float)
            self.assertGreaterEqual(scores[technique], 0.0)
            self.assertLessEqual(scores[technique], 1.0)
    
    def test_update_rules(self):
        """Test rule configuration updates."""
        new_rules = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.8
            }
        }
        
        # Update rules
        self.rule_engine.update_rules(new_rules)
        
        # Verify update
        self.assertEqual(
            self.rule_engine.rules_config.cross_pollination_rules["composite_score_threshold"],
            0.8
        )
    
    def test_update_rules_invalid(self):
        """Test handling of invalid rule updates."""
        # This should not raise an exception but should log an error
        invalid_rules = {"invalid_section": {"invalid_rule": "invalid_value"}}
        
        # Should not raise exception
        try:
            self.rule_engine.update_rules(invalid_rules)
        except Exception as e:
            self.fail(f"update_rules raised an exception with invalid rules: {e}")
    
    def test_calculate_technique_score(self):
        """Test technique score calculation from rule matches."""
        # Create test rule matches
        matches = [
            RuleMatch(
                rule_name="test_rule_1",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.CLONING,
                score=0.8,
                confidence=0.9,
                reasoning="Test reasoning 1",
                conditions_met=["condition1"]
            ),
            RuleMatch(
                rule_name="test_rule_2",
                rule_type=RuleType.COMPOSITE,
                technique=BreedingTechnique.CLONING,
                score=0.6,
                confidence=0.7,
                reasoning="Test reasoning 2",
                conditions_met=["condition2"]
            )
        ]
        
        score, confidence = self.rule_engine._calculate_technique_score(matches)
        
        # Should return reasonable values
        self.assertGreater(score, 0.0)
        self.assertLessEqual(score, 1.0)
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_calculate_technique_score_empty(self):
        """Test technique score calculation with no matches."""
        score, confidence = self.rule_engine._calculate_technique_score([])
        
        self.assertEqual(score, 0.0)
        self.assertEqual(confidence, 0.0)
    
    def test_get_rule_explanations(self):
        """Test rule explanation generation."""
        explanations = self.rule_engine.get_rule_explanations(self.high_performance_traits)
        
        # Should have explanations for all techniques
        expected_techniques = [t.value for t in BreedingTechnique]
        for technique in expected_techniques:
            self.assertIn(technique, explanations)
            self.assertIsInstance(explanations[technique], list)
            self.assertGreater(len(explanations[technique]), 0)
    
    def test_validate_configuration(self):
        """Test configuration validation."""
        issues = self.rule_engine.validate_configuration()
        
        # Should have no issues with valid configuration
        self.assertEqual(len(issues), 0)
        
        # Test with invalid configuration
        invalid_rules = BreedingRuleConfig(
            cross_pollination_rules={"composite_score_threshold": 1.5},  # Invalid: > 1.0
            self_pollination_rules={"trait_stability_threshold": 1.2},   # Invalid: > 1.0
            grafting_rules={},  # Invalid: missing root_fill_threshold
            cloning_rules={"exceptional_trait_threshold": 1.1}  # Invalid: > 1.0
        )
        
        invalid_engine = BreedingRuleEngine(invalid_rules)
        issues = invalid_engine.validate_configuration()
        
        # Should detect multiple issues
        self.assertGreater(len(issues), 0)
    
    def test_rule_match_dataclass(self):
        """Test RuleMatch dataclass functionality."""
        match = RuleMatch(
            rule_name="test_rule",
            rule_type=RuleType.THRESHOLD,
            technique=BreedingTechnique.CROSS_POLLINATION,
            score=0.8,
            confidence=0.9,
            reasoning="Test reasoning",
            conditions_met=["condition1", "condition2"]
        )
        
        self.assertEqual(match.rule_name, "test_rule")
        self.assertEqual(match.rule_type, RuleType.THRESHOLD)
        self.assertEqual(match.technique, BreedingTechnique.CROSS_POLLINATION)
        self.assertEqual(match.score, 0.8)
        self.assertEqual(match.confidence, 0.9)
    
    def test_edge_case_empty_traits(self):
        """Test handling of empty trait analysis."""
        empty_traits = TraitAnalysis(
            genotype="empty_test",
            normalized_traits={},
            composite_score=0.0,
            breeding_potential=0.0,
            dominant_traits=[],
            improvement_areas=[]
        )
        
        recommendations = self.rule_engine.evaluate_rules(empty_traits)
        
        # Should handle gracefully (may return empty list or low-score recommendations)
        self.assertIsInstance(recommendations, list)
    
    def test_edge_case_extreme_values(self):
        """Test handling of extreme trait values."""
        extreme_traits = TraitAnalysis(
            genotype="extreme_test",
            normalized_traits={
                "length": 5.0,    # Very high
                "width": -5.0,    # Very low
                "root_fill": 0.0,
                "growth_rate": 10.0  # Extremely high
            },
            composite_score=2.5,
            breeding_potential=1.0,
            dominant_traits=["length", "growth_rate"],
            improvement_areas=["width"]
        )
        
        recommendations = self.rule_engine.evaluate_rules(extreme_traits)
        
        # Should handle extreme values without crashing
        self.assertIsInstance(recommendations, list)
        
        # Should still produce reasonable scores
        for rec in recommendations:
            self.assertGreaterEqual(rec.score, 0.0)
            self.assertLessEqual(rec.score, 1.0)
    
    def test_rule_priority_ordering(self):
        """Test that recommendations are properly ordered by priority."""
        recommendations = self.rule_engine.evaluate_rules(self.exceptional_traits)
        
        # Verify recommendations are sorted by score (descending)
        scores = [rec.score for rec in recommendations]
        self.assertEqual(scores, sorted(scores, reverse=True))
    
    def test_confidence_calculation(self):
        """Test confidence score calculation accuracy."""
        recommendations = self.rule_engine.evaluate_rules(self.high_performance_traits)
        
        # All recommendations should have valid confidence scores
        for rec in recommendations:
            self.assertGreaterEqual(rec.confidence, 0.0)
            self.assertLessEqual(rec.confidence, 1.0)
    
    def test_rule_match_conditions(self):
        """Test that rule conditions are properly tracked."""
        matches = self.rule_engine._evaluate_cross_pollination_rules(self.mixed_performance_traits)
        
        # Verify conditions are recorded
        for match in matches:
            self.assertIsInstance(match.conditions_met, list)
            self.assertGreater(len(match.conditions_met), 0)


class TestBreedingRuleEngineConflictResolution(unittest.TestCase):
    """Test cases for conflict resolution and prioritization functionality."""
    
    def setUp(self):
        """Set up test fixtures for conflict resolution tests."""
        # Create test rule configuration
        self.test_rules = BreedingRuleConfig(
            cross_pollination_rules={
                "composite_score_threshold": 0.5,
                "genetic_diversity_min": 0.3,
                "trait_complementarity_weight": 0.4
            },
            self_pollination_rules={
                "trait_stability_threshold": 0.6,
                "desired_trait_count_min": 2,
                "composite_score_min": 0.5
            },
            grafting_rules={
                "root_fill_threshold": -0.5,
                "structural_advantage_min": 0.5,
                "compatibility_score_min": 0.6
            },
            cloning_rules={
                "exceptional_trait_threshold": 0.8,
                "genetic_uniformity_desired": True,
                "preservation_score_min": 0.7
            }
        )
        
        self.rule_engine = BreedingRuleEngine(self.test_rules)
        
        # Create conflicting trait scenarios
        self.conflicting_traits = TraitAnalysis(
            genotype="conflict_test",
            normalized_traits={
                "length": 1.8,    # Exceptional (favors cloning)
                "width": 1.5,     # Strong (favors cloning)
                "root_fill": -0.8, # Weak (favors cross-pollination)
                "growth_rate": 0.3 # Average
            },
            composite_score=0.7,
            breeding_potential=0.65,
            dominant_traits=["length", "width"],
            improvement_areas=["root_fill"]
        )
    
    def test_detect_competing_techniques(self):
        """Test detection of competing techniques with similar scores."""
        # Create recommendations with similar scores
        recommendations = [
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.75,
                rule_matches=["rule1"],
                confidence=0.8
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.SELF_POLLINATION,
                score=0.73,
                rule_matches=["rule2"],
                confidence=0.7
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.GRAFTING,
                score=0.45,
                rule_matches=["rule3"],
                confidence=0.6
            )
        ]
        
        conflicts = self.rule_engine.detect_conflicts(recommendations)
        
        # Should detect competing techniques
        competing_conflicts = [c for c in conflicts if c.conflict_type == ConflictType.COMPETING_TECHNIQUES]
        self.assertGreater(len(competing_conflicts), 0)
        
        # Should identify the competing techniques
        conflict = competing_conflicts[0]
        self.assertIn(BreedingTechnique.CROSS_POLLINATION, conflict.conflicting_techniques)
        self.assertIn(BreedingTechnique.SELF_POLLINATION, conflict.conflicting_techniques)
    
    def test_detect_contradictory_conditions(self):
        """Test detection of contradictory breeding conditions."""
        # Create recommendations with contradictory techniques
        recommendations = [
            BreedingRecommendation(
                technique=BreedingTechnique.CLONING,
                score=0.8,
                rule_matches=["exceptional_traits"],
                confidence=0.9
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.7,
                rule_matches=["genetic_diversity"],
                confidence=0.8
            )
        ]
        
        conflicts = self.rule_engine.detect_conflicts(recommendations)
        
        # Should detect contradictory conditions
        contradictory_conflicts = [c for c in conflicts if c.conflict_type == ConflictType.CONTRADICTORY_CONDITIONS]
        self.assertGreater(len(contradictory_conflicts), 0)
        
        # Should identify cloning vs cross-pollination conflict
        conflict = contradictory_conflicts[0]
        self.assertIn(BreedingTechnique.CLONING, conflict.conflicting_techniques)
        self.assertIn(BreedingTechnique.CROSS_POLLINATION, conflict.conflicting_techniques)
    
    def test_detect_resource_conflicts(self):
        """Test detection of resource constraint conflicts."""
        # Create recommendations with high-resource techniques
        recommendations = [
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.8,
                rule_matches=["high_score"],
                confidence=0.8
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.GRAFTING,
                score=0.7,
                rule_matches=["high_score"],
                confidence=0.7
            )
        ]
        
        conflicts = self.rule_engine.detect_conflicts(recommendations)
        
        # Should detect resource conflicts
        resource_conflicts = [c for c in conflicts if c.conflict_type == ConflictType.RESOURCE_CONSTRAINTS]
        self.assertGreater(len(resource_conflicts), 0)
    
    def test_detect_priority_mismatches(self):
        """Test detection of priority mismatches based on breeding goals."""
        # Set breeding goals that favor preservation
        self.rule_engine.set_breeding_goals([BreedingGoal.TRAIT_PRESERVATION, BreedingGoal.YIELD_MAXIMIZATION])
        
        # Create recommendations where cross-pollination scores higher than cloning
        recommendations = [
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.9,
                rule_matches=["high_score"],
                confidence=0.8
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CLONING,
                score=0.5,
                rule_matches=["low_score"],
                confidence=0.6
            )
        ]
        
        conflicts = self.rule_engine.detect_conflicts(recommendations)
        
        # Should detect priority mismatch (cloning should be prioritized for trait preservation)
        priority_conflicts = [c for c in conflicts if c.conflict_type == ConflictType.PRIORITY_MISMATCH]
        self.assertGreater(len(priority_conflicts), 0)
    
    def test_resolve_conflicts_full_process(self):
        """Test complete conflict resolution process."""
        # Create conflicting recommendations
        recommendations = [
            BreedingRecommendation(
                technique=BreedingTechnique.CLONING,
                score=0.8,
                rule_matches=["exceptional_traits"],
                confidence=0.9
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=0.75,
                rule_matches=["improvement_needs"],
                confidence=0.7
            ),
            BreedingRecommendation(
                technique=BreedingTechnique.SELF_POLLINATION,
                score=0.73,
                rule_matches=["stability"],
                confidence=0.8
            )
        ]
        
        resolution = self.rule_engine.resolve_conflicts(recommendations, self.conflicting_traits)
        
        # Should detect conflicts
        self.assertGreater(len(resolution.conflicts_detected), 0)
        
        # Should provide resolved recommendations
        self.assertIsInstance(resolution.resolved_recommendations, list)
        self.assertGreater(len(resolution.resolved_recommendations), 0)
        
        # Should provide reasoning
        self.assertIsInstance(resolution.resolution_reasoning, list)
        self.assertGreater(len(resolution.resolution_reasoning), 0)
        
        # All conflicts should be marked as resolved
        for conflict in resolution.conflicts_detected:
            self.assertTrue(conflict.resolved)
    
    def test_set_breeding_goals(self):
        """Test setting breeding goal priorities."""
        goals = [BreedingGoal.GENETIC_DIVERSITY, BreedingGoal.YIELD_MAXIMIZATION]
        self.rule_engine.set_breeding_goals(goals)
        
        self.assertEqual(self.rule_engine.breeding_goals, goals)
    
    def test_evaluate_rules_with_conflict_resolution(self):
        """Test rule evaluation with conflict resolution enabled."""
        recommendations = self.rule_engine.evaluate_rules(self.conflicting_traits, resolve_conflicts=True)
        
        # Should return recommendations
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Should be sorted by score
        scores = [rec.score for rec in recommendations]
        self.assertEqual(scores, sorted(scores, reverse=True))
    
    def test_evaluate_rules_without_conflict_resolution(self):
        """Test rule evaluation with conflict resolution disabled."""
        recommendations = self.rule_engine.evaluate_rules(self.conflicting_traits, resolve_conflicts=False)
        
        # Should return recommendations
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Should still be sorted by score
        scores = [rec.score for rec in recommendations]
        self.assertEqual(scores, sorted(scores, reverse=True))
    
    def test_get_conflict_summary(self):
        """Test conflict summary generation."""
        # Create some conflicts
        conflicts = [
            RuleConflict(
                conflict_type=ConflictType.COMPETING_TECHNIQUES,
                conflicting_techniques=[BreedingTechnique.CLONING, BreedingTechnique.CROSS_POLLINATION],
                conflicting_rules=["rule1", "rule2"],
                severity=0.8,
                description="Test conflict 1",
                resolved=True
            ),
            RuleConflict(
                conflict_type=ConflictType.RESOURCE_CONSTRAINTS,
                conflicting_techniques=[BreedingTechnique.GRAFTING],
                conflicting_rules=["rule3"],
                severity=0.4,
                description="Test conflict 2",
                resolved=False
            )
        ]
        
        summary = self.rule_engine.get_conflict_summary(conflicts)
        
        # Should provide comprehensive summary
        self.assertEqual(summary["total_conflicts"], 2)
        self.assertIn("competing_techniques", summary["conflict_types"])
        self.assertIn("resource_constraints", summary["conflict_types"])
        self.assertEqual(summary["resolved_conflicts"], 1)
        self.assertEqual(summary["resolution_status"], "partially_resolved")
    
    def test_get_conflict_summary_no_conflicts(self):
        """Test conflict summary with no conflicts."""
        summary = self.rule_engine.get_conflict_summary([])
        
        self.assertEqual(summary["total_conflicts"], 0)
        self.assertEqual(summary["resolution_status"], "no_conflicts")
    
    def test_breeding_goal_prioritization(self):
        """Test that breeding goals properly influence recommendations."""
        # Set goals favoring genetic diversity
        self.rule_engine.set_breeding_goals([BreedingGoal.GENETIC_DIVERSITY, BreedingGoal.YIELD_MAXIMIZATION])
        
        recommendations = self.rule_engine.evaluate_rules(self.conflicting_traits)
        
        # Cross-pollination should be favored for genetic diversity
        cross_rec = next((r for r in recommendations if r.technique == BreedingTechnique.CROSS_POLLINATION), None)
        self.assertIsNotNone(cross_rec)
        
        # Should be among top recommendations
        self.assertLessEqual(recommendations.index(cross_rec), 1)  # Top 2 recommendations
    
    def test_conflict_resolution_strategies(self):
        """Test different conflict resolution strategies."""
        # Test competing techniques resolution
        recommendations = [
            BreedingRecommendation(BreedingTechnique.CROSS_POLLINATION, 0.75, ["rule1"], 0.8),
            BreedingRecommendation(BreedingTechnique.SELF_POLLINATION, 0.73, ["rule2"], 0.7)
        ]
        
        conflict = RuleConflict(
            ConflictType.COMPETING_TECHNIQUES,
            [BreedingTechnique.CROSS_POLLINATION, BreedingTechnique.SELF_POLLINATION],
            ["rule1", "rule2"],
            0.8,
            "Test conflict"
        )
        
        result = self.rule_engine._apply_resolution_strategy(conflict, recommendations, self.conflicting_traits)
        
        self.assertIn("recommendations", result)
        self.assertIn("reasoning", result)
        self.assertIn("strategy", result)
        self.assertEqual(result["strategy"], "goal_prioritization")


class TestBreedingRuleEngineIntegration(unittest.TestCase):
    """Integration tests for BreedingRuleEngine with configuration files."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        # Create temporary directory for test configuration
        self.temp_dir = tempfile.mkdtemp()
        
        # Create test configuration files
        self.breeding_rules_file = os.path.join(self.temp_dir, "breeding_rules.json")
        self.create_test_config_file()
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def create_test_config_file(self):
        """Create test configuration file."""
        config = {
            "cross_pollination_rules": {
                "composite_score_threshold": 0.6,
                "genetic_diversity_min": 0.4,
                "trait_complementarity_weight": 0.5
            },
            "self_pollination_rules": {
                "trait_stability_threshold": 0.75,
                "desired_trait_count_min": 2,
                "composite_score_min": 0.5
            },
            "grafting_rules": {
                "root_fill_threshold": -0.5,
                "structural_advantage_min": 0.5,
                "compatibility_score_min": 0.6
            },
            "cloning_rules": {
                "exceptional_trait_threshold": 0.85,
                "genetic_uniformity_desired": True,
                "preservation_score_min": 0.75
            }
        }
        
        with open(self.breeding_rules_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    @patch('breeding_rule_engine.get_config_loader')
    def test_integration_with_config_files(self, mock_get_loader):
        """Test integration with actual configuration files."""
        # Mock the config loader to use our test directory
        mock_loader = Mock()
        mock_loader.load_breeding_rules.return_value = BreedingRuleConfig.from_dict({
            "cross_pollination_rules": {"composite_score_threshold": 0.6},
            "self_pollination_rules": {"trait_stability_threshold": 0.75},
            "grafting_rules": {"root_fill_threshold": -0.5},
            "cloning_rules": {"exceptional_trait_threshold": 0.85}
        })
        mock_get_loader.return_value = mock_loader
        
        # Create rule engine
        engine = BreedingRuleEngine()
        
        # Test with sample trait analysis
        traits = TraitAnalysis(
            genotype="integration_test",
            normalized_traits={"length": 0.8, "width": 0.6, "root_fill": 0.2},
            composite_score=0.65,
            breeding_potential=0.7,
            dominant_traits=["length"],
            improvement_areas=[]
        )
        
        recommendations = engine.evaluate_rules(traits)
        
        # Should produce valid recommendations
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)


if __name__ == '__main__':
    # Set up logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)
    
    unittest.main()