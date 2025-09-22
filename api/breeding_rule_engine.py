"""
Rule-Based Decision Engine for breeding technique recommendations.

This module implements the BreedingRuleEngine class that maps trait characteristics
to breeding technique recommendations using configurable rules.
"""
from typing import Dict, List, Any, Optional, Tuple, Set
import logging
from dataclasses import dataclass, field
from enum import Enum
import statistics

from breeding_models import (
    TraitAnalysis, BreedingRecommendation, BreedingTechnique, 
    BreedingRuleConfig
)
from breeding_config import get_config_loader, ConfigurationError


class RuleType(Enum):
    """Types of breeding rules."""
    THRESHOLD = "threshold"
    RANGE = "range"
    COMPOSITE = "composite"
    CONDITIONAL = "conditional"


class ConflictType(Enum):
    """Types of rule conflicts."""
    COMPETING_TECHNIQUES = "competing_techniques"
    CONTRADICTORY_CONDITIONS = "contradictory_conditions"
    RESOURCE_CONSTRAINTS = "resource_constraints"
    PRIORITY_MISMATCH = "priority_mismatch"


class BreedingGoal(Enum):
    """Breeding goal priorities for conflict resolution."""
    YIELD_MAXIMIZATION = "yield_maximization"
    TRAIT_PRESERVATION = "trait_preservation"
    GENETIC_DIVERSITY = "genetic_diversity"
    RISK_MINIMIZATION = "risk_minimization"
    SPEED_TO_MARKET = "speed_to_market"


@dataclass
class RuleMatch:
    """Represents a matched rule and its evaluation result."""
    rule_name: str
    rule_type: RuleType
    technique: BreedingTechnique
    score: float
    confidence: float
    reasoning: str
    conditions_met: List[str]
    priority: int = 1  # Higher number = higher priority


@dataclass
class RuleConflict:
    """Represents a conflict between breeding rules."""
    conflict_type: ConflictType
    conflicting_techniques: List[BreedingTechnique]
    conflicting_rules: List[str]
    severity: float  # 0.0 to 1.0
    description: str
    resolution_strategy: str = ""
    resolved: bool = False


@dataclass
class ConflictResolution:
    """Result of conflict resolution process."""
    original_recommendations: List[BreedingRecommendation]
    conflicts_detected: List[RuleConflict]
    resolved_recommendations: List[BreedingRecommendation]
    resolution_reasoning: List[str]
    confidence_adjustment: float = 0.0


class BreedingRuleEngine:
    """
    Maps trait characteristics to breeding technique recommendations using configurable rules.
    
    The rule engine evaluates trait analysis results against predefined rules to determine
    the most suitable breeding techniques. It supports threshold-based rules, range checks,
    composite scoring, and conditional logic.
    """
    
    def __init__(self, rules_config: Optional[BreedingRuleConfig] = None):
        """
        Initialize the BreedingRuleEngine.
        
        Args:
            rules_config: Optional BreedingRuleConfig. If None, loads from configuration files.
        """
        self.logger = logging.getLogger(__name__)
        
        if rules_config is None:
            try:
                config_loader = get_config_loader()
                self.rules_config = config_loader.load_breeding_rules()
            except ConfigurationError as e:
                self.logger.error(f"Failed to load breeding rules configuration: {e}")
                raise
        else:
            self.rules_config = rules_config
        
        # Rule evaluation weights for different criteria
        self.evaluation_weights = {
            "composite_score": 0.3,
            "trait_strength": 0.25,
            "trait_weakness": 0.2,
            "breeding_potential": 0.15,
            "trait_stability": 0.1
        }
        
        # Breeding goal priorities (can be configured by user)
        self.breeding_goals = [
            BreedingGoal.YIELD_MAXIMIZATION,
            BreedingGoal.TRAIT_PRESERVATION,
            BreedingGoal.GENETIC_DIVERSITY
        ]
        
        # Technique priority matrix based on breeding goals
        self.goal_technique_priorities = {
            BreedingGoal.YIELD_MAXIMIZATION: {
                BreedingTechnique.CROSS_POLLINATION: 3,
                BreedingTechnique.GRAFTING: 2,
                BreedingTechnique.SELF_POLLINATION: 1,
                BreedingTechnique.CLONING: 1
            },
            BreedingGoal.TRAIT_PRESERVATION: {
                BreedingTechnique.CLONING: 3,
                BreedingTechnique.SELF_POLLINATION: 3,
                BreedingTechnique.GRAFTING: 1,
                BreedingTechnique.CROSS_POLLINATION: 1
            },
            BreedingGoal.GENETIC_DIVERSITY: {
                BreedingTechnique.CROSS_POLLINATION: 3,
                BreedingTechnique.GRAFTING: 2,
                BreedingTechnique.SELF_POLLINATION: 1,
                BreedingTechnique.CLONING: 0
            },
            BreedingGoal.RISK_MINIMIZATION: {
                BreedingTechnique.SELF_POLLINATION: 3,
                BreedingTechnique.CLONING: 2,
                BreedingTechnique.GRAFTING: 2,
                BreedingTechnique.CROSS_POLLINATION: 1
            },
            BreedingGoal.SPEED_TO_MARKET: {
                BreedingTechnique.CLONING: 3,
                BreedingTechnique.GRAFTING: 2,
                BreedingTechnique.SELF_POLLINATION: 2,
                BreedingTechnique.CROSS_POLLINATION: 1
            }
        }
        
        # Initialize rule processors
        self._rule_processors = {
            BreedingTechnique.CROSS_POLLINATION: self._evaluate_cross_pollination_rules,
            BreedingTechnique.SELF_POLLINATION: self._evaluate_self_pollination_rules,
            BreedingTechnique.GRAFTING: self._evaluate_grafting_rules,
            BreedingTechnique.CLONING: self._evaluate_cloning_rules
        }
    
    def evaluate_rules(self, trait_analysis: TraitAnalysis, 
                      resolve_conflicts: bool = True) -> List[BreedingRecommendation]:
        """
        Evaluate all breeding rules against trait analysis results.
        
        Args:
            trait_analysis: TraitAnalysis object containing normalized traits and scores
            resolve_conflicts: Whether to apply conflict resolution (default: True)
            
        Returns:
            List of BreedingRecommendation objects sorted by score (highest first)
        """
        recommendations = []
        
        # Evaluate rules for each breeding technique
        for technique, processor in self._rule_processors.items():
            try:
                rule_matches = processor(trait_analysis)
                
                if rule_matches:
                    # Calculate overall score and confidence for this technique
                    overall_score, confidence = self._calculate_technique_score(rule_matches)
                    
                    # Create recommendation if score meets minimum threshold
                    if overall_score > 0.1:  # Minimum threshold to include recommendation
                        recommendation = BreedingRecommendation(
                            technique=technique,
                            score=overall_score,
                            rule_matches=[match.rule_name for match in rule_matches],
                            confidence=confidence
                        )
                        recommendations.append(recommendation)
                        
            except Exception as e:
                self.logger.warning(f"Error evaluating {technique.value} rules: {e}")
                continue
        
        # Apply conflict resolution if requested
        if resolve_conflicts and len(recommendations) > 1:
            resolution = self.resolve_conflicts(recommendations, trait_analysis)
            recommendations = resolution.resolved_recommendations
            
            # Log conflict resolution if any conflicts were found
            if resolution.conflicts_detected:
                self.logger.info(f"Resolved {len(resolution.conflicts_detected)} conflicts")
        else:
            # Sort by score (highest first) if no conflict resolution
            recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return recommendations
    
    def get_technique_scores(self, trait_analysis: TraitAnalysis) -> Dict[str, float]:
        """
        Get scores for all breeding techniques without full rule evaluation.
        
        Args:
            trait_analysis: TraitAnalysis object containing normalized traits and scores
            
        Returns:
            Dictionary mapping technique names to scores
        """
        scores = {}
        
        for technique, processor in self._rule_processors.items():
            try:
                rule_matches = processor(trait_analysis)
                if rule_matches:
                    overall_score, _ = self._calculate_technique_score(rule_matches)
                    scores[technique.value] = overall_score
                else:
                    scores[technique.value] = 0.0
            except Exception as e:
                self.logger.warning(f"Error calculating score for {technique.value}: {e}")
                scores[technique.value] = 0.0
        
        return scores
    
    def update_rules(self, new_rules: Dict[str, Any]) -> None:
        """
        Update breeding rules configuration.
        
        Args:
            new_rules: Dictionary containing new rule configurations
        """
        try:
            # Update the configuration
            if "cross_pollination_rules" in new_rules:
                self.rules_config.cross_pollination_rules.update(new_rules["cross_pollination_rules"])
            
            if "self_pollination_rules" in new_rules:
                self.rules_config.self_pollination_rules.update(new_rules["self_pollination_rules"])
            
            if "grafting_rules" in new_rules:
                self.rules_config.grafting_rules.update(new_rules["grafting_rules"])
            
            if "cloning_rules" in new_rules:
                self.rules_config.cloning_rules.update(new_rules["cloning_rules"])
            
            self.logger.info("Breeding rules updated successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to update breeding rules: {e}")
            raise ConfigurationError(f"Invalid rule update: {e}")
    
    def _evaluate_cross_pollination_rules(self, trait_analysis: TraitAnalysis) -> List[RuleMatch]:
        """Evaluate cross-pollination specific rules."""
        rules = self.rules_config.cross_pollination_rules
        matches = []
        
        # Rule 1: Composite score threshold
        composite_threshold = rules.get("composite_score_threshold", 0.7)
        if trait_analysis.composite_score >= composite_threshold:
            score = min(1.0, max(0.0, trait_analysis.composite_score / max(0.1, composite_threshold)))
            matches.append(RuleMatch(
                rule_name="composite_score_threshold",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=score,
                confidence=0.8,
                reasoning=f"Composite score ({trait_analysis.composite_score:.2f}) exceeds threshold ({composite_threshold})",
                conditions_met=["high_composite_score"]
            ))
        
        # Rule 2: Genetic diversity potential
        diversity_min = rules.get("genetic_diversity_min", 0.3)
        if trait_analysis.breeding_potential >= diversity_min:
            # Check for trait complementarity potential (mixed strengths/weaknesses)
            has_strengths = len(trait_analysis.dominant_traits) > 0
            has_weaknesses = len(trait_analysis.improvement_areas) > 0
            
            if has_strengths and has_weaknesses:
                complementarity_weight = rules.get("trait_complementarity_weight", 0.4)
                score = trait_analysis.breeding_potential * complementarity_weight
                matches.append(RuleMatch(
                    rule_name="genetic_diversity_potential",
                    rule_type=RuleType.COMPOSITE,
                    technique=BreedingTechnique.CROSS_POLLINATION,
                    score=score,
                    confidence=0.7,
                    reasoning=f"Good breeding potential ({trait_analysis.breeding_potential:.2f}) with complementary traits",
                    conditions_met=["breeding_potential", "trait_complementarity"]
                ))
        
        # Rule 3: Improvement opportunity
        if len(trait_analysis.improvement_areas) >= 2:
            # Multiple weak traits suggest benefit from crossing
            improvement_score = min(1.0, len(trait_analysis.improvement_areas) / 4.0)
            matches.append(RuleMatch(
                rule_name="improvement_opportunity",
                rule_type=RuleType.CONDITIONAL,
                technique=BreedingTechnique.CROSS_POLLINATION,
                score=improvement_score * 0.6,
                confidence=0.6,
                reasoning=f"Multiple traits need improvement: {', '.join(trait_analysis.improvement_areas)}",
                conditions_met=["multiple_weak_traits"]
            ))
        
        return matches
    
    def _evaluate_self_pollination_rules(self, trait_analysis: TraitAnalysis) -> List[RuleMatch]:
        """Evaluate self-pollination specific rules."""
        rules = self.rules_config.self_pollination_rules
        matches = []
        
        # Rule 1: Trait stability (few weaknesses, good overall performance)
        stability_threshold = rules.get("trait_stability_threshold", 0.8)
        trait_stability = 1.0 - (len(trait_analysis.improvement_areas) / max(1, len(trait_analysis.normalized_traits)))
        
        if trait_stability >= stability_threshold:
            score = trait_stability
            matches.append(RuleMatch(
                rule_name="trait_stability",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.SELF_POLLINATION,
                score=score,
                confidence=0.8,
                reasoning=f"High trait stability ({trait_stability:.2f}) suggests good preservation candidate",
                conditions_met=["high_stability"]
            ))
        
        # Rule 2: Desired trait count
        desired_trait_min = rules.get("desired_trait_count_min", 3)
        if len(trait_analysis.dominant_traits) >= desired_trait_min:
            score = min(1.0, len(trait_analysis.dominant_traits) / (desired_trait_min * 1.5))
            matches.append(RuleMatch(
                rule_name="desired_trait_count",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.SELF_POLLINATION,
                score=score,
                confidence=0.7,
                reasoning=f"Multiple strong traits ({len(trait_analysis.dominant_traits)}) worth preserving",
                conditions_met=["multiple_strong_traits"]
            ))
        
        # Rule 3: Composite score minimum
        composite_min = rules.get("composite_score_min", 0.6)
        if trait_analysis.composite_score >= composite_min:
            score = trait_analysis.composite_score
            matches.append(RuleMatch(
                rule_name="composite_score_minimum",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.SELF_POLLINATION,
                score=score,
                confidence=0.6,
                reasoning=f"Good overall performance ({trait_analysis.composite_score:.2f}) suitable for preservation",
                conditions_met=["good_overall_performance"]
            ))
        
        return matches
    
    def _evaluate_grafting_rules(self, trait_analysis: TraitAnalysis) -> List[RuleMatch]:
        """Evaluate grafting specific rules."""
        rules = self.rules_config.grafting_rules
        matches = []
        
        # Rule 1: Root fill threshold (poor root performance)
        root_fill_threshold = rules.get("root_fill_threshold", -1.0)
        root_fill_score = trait_analysis.normalized_traits.get("root_fill", 0.0)
        
        if root_fill_score <= root_fill_threshold:
            # Poor root performance suggests grafting benefit
            score = abs(root_fill_score - root_fill_threshold) / 2.0  # Convert negative to positive score
            matches.append(RuleMatch(
                rule_name="poor_root_performance",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.GRAFTING,
                score=min(1.0, score),
                confidence=0.8,
                reasoning=f"Poor root fill ({root_fill_score:.2f}) would benefit from superior rootstock",
                conditions_met=["poor_root_fill"]
            ))
        
        # Rule 2: Structural advantage potential
        structural_min = rules.get("structural_advantage_min", 0.6)
        
        # Calculate structural advantage from length and width traits
        length_score = trait_analysis.normalized_traits.get("length", 0.0)
        width_score = trait_analysis.normalized_traits.get("width", 0.0)
        structural_score = (length_score + width_score) / 2.0
        
        if structural_score >= structural_min and "root_fill" in trait_analysis.improvement_areas:
            score = structural_score * 0.8  # Good structure but poor roots = grafting candidate
            matches.append(RuleMatch(
                rule_name="structural_advantage",
                rule_type=RuleType.COMPOSITE,
                technique=BreedingTechnique.GRAFTING,
                score=score,
                confidence=0.7,
                reasoning=f"Good structural traits ({structural_score:.2f}) with poor root system",
                conditions_met=["good_structure", "poor_roots"]
            ))
        
        # Rule 3: Compatibility potential (moderate overall performance)
        compatibility_min = rules.get("compatibility_score_min", 0.7)
        if (0.4 <= trait_analysis.breeding_potential <= 0.8 and 
            trait_analysis.composite_score >= compatibility_min):
            score = trait_analysis.breeding_potential * 0.7
            matches.append(RuleMatch(
                rule_name="compatibility_potential",
                rule_type=RuleType.RANGE,
                technique=BreedingTechnique.GRAFTING,
                score=score,
                confidence=0.6,
                reasoning=f"Moderate breeding potential suitable for grafting compatibility",
                conditions_met=["moderate_potential", "good_compatibility"]
            ))
        
        return matches
    
    def _evaluate_cloning_rules(self, trait_analysis: TraitAnalysis) -> List[RuleMatch]:
        """Evaluate cloning specific rules."""
        rules = self.rules_config.cloning_rules
        matches = []
        
        # Rule 1: Exceptional trait threshold
        exceptional_threshold = rules.get("exceptional_trait_threshold", 0.9)
        
        # Check for any exceptional traits (very high z-scores)
        exceptional_traits = []
        for trait, z_score in trait_analysis.normalized_traits.items():
            if z_score >= exceptional_threshold:
                exceptional_traits.append(trait)
        
        if exceptional_traits:
            score = min(1.0, len(exceptional_traits) * 0.3)  # More exceptional traits = higher score
            matches.append(RuleMatch(
                rule_name="exceptional_traits",
                rule_type=RuleType.THRESHOLD,
                technique=BreedingTechnique.CLONING,
                score=score,
                confidence=0.9,
                reasoning=f"Exceptional traits detected: {', '.join(exceptional_traits)}",
                conditions_met=["exceptional_traits"]
            ))
        
        # Rule 2: Genetic uniformity desired (high stability, few weaknesses)
        uniformity_desired = rules.get("genetic_uniformity_desired", True)
        if uniformity_desired:
            # Calculate uniformity score based on trait consistency
            trait_values = list(trait_analysis.normalized_traits.values())
            if trait_values:
                trait_variance = sum((x - trait_analysis.composite_score) ** 2 for x in trait_values) / len(trait_values)
                uniformity_score = 1.0 / (1.0 + trait_variance)  # Lower variance = higher uniformity
                
                if uniformity_score >= 0.7:
                    matches.append(RuleMatch(
                        rule_name="genetic_uniformity",
                        rule_type=RuleType.COMPOSITE,
                        technique=BreedingTechnique.CLONING,
                        score=uniformity_score * 0.8,
                        confidence=0.7,
                        reasoning=f"High trait uniformity ({uniformity_score:.2f}) suitable for cloning",
                        conditions_met=["high_uniformity"]
                    ))
        
        # Rule 3: Preservation score minimum
        preservation_min = rules.get("preservation_score_min", 0.8)
        
        # Calculate preservation score (high breeding potential + strong traits)
        preservation_score = (trait_analysis.breeding_potential + 
                            len(trait_analysis.dominant_traits) * 0.1)
        
        if preservation_score >= preservation_min:
            score = min(1.0, preservation_score)
            matches.append(RuleMatch(
                rule_name="preservation_worthiness",
                rule_type=RuleType.COMPOSITE,
                technique=BreedingTechnique.CLONING,
                score=score * 0.7,
                confidence=0.6,
                reasoning=f"High preservation value ({preservation_score:.2f}) justifies cloning",
                conditions_met=["high_preservation_value"]
            ))
        
        return matches
    
    def _calculate_technique_score(self, rule_matches: List[RuleMatch]) -> Tuple[float, float]:
        """
        Calculate overall score and confidence for a breeding technique.
        
        Args:
            rule_matches: List of RuleMatch objects for the technique
            
        Returns:
            Tuple of (overall_score, confidence)
        """
        if not rule_matches:
            return 0.0, 0.0
        
        # Calculate weighted average score
        total_score = 0.0
        total_weight = 0.0
        confidence_sum = 0.0
        
        for match in rule_matches:
            # Weight rules by their confidence and type
            weight = match.confidence
            if match.rule_type == RuleType.THRESHOLD:
                weight *= 1.0  # Standard weight
            elif match.rule_type == RuleType.COMPOSITE:
                weight *= 1.2  # Slightly higher weight for composite rules
            elif match.rule_type == RuleType.CONDITIONAL:
                weight *= 0.8  # Lower weight for conditional rules
            
            total_score += match.score * weight
            total_weight += weight
            confidence_sum += match.confidence
        
        # Calculate overall score and confidence
        overall_score = total_score / total_weight if total_weight > 0 else 0.0
        overall_confidence = confidence_sum / len(rule_matches)
        
        # Apply diminishing returns for multiple weak matches
        if len(rule_matches) > 3:
            overall_score *= 0.9  # Slight penalty for too many weak matches
        
        # Ensure scores are properly bounded
        return max(0.0, min(1.0, overall_score)), max(0.0, min(1.0, overall_confidence))
    
    def get_rule_explanations(self, trait_analysis: TraitAnalysis) -> Dict[str, List[str]]:
        """
        Get detailed explanations for why each technique was or wasn't recommended.
        
        Args:
            trait_analysis: TraitAnalysis object containing normalized traits and scores
            
        Returns:
            Dictionary mapping technique names to lists of explanation strings
        """
        explanations = {}
        
        for technique, processor in self._rule_processors.items():
            technique_explanations = []
            
            try:
                rule_matches = processor(trait_analysis)
                
                if rule_matches:
                    for match in rule_matches:
                        technique_explanations.append(match.reasoning)
                else:
                    # Explain why technique wasn't recommended
                    technique_explanations.append(
                        f"No rules matched for {technique.value} - trait characteristics don't meet thresholds"
                    )
                    
            except Exception as e:
                technique_explanations.append(f"Error evaluating {technique.value}: {e}")
            
            explanations[technique.value] = technique_explanations
        
        return explanations
    
    def validate_configuration(self) -> List[str]:
        """
        Validate the current rule configuration for completeness and consistency.
        
        Returns:
            List of validation warnings/errors (empty if configuration is valid)
        """
        issues = []
        
        # Check cross-pollination rules
        cp_rules = self.rules_config.cross_pollination_rules
        if cp_rules.get("composite_score_threshold", 0) > 1.0:
            issues.append("Cross-pollination composite_score_threshold should be <= 1.0")
        
        # Check self-pollination rules
        sp_rules = self.rules_config.self_pollination_rules
        if sp_rules.get("trait_stability_threshold", 0) > 1.0:
            issues.append("Self-pollination trait_stability_threshold should be <= 1.0")
        
        # Check grafting rules
        g_rules = self.rules_config.grafting_rules
        if "root_fill_threshold" not in g_rules:
            issues.append("Grafting rules missing required root_fill_threshold")
        
        # Check cloning rules
        c_rules = self.rules_config.cloning_rules
        if c_rules.get("exceptional_trait_threshold", 0) > 1.0:
            issues.append("Cloning exceptional_trait_threshold should be <= 1.0")
        
        return issues
    
    def set_breeding_goals(self, goals: List[BreedingGoal]) -> None:
        """
        Set breeding goal priorities for conflict resolution.
        
        Args:
            goals: List of BreedingGoal enums in priority order (first = highest priority)
        """
        self.breeding_goals = goals
        self.logger.info(f"Updated breeding goals: {[goal.value for goal in goals]}")
    
    def detect_conflicts(self, recommendations: List[BreedingRecommendation]) -> List[RuleConflict]:
        """
        Detect conflicts between breeding recommendations.
        
        Args:
            recommendations: List of BreedingRecommendation objects
            
        Returns:
            List of detected RuleConflict objects
        """
        conflicts = []
        
        if len(recommendations) < 2:
            return conflicts
        
        # Sort recommendations by score for analysis
        sorted_recs = sorted(recommendations, key=lambda r: r.score, reverse=True)
        
        # Detect competing techniques with similar scores
        conflicts.extend(self._detect_competing_techniques(sorted_recs))
        
        # Detect contradictory conditions
        conflicts.extend(self._detect_contradictory_conditions(sorted_recs))
        
        # Detect resource constraint conflicts
        conflicts.extend(self._detect_resource_conflicts(sorted_recs))
        
        # Detect priority mismatches based on breeding goals
        conflicts.extend(self._detect_priority_mismatches(sorted_recs))
        
        return conflicts
    
    def resolve_conflicts(self, recommendations: List[BreedingRecommendation], 
                         trait_analysis: TraitAnalysis) -> ConflictResolution:
        """
        Resolve conflicts between breeding recommendations using prioritization.
        
        Args:
            recommendations: List of BreedingRecommendation objects
            trait_analysis: TraitAnalysis used to generate recommendations
            
        Returns:
            ConflictResolution object with resolved recommendations
        """
        # Detect conflicts
        conflicts = self.detect_conflicts(recommendations)
        
        if not conflicts:
            # No conflicts detected
            return ConflictResolution(
                original_recommendations=recommendations,
                conflicts_detected=[],
                resolved_recommendations=recommendations,
                resolution_reasoning=["No conflicts detected"]
            )
        
        # Apply conflict resolution strategies
        resolved_recommendations = recommendations.copy()
        resolution_reasoning = []
        confidence_adjustment = 0.0
        
        for conflict in conflicts:
            resolution_result = self._apply_resolution_strategy(
                conflict, resolved_recommendations, trait_analysis
            )
            
            resolved_recommendations = resolution_result["recommendations"]
            resolution_reasoning.extend(resolution_result["reasoning"])
            confidence_adjustment += resolution_result["confidence_adjustment"]
            conflict.resolved = True
            conflict.resolution_strategy = resolution_result["strategy"]
        
        # Apply final prioritization based on breeding goals
        final_recommendations = self._apply_goal_prioritization(
            resolved_recommendations, trait_analysis
        )
        
        return ConflictResolution(
            original_recommendations=recommendations,
            conflicts_detected=conflicts,
            resolved_recommendations=final_recommendations,
            resolution_reasoning=resolution_reasoning,
            confidence_adjustment=confidence_adjustment
        )
    
    def _detect_competing_techniques(self, recommendations: List[BreedingRecommendation]) -> List[RuleConflict]:
        """Detect techniques with similar scores that compete for resources."""
        conflicts = []
        
        # Group recommendations by score similarity (within 0.1)
        score_groups = []
        for rec in recommendations:
            placed = False
            for group in score_groups:
                if abs(group[0].score - rec.score) <= 0.1:
                    group.append(rec)
                    placed = True
                    break
            if not placed:
                score_groups.append([rec])
        
        # Check for groups with multiple techniques
        for group in score_groups:
            if len(group) > 1:
                techniques = [rec.technique for rec in group]
                scores = [rec.score for rec in group]
                
                # Calculate conflict severity based on score similarity
                score_variance = statistics.variance(scores) if len(scores) > 1 else 0
                severity = 1.0 - min(1.0, score_variance * 10)  # Higher variance = lower severity
                
                conflicts.append(RuleConflict(
                    conflict_type=ConflictType.COMPETING_TECHNIQUES,
                    conflicting_techniques=techniques,
                    conflicting_rules=[f"score_similarity_{i}" for i in range(len(group))],
                    severity=severity,
                    description=f"Multiple techniques have similar scores: {[t.value for t in techniques]}"
                ))
        
        return conflicts
    
    def _detect_contradictory_conditions(self, recommendations: List[BreedingRecommendation]) -> List[RuleConflict]:
        """Detect contradictory breeding conditions."""
        conflicts = []
        
        # Check for mutually exclusive technique combinations
        techniques = [rec.technique for rec in recommendations]
        
        # Cloning vs Cross-pollination conflict (genetic uniformity vs diversity)
        if (BreedingTechnique.CLONING in techniques and 
            BreedingTechnique.CROSS_POLLINATION in techniques):
            
            cloning_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CLONING)
            cross_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CROSS_POLLINATION)
            
            # High severity if both have high scores
            severity = min(cloning_rec.score, cross_rec.score)
            
            conflicts.append(RuleConflict(
                conflict_type=ConflictType.CONTRADICTORY_CONDITIONS,
                conflicting_techniques=[BreedingTechnique.CLONING, BreedingTechnique.CROSS_POLLINATION],
                conflicting_rules=["genetic_uniformity", "genetic_diversity"],
                severity=severity,
                description="Cloning (uniformity) conflicts with cross-pollination (diversity) goals"
            ))
        
        # Self-pollination vs Cross-pollination conflict (similar but different approaches)
        if (BreedingTechnique.SELF_POLLINATION in techniques and 
            BreedingTechnique.CROSS_POLLINATION in techniques):
            
            self_rec = next(r for r in recommendations if r.technique == BreedingTechnique.SELF_POLLINATION)
            cross_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CROSS_POLLINATION)
            
            # Moderate severity - these can coexist but represent different strategies
            severity = abs(self_rec.score - cross_rec.score) * 0.5
            
            conflicts.append(RuleConflict(
                conflict_type=ConflictType.CONTRADICTORY_CONDITIONS,
                conflicting_techniques=[BreedingTechnique.SELF_POLLINATION, BreedingTechnique.CROSS_POLLINATION],
                conflicting_rules=["trait_preservation", "trait_improvement"],
                severity=severity,
                description="Self-pollination (preservation) vs cross-pollination (improvement) strategies"
            ))
        
        return conflicts
    
    def _detect_resource_conflicts(self, recommendations: List[BreedingRecommendation]) -> List[RuleConflict]:
        """Detect resource constraint conflicts."""
        conflicts = []
        
        # Define resource requirements for each technique
        resource_requirements = {
            BreedingTechnique.CROSS_POLLINATION: {"time": 3, "space": 2, "expertise": 2},
            BreedingTechnique.SELF_POLLINATION: {"time": 2, "space": 1, "expertise": 1},
            BreedingTechnique.GRAFTING: {"time": 2, "space": 1, "expertise": 3},
            BreedingTechnique.CLONING: {"time": 1, "space": 2, "expertise": 2}
        }
        
        # Check if multiple high-resource techniques are recommended
        high_resource_techniques = []
        for rec in recommendations:
            if rec.score > 0.6:  # Only consider high-scoring recommendations
                requirements = resource_requirements.get(rec.technique, {})
                total_resources = sum(requirements.values())
                if total_resources >= 6:  # Threshold for high resource usage
                    high_resource_techniques.append(rec.technique)
        
        if len(high_resource_techniques) > 1:
            # Calculate severity based on total resource demand
            total_demand = sum(
                sum(resource_requirements.get(tech, {}).values()) 
                for tech in high_resource_techniques
            )
            severity = min(1.0, total_demand / 20.0)  # Normalize to 0-1 scale
            
            conflicts.append(RuleConflict(
                conflict_type=ConflictType.RESOURCE_CONSTRAINTS,
                conflicting_techniques=high_resource_techniques,
                conflicting_rules=["resource_availability"],
                severity=severity,
                description=f"Multiple resource-intensive techniques recommended: {[t.value for t in high_resource_techniques]}"
            ))
        
        return conflicts
    
    def _detect_priority_mismatches(self, recommendations: List[BreedingRecommendation]) -> List[RuleConflict]:
        """Detect mismatches between recommendation scores and breeding goal priorities."""
        conflicts = []
        
        if not self.breeding_goals:
            return conflicts
        
        # Calculate expected priority scores based on breeding goals
        expected_priorities = {}
        for rec in recommendations:
            priority_score = 0
            for i, goal in enumerate(self.breeding_goals):
                goal_weight = 1.0 / (i + 1)  # Higher priority goals get higher weight
                technique_priority = self.goal_technique_priorities.get(goal, {}).get(rec.technique, 0)
                priority_score += technique_priority * goal_weight
            expected_priorities[rec.technique] = priority_score
        
        # Compare actual scores with expected priorities
        for rec in recommendations:
            expected = expected_priorities.get(rec.technique, 0)
            actual_rank = len([r for r in recommendations if r.score > rec.score]) + 1
            
            # Calculate expected rank based on priority scores
            techniques_with_higher_priority = [
                t for t, p in expected_priorities.items() 
                if p > expected and any(r.technique == t for r in recommendations)
            ]
            expected_rank = len(techniques_with_higher_priority) + 1
            
            rank_difference = abs(actual_rank - expected_rank)
            
            if rank_difference >= 1 and expected > 0:  # Any mismatch for techniques with expected priority
                severity = min(1.0, rank_difference / len(recommendations))
                
                conflicts.append(RuleConflict(
                    conflict_type=ConflictType.PRIORITY_MISMATCH,
                    conflicting_techniques=[rec.technique],
                    conflicting_rules=["breeding_goal_alignment"],
                    severity=severity,
                    description=f"{rec.technique.value} ranking ({actual_rank}) doesn't match breeding goal priorities (expected {expected_rank})"
                ))
        
        return conflicts
    
    def _apply_resolution_strategy(self, conflict: RuleConflict, 
                                 recommendations: List[BreedingRecommendation],
                                 trait_analysis: TraitAnalysis) -> Dict[str, Any]:
        """Apply appropriate resolution strategy for a specific conflict."""
        
        if conflict.conflict_type == ConflictType.COMPETING_TECHNIQUES:
            return self._resolve_competing_techniques(conflict, recommendations, trait_analysis)
        
        elif conflict.conflict_type == ConflictType.CONTRADICTORY_CONDITIONS:
            return self._resolve_contradictory_conditions(conflict, recommendations, trait_analysis)
        
        elif conflict.conflict_type == ConflictType.RESOURCE_CONSTRAINTS:
            return self._resolve_resource_constraints(conflict, recommendations, trait_analysis)
        
        elif conflict.conflict_type == ConflictType.PRIORITY_MISMATCH:
            return self._resolve_priority_mismatch(conflict, recommendations, trait_analysis)
        
        else:
            return {
                "recommendations": recommendations,
                "reasoning": [f"Unknown conflict type: {conflict.conflict_type}"],
                "confidence_adjustment": 0.0,
                "strategy": "no_action"
            }
    
    def _resolve_competing_techniques(self, conflict: RuleConflict, 
                                    recommendations: List[BreedingRecommendation],
                                    trait_analysis: TraitAnalysis) -> Dict[str, Any]:
        """Resolve competing techniques by applying breeding goal priorities."""
        
        # Find conflicting recommendations
        conflicting_recs = [r for r in recommendations if r.technique in conflict.conflicting_techniques]
        
        # Apply breeding goal priorities to break ties
        for rec in conflicting_recs:
            goal_bonus = 0.0
            for i, goal in enumerate(self.breeding_goals):
                goal_weight = 0.1 / (i + 1)  # Small bonus based on goal priority
                technique_priority = self.goal_technique_priorities.get(goal, {}).get(rec.technique, 0)
                goal_bonus += technique_priority * goal_weight
            
            rec.score = min(1.0, rec.score + goal_bonus)
        
        # Re-sort recommendations
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return {
            "recommendations": recommendations,
            "reasoning": [f"Applied breeding goal priorities to resolve competing techniques: {[t.value for t in conflict.conflicting_techniques]}"],
            "confidence_adjustment": -0.05,  # Slight confidence reduction due to conflict
            "strategy": "goal_prioritization"
        }
    
    def _resolve_contradictory_conditions(self, conflict: RuleConflict, 
                                        recommendations: List[BreedingRecommendation],
                                        trait_analysis: TraitAnalysis) -> Dict[str, Any]:
        """Resolve contradictory conditions by choosing based on trait characteristics."""
        
        reasoning = []
        
        # Handle cloning vs cross-pollination conflict
        if (BreedingTechnique.CLONING in conflict.conflicting_techniques and 
            BreedingTechnique.CROSS_POLLINATION in conflict.conflicting_techniques):
            
            # Favor cloning for exceptional traits, cross-pollination for improvement needs
            exceptional_traits = len([z for z in trait_analysis.normalized_traits.values() if z > 1.5])
            improvement_needs = len(trait_analysis.improvement_areas)
            
            if exceptional_traits >= 2:
                # Boost cloning score
                cloning_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CLONING)
                cloning_rec.score = min(1.0, cloning_rec.score + 0.1)
                reasoning.append("Favored cloning due to exceptional traits")
            elif improvement_needs >= 2:
                # Boost cross-pollination score
                cross_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CROSS_POLLINATION)
                cross_rec.score = min(1.0, cross_rec.score + 0.1)
                reasoning.append("Favored cross-pollination due to improvement needs")
        
        # Handle self-pollination vs cross-pollination conflict
        if (BreedingTechnique.SELF_POLLINATION in conflict.conflicting_techniques and 
            BreedingTechnique.CROSS_POLLINATION in conflict.conflicting_techniques):
            
            # Favor self-pollination for stable, high-performing traits
            # Favor cross-pollination for mixed or poor performance
            if trait_analysis.breeding_potential > 0.7 and len(trait_analysis.improvement_areas) <= 1:
                self_rec = next(r for r in recommendations if r.technique == BreedingTechnique.SELF_POLLINATION)
                self_rec.score = min(1.0, self_rec.score + 0.05)
                reasoning.append("Favored self-pollination for stable, high-performing traits")
            else:
                cross_rec = next(r for r in recommendations if r.technique == BreedingTechnique.CROSS_POLLINATION)
                cross_rec.score = min(1.0, cross_rec.score + 0.05)
                reasoning.append("Favored cross-pollination for trait improvement")
        
        # Re-sort recommendations
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return {
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_adjustment": -0.1,  # Moderate confidence reduction
            "strategy": "trait_based_resolution"
        }
    
    def _resolve_resource_constraints(self, conflict: RuleConflict, 
                                    recommendations: List[BreedingRecommendation],
                                    trait_analysis: TraitAnalysis) -> Dict[str, Any]:
        """Resolve resource constraints by prioritizing efficient techniques."""
        
        # Define efficiency scores (benefit/resource ratio)
        efficiency_scores = {
            BreedingTechnique.CROSS_POLLINATION: 0.7,  # High benefit, high resources
            BreedingTechnique.SELF_POLLINATION: 1.0,   # Good benefit, low resources
            BreedingTechnique.GRAFTING: 0.6,           # Moderate benefit, high expertise
            BreedingTechnique.CLONING: 0.9             # Good benefit, moderate resources
        }
        
        # Apply efficiency bonus to conflicting techniques
        for rec in recommendations:
            if rec.technique in conflict.conflicting_techniques:
                efficiency = efficiency_scores.get(rec.technique, 0.5)
                rec.score *= efficiency
        
        # Re-sort recommendations
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return {
            "recommendations": recommendations,
            "reasoning": [f"Applied resource efficiency prioritization for techniques: {[t.value for t in conflict.conflicting_techniques]}"],
            "confidence_adjustment": -0.05,
            "strategy": "resource_efficiency"
        }
    
    def _resolve_priority_mismatch(self, conflict: RuleConflict, 
                                 recommendations: List[BreedingRecommendation],
                                 trait_analysis: TraitAnalysis) -> Dict[str, Any]:
        """Resolve priority mismatches by adjusting scores based on breeding goals."""
        
        # Apply stronger breeding goal adjustments
        for rec in recommendations:
            if rec.technique in conflict.conflicting_techniques:
                goal_adjustment = 0.0
                for i, goal in enumerate(self.breeding_goals):
                    goal_weight = 0.2 / (i + 1)  # Stronger adjustment than in competing techniques
                    technique_priority = self.goal_technique_priorities.get(goal, {}).get(rec.technique, 0)
                    goal_adjustment += technique_priority * goal_weight
                
                rec.score = min(1.0, rec.score + goal_adjustment)
        
        # Re-sort recommendations
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return {
            "recommendations": recommendations,
            "reasoning": [f"Adjusted scores to align with breeding goal priorities for: {[t.value for t in conflict.conflicting_techniques]}"],
            "confidence_adjustment": 0.0,  # No confidence penalty for goal alignment
            "strategy": "goal_alignment"
        }
    
    def _apply_goal_prioritization(self, recommendations: List[BreedingRecommendation],
                                 trait_analysis: TraitAnalysis) -> List[BreedingRecommendation]:
        """Apply final prioritization based on breeding goals."""
        
        # Calculate final priority scores
        for rec in recommendations:
            priority_bonus = 0.0
            for i, goal in enumerate(self.breeding_goals):
                goal_weight = 0.05 / (i + 1)  # Small final adjustment
                technique_priority = self.goal_technique_priorities.get(goal, {}).get(rec.technique, 0)
                priority_bonus += technique_priority * goal_weight
            
            rec.score = min(1.0, rec.score + priority_bonus)
        
        # Final sort
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return recommendations
    
    def get_conflict_summary(self, conflicts: List[RuleConflict]) -> Dict[str, Any]:
        """Generate a summary of detected conflicts."""
        
        if not conflicts:
            return {
                "total_conflicts": 0,
                "conflict_types": {},
                "severity_distribution": {},
                "resolution_status": "no_conflicts"
            }
        
        # Count conflicts by type
        conflict_types = {}
        for conflict in conflicts:
            conflict_type = conflict.conflict_type.value
            conflict_types[conflict_type] = conflict_types.get(conflict_type, 0) + 1
        
        # Analyze severity distribution
        severities = [c.severity for c in conflicts]
        severity_distribution = {
            "low": len([s for s in severities if s < 0.3]),
            "medium": len([s for s in severities if 0.3 <= s < 0.7]),
            "high": len([s for s in severities if s >= 0.7])
        }
        
        # Check resolution status
        resolved_count = len([c for c in conflicts if c.resolved])
        resolution_status = "fully_resolved" if resolved_count == len(conflicts) else "partially_resolved"
        
        return {
            "total_conflicts": len(conflicts),
            "conflict_types": conflict_types,
            "severity_distribution": severity_distribution,
            "resolution_status": resolution_status,
            "average_severity": statistics.mean(severities) if severities else 0.0,
            "resolved_conflicts": resolved_count
        }