"""
Breeding Technique Recommender for generating specific breeding method recommendations.

This module implements the BreedingRecommender class that generates detailed breeding
technique recommendations with confidence scoring and specific guidance for each method.
"""
from typing import Dict, List, Optional, Tuple, Any
import logging
from dataclasses import dataclass
from enum import Enum
import statistics
import math

from breeding_models import (
    TraitAnalysis, BreedingRecommendation, TechniqueRecommendation, 
    BreedingTechnique, CrossPollinationAdvice, GraftingAdvice, CloningAdvice,
    GrowingConditions, BreedingAdvice, Environment, ExperienceLevel
)
from breeding_rule_engine import BreedingRuleEngine
from breeding_config import get_config_loader, ConfigurationError


class RecommendationConfidence(Enum):
    """Confidence levels for breeding recommendations."""
    VERY_LOW = "very_low"      # 0.0 - 0.2
    LOW = "low"                # 0.2 - 0.4
    MODERATE = "moderate"      # 0.4 - 0.6
    HIGH = "high"              # 0.6 - 0.8
    VERY_HIGH = "very_high"    # 0.8 - 1.0


class SuccessRate(Enum):
    """Expected success rates for breeding techniques."""
    VERY_LOW = "very_low"      # < 30%
    LOW = "low"                # 30% - 50%
    MODERATE = "moderate"      # 50% - 70%
    HIGH = "high"              # 70% - 85%
    VERY_HIGH = "very_high"    # > 85%


@dataclass
class RecommendationContext:
    """Context information for generating recommendations."""
    trait_analysis: TraitAnalysis
    rule_results: List[BreedingRecommendation]
    growing_conditions: Optional[GrowingConditions] = None
    user_experience: str = "intermediate"
    available_resources: List[str] = None
    time_constraints: str = "medium"


class BreedingRecommender:
    """
    Generates specific breeding method recommendations with detailed guidance.
    
    This class takes trait analysis and rule engine results to produce actionable
    breeding recommendations with confidence scores, step-by-step guidance, and
    resource requirements for each technique.
    """
    
    def __init__(self, rule_engine: Optional[BreedingRuleEngine] = None):
        """
        Initialize the BreedingRecommender.
        
        Args:
            rule_engine: Optional BreedingRuleEngine instance. If None, creates a new one.
        """
        self.logger = logging.getLogger(__name__)
        
        if rule_engine is None:
            self.rule_engine = BreedingRuleEngine()
        else:
            self.rule_engine = rule_engine
        
        # Load configuration for recommendation parameters
        try:
            config_loader = get_config_loader()
            # Use default breeding knowledge for now since load_breeding_knowledge doesn't exist yet
            self.breeding_knowledge = self._get_default_breeding_knowledge()
        except ConfigurationError as e:
            self.logger.warning(f"Could not load breeding knowledge: {e}")
            self.breeding_knowledge = self._get_default_breeding_knowledge()
        
        # Base success rates for each technique (can be modified by conditions)
        self.base_success_rates = {
            BreedingTechnique.CROSS_POLLINATION: 0.65,
            BreedingTechnique.SELF_POLLINATION: 0.80,
            BreedingTechnique.GRAFTING: 0.70,
            BreedingTechnique.CLONING: 0.85
        }
        
        # Time to results for each technique (in months)
        self.base_time_to_results = {
            BreedingTechnique.CROSS_POLLINATION: (4.0, 6.0),  # min, max months
            BreedingTechnique.SELF_POLLINATION: (3.0, 4.5),
            BreedingTechnique.GRAFTING: (2.0, 4.0),
            BreedingTechnique.CLONING: (1.0, 2.5)
        }
        
        # Resource requirements for each technique
        self.resource_requirements = {
            BreedingTechnique.CROSS_POLLINATION: [
                "Compatible parent plants", "Pollination tools", "Isolation materials",
                "Seed collection containers", "Growing space for offspring"
            ],
            BreedingTechnique.SELF_POLLINATION: [
                "Isolation bags", "Plant labels", "Seed collection containers",
                "Growing space for offspring"
            ],
            BreedingTechnique.GRAFTING: [
                "Rootstock plants", "Grafting knife", "Grafting tape/clips",
                "Rooting hormone", "Controlled environment"
            ],
            BreedingTechnique.CLONING: [
                "Cutting tools", "Rooting hormone", "Propagation medium",
                "Humidity dome", "Growing containers"
            ]
        }
    
    def recommend_techniques(self, trait_analysis: TraitAnalysis, 
                           rule_results: Optional[List[BreedingRecommendation]] = None,
                           growing_conditions: Optional[GrowingConditions] = None) -> List[TechniqueRecommendation]:
        """
        Generate technique recommendations based on trait analysis and rule results.
        
        Args:
            trait_analysis: TraitAnalysis object containing normalized traits and scores
            rule_results: Optional list of BreedingRecommendation from rule engine
            growing_conditions: Optional GrowingConditions for context-aware recommendations
            
        Returns:
            List of TechniqueRecommendation objects sorted by confidence (highest first)
        """
        # Get rule results if not provided
        if rule_results is None:
            rule_results = self.rule_engine.evaluate_rules(trait_analysis)
        
        recommendations = []
        
        # Generate recommendations for each technique suggested by rules
        for rule_result in rule_results:
            try:
                technique_rec = self._generate_technique_recommendation(
                    rule_result, trait_analysis, growing_conditions
                )
                if technique_rec:
                    recommendations.append(technique_rec)
            except Exception as e:
                self.logger.warning(f"Error generating recommendation for {rule_result.technique.value}: {e}")
                continue
        
        # Sort by confidence score (highest first)
        recommendations.sort(key=lambda r: r.confidence, reverse=True)
        
        return recommendations
    
    def _generate_technique_recommendation(self, rule_result: BreedingRecommendation,
                                         trait_analysis: TraitAnalysis,
                                         growing_conditions: Optional[GrowingConditions]) -> Optional[TechniqueRecommendation]:
        """
        Generate a detailed technique recommendation from rule engine result.
        
        Args:
            rule_result: BreedingRecommendation from rule engine
            trait_analysis: TraitAnalysis object
            growing_conditions: Optional growing conditions for context
            
        Returns:
            TechniqueRecommendation object or None if generation fails
        """
        technique = rule_result.technique
        
        # Calculate confidence score
        confidence = self._calculate_confidence_score(rule_result, trait_analysis, growing_conditions)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(rule_result, trait_analysis)
        
        # Generate step-by-step guidance
        steps = self._generate_technique_steps(technique, trait_analysis, growing_conditions)
        
        # Get resource requirements
        resources = self._get_technique_resources(technique, growing_conditions)
        
        # Calculate success rate
        success_rate = self._calculate_success_rate(technique, trait_analysis, growing_conditions)
        
        # Generate time estimate
        time_estimate = self._generate_time_estimate(technique, trait_analysis, growing_conditions)
        
        return TechniqueRecommendation(
            technique=technique,
            confidence=confidence,
            reasoning=reasoning,
            steps=steps,
            resources_needed=resources,
            success_rate=success_rate,
            time_to_results=time_estimate
        )
    
    def _calculate_confidence_score(self, rule_result: BreedingRecommendation,
                                  trait_analysis: TraitAnalysis,
                                  growing_conditions: Optional[GrowingConditions]) -> float:
        """
        Calculate confidence score for a technique recommendation.
        
        Args:
            rule_result: BreedingRecommendation from rule engine
            trait_analysis: TraitAnalysis object
            growing_conditions: Optional growing conditions
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Start with rule engine confidence
        base_confidence = rule_result.confidence
        
        # Adjust based on rule score strength
        score_factor = min(1.0, rule_result.score * 1.2)  # Boost strong scores
        
        # Adjust based on trait data completeness
        trait_completeness = len(trait_analysis.normalized_traits) / 4.0  # Assume 4 main traits
        completeness_factor = min(1.0, trait_completeness)
        
        # Adjust based on breeding potential
        potential_factor = trait_analysis.breeding_potential
        
        # Adjust based on growing conditions if available
        conditions_factor = 1.0
        if growing_conditions:
            conditions_factor = self._get_conditions_confidence_factor(
                rule_result.technique, growing_conditions
            )
        
        # Calculate weighted confidence
        confidence = (
            base_confidence * 0.4 +
            score_factor * 0.25 +
            completeness_factor * 0.15 +
            potential_factor * 0.1 +
            conditions_factor * 0.1
        )
        
        return max(0.0, min(1.0, confidence))
    
    def _get_conditions_confidence_factor(self, technique: BreedingTechnique,
                                        growing_conditions: GrowingConditions) -> float:
        """
        Calculate confidence adjustment based on growing conditions.
        
        Args:
            technique: BreedingTechnique being evaluated
            growing_conditions: User's growing conditions
            
        Returns:
            Confidence factor (0.5 to 1.2)
        """
        factor = 1.0
        
        # Experience level adjustments
        if growing_conditions.experience_level.value == "beginner":
            if technique in [BreedingTechnique.CLONING, BreedingTechnique.SELF_POLLINATION]:
                factor += 0.1  # Easier techniques for beginners
            else:
                factor -= 0.2  # Harder techniques for beginners
        elif growing_conditions.experience_level.value == "advanced":
            if technique in [BreedingTechnique.CROSS_POLLINATION, BreedingTechnique.GRAFTING]:
                factor += 0.2  # Advanced techniques for experienced users
        
        # Environment adjustments
        if growing_conditions.environment.value == "indoor":
            if technique == BreedingTechnique.CLONING:
                factor += 0.1  # Controlled environment good for cloning
            elif technique == BreedingTechnique.CROSS_POLLINATION:
                factor -= 0.1  # Harder to cross-pollinate indoors
        elif growing_conditions.environment.value == "greenhouse":
            factor += 0.1  # Greenhouse generally good for all techniques
        
        # Space constraints
        if growing_conditions.space_available < 2.0:  # Less than 2 square meters
            if technique == BreedingTechnique.CROSS_POLLINATION:
                factor -= 0.2  # Need space for multiple plants
        
        # Time availability
        if growing_conditions.available_time.value == "low":
            if technique in [BreedingTechnique.CLONING, BreedingTechnique.SELF_POLLINATION]:
                factor += 0.1  # Less maintenance required
            else:
                factor -= 0.1  # More intensive techniques
        
        return max(0.5, min(1.2, factor))
    
    def _generate_reasoning(self, rule_result: BreedingRecommendation,
                          trait_analysis: TraitAnalysis) -> str:
        """
        Generate human-readable reasoning for the recommendation.
        
        Args:
            rule_result: BreedingRecommendation from rule engine
            trait_analysis: TraitAnalysis object
            
        Returns:
            Reasoning string explaining why this technique is recommended
        """
        technique = rule_result.technique
        
        # Base reasoning from rule matches
        rule_reasons = []
        for rule_name in rule_result.rule_matches:
            if "composite_score" in rule_name:
                rule_reasons.append(f"strong overall performance (score: {trait_analysis.composite_score:.2f})")
            elif "trait_stability" in rule_name:
                rule_reasons.append("stable trait profile suitable for preservation")
            elif "root_fill" in rule_name:
                rule_reasons.append("poor root performance would benefit from superior rootstock")
            elif "exceptional" in rule_name:
                rule_reasons.append(f"exceptional traits worth preserving: {', '.join(trait_analysis.dominant_traits)}")
            elif "diversity" in rule_name:
                rule_reasons.append("good genetic diversity potential for crossing")
        
        # Add trait-specific reasoning
        trait_reasons = []
        if trait_analysis.dominant_traits:
            trait_reasons.append(f"strong in {', '.join(trait_analysis.dominant_traits)}")
        if trait_analysis.improvement_areas:
            trait_reasons.append(f"could improve {', '.join(trait_analysis.improvement_areas)}")
        
        # Combine reasoning
        reasoning_parts = []
        if rule_reasons:
            reasoning_parts.extend(rule_reasons)
        if trait_reasons:
            reasoning_parts.extend(trait_reasons)
        
        if not reasoning_parts:
            reasoning_parts.append(f"moderate suitability for {technique.value.replace('_', ' ')}")
        
        return f"Recommended because: {'; '.join(reasoning_parts)}."
    
    def _generate_technique_steps(self, technique: BreedingTechnique,
                                trait_analysis: TraitAnalysis,
                                growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """
        Generate step-by-step guidance for a breeding technique.
        
        Args:
            technique: BreedingTechnique to generate steps for
            trait_analysis: TraitAnalysis object for context
            growing_conditions: Optional growing conditions for customization
            
        Returns:
            List of step-by-step instructions
        """
        if technique == BreedingTechnique.CROSS_POLLINATION:
            return self._get_cross_pollination_steps(trait_analysis, growing_conditions)
        elif technique == BreedingTechnique.SELF_POLLINATION:
            return self._get_self_pollination_steps(trait_analysis, growing_conditions)
        elif technique == BreedingTechnique.GRAFTING:
            return self._get_grafting_steps(trait_analysis, growing_conditions)
        elif technique == BreedingTechnique.CLONING:
            return self._get_cloning_steps(trait_analysis, growing_conditions)
        else:
            return ["Technique-specific steps not available"]
    
    def _get_cross_pollination_steps(self, trait_analysis: TraitAnalysis,
                                   growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate cross-pollination specific steps."""
        steps = [
            "1. Select compatible parent plants with complementary traits",
            "2. Isolate flower buds before they open using small bags or covers",
            "3. Remove stamens from the female parent to prevent self-pollination",
            "4. Collect pollen from the male parent when flowers are fully open",
            "5. Transfer pollen to the stigma of the female parent using a small brush",
            "6. Re-cover the pollinated flower and label with cross information",
            "7. Monitor for successful fruit/seed development over the following weeks",
            "8. Harvest seeds when mature and plant to evaluate offspring traits"
        ]
        
        # Add trait-specific guidance
        if "length" in trait_analysis.improvement_areas:
            steps.append("Focus on selecting male parents with superior length characteristics")
        if "root_fill" in trait_analysis.improvement_areas:
            steps.append("Choose parents with strong root systems to improve this trait")
        
        # Add experience-level adjustments
        if growing_conditions and growing_conditions.experience_level.value == "beginner":
            steps.insert(1, "Start with plants that have large, easily accessible flowers")
            steps.append("Keep detailed records of all crosses for future reference")
        
        return steps
    
    def _get_self_pollination_steps(self, trait_analysis: TraitAnalysis,
                                  growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate self-pollination specific steps."""
        steps = [
            "1. Select plants with the strongest desired traits for self-pollination",
            "2. Isolate flower buds before opening to prevent cross-contamination",
            "3. Allow flowers to self-pollinate naturally or assist with gentle shaking",
            "4. Keep isolation covers in place until fruit/seed development begins",
            "5. Label self-pollinated branches clearly with date and plant ID",
            "6. Monitor seed development and harvest when fully mature",
            "7. Plant seeds and evaluate offspring for trait consistency",
            "8. Select the best offspring for further self-pollination cycles"
        ]
        
        # Add trait-specific guidance
        if len(trait_analysis.dominant_traits) >= 3:
            steps.insert(1, f"Focus on preserving these strong traits: {', '.join(trait_analysis.dominant_traits)}")
        
        return steps
    
    def _get_grafting_steps(self, trait_analysis: TraitAnalysis,
                          growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate grafting specific steps."""
        steps = [
            "1. Select appropriate rootstock with strong root characteristics",
            "2. Choose healthy scion wood from the desired variety",
            "3. Make clean, matching cuts on both rootstock and scion",
            "4. Join the pieces ensuring cambium layers align properly",
            "5. Secure the graft union with grafting tape or clips",
            "6. Apply grafting wax or sealant to prevent moisture loss",
            "7. Place in controlled environment with high humidity",
            "8. Monitor for successful union formation over 2-4 weeks",
            "9. Gradually acclimate to normal growing conditions"
        ]
        
        # Add trait-specific guidance
        if "root_fill" in trait_analysis.improvement_areas:
            steps.insert(1, "Prioritize rootstock varieties known for superior root systems")
        
        return steps
    
    def _get_cloning_steps(self, trait_analysis: TraitAnalysis,
                         growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate cloning specific steps."""
        steps = [
            "1. Select healthy parent plant with exceptional traits to preserve",
            "2. Take 4-6 inch cuttings from vigorous, disease-free growth",
            "3. Remove lower leaves and make clean cut just below a node",
            "4. Dip cutting in rooting hormone if available",
            "5. Plant in well-draining propagation medium",
            "6. Place under humidity dome or in high-humidity environment",
            "7. Provide bright, indirect light and maintain consistent moisture",
            "8. Monitor for root development over 2-4 weeks",
            "9. Transplant rooted cuttings to individual containers"
        ]
        
        # Add trait-specific guidance
        if trait_analysis.dominant_traits:
            steps.insert(1, f"Focus on preserving these exceptional traits: {', '.join(trait_analysis.dominant_traits)}")
        
        return steps
    
    def _get_technique_resources(self, technique: BreedingTechnique,
                               growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """
        Get resource requirements for a technique, adjusted for growing conditions.
        
        Args:
            technique: BreedingTechnique to get resources for
            growing_conditions: Optional growing conditions for customization
            
        Returns:
            List of required resources
        """
        base_resources = self.resource_requirements[technique].copy()
        
        # Add condition-specific resources
        if growing_conditions:
            if growing_conditions.environment.value == "indoor":
                if "Growing lights" not in base_resources:
                    base_resources.append("Growing lights")
            elif growing_conditions.environment.value == "outdoor":
                if technique == BreedingTechnique.CROSS_POLLINATION:
                    base_resources.append("Weather protection materials")
        
        return base_resources
    
    def _calculate_success_rate(self, technique: BreedingTechnique,
                              trait_analysis: TraitAnalysis,
                              growing_conditions: Optional[GrowingConditions]) -> float:
        """
        Calculate expected success rate for a technique.
        
        Args:
            technique: BreedingTechnique being evaluated
            trait_analysis: TraitAnalysis object
            growing_conditions: Optional growing conditions
            
        Returns:
            Success rate between 0.0 and 1.0
        """
        base_rate = self.base_success_rates[technique]
        
        # Adjust based on trait quality
        trait_factor = 1.0
        if trait_analysis.breeding_potential > 0.7:
            trait_factor = 1.1  # High potential increases success
        elif trait_analysis.breeding_potential < 0.3:
            trait_factor = 0.9  # Low potential decreases success
        
        # Adjust based on growing conditions
        conditions_factor = 1.0
        if growing_conditions:
            if growing_conditions.experience_level.value == "beginner":
                if technique in [BreedingTechnique.CLONING, BreedingTechnique.SELF_POLLINATION]:
                    conditions_factor = 1.05  # Easier techniques
                else:
                    conditions_factor = 0.85  # Harder techniques
            elif growing_conditions.experience_level.value == "advanced":
                conditions_factor = 1.1  # Experience helps all techniques
            
            if growing_conditions.environment.value == "greenhouse":
                conditions_factor *= 1.05  # Controlled environment helps
        
        success_rate = base_rate * trait_factor * conditions_factor
        return max(0.1, min(0.95, success_rate))  # Keep within reasonable bounds
    
    def _generate_time_estimate(self, technique: BreedingTechnique,
                              trait_analysis: TraitAnalysis,
                              growing_conditions: Optional[GrowingConditions]) -> str:
        """
        Generate time estimate for technique results.
        
        Args:
            technique: BreedingTechnique being evaluated
            trait_analysis: TraitAnalysis object
            growing_conditions: Optional growing conditions
            
        Returns:
            Time estimate string (e.g., "3-4 months")
        """
        base_min, base_max = self.base_time_to_results[technique]
        
        # Adjust based on growing conditions
        time_factor = 1.0
        if growing_conditions:
            if growing_conditions.environment.value == "indoor":
                time_factor = 0.9  # Controlled environment speeds things up
            elif growing_conditions.environment.value == "greenhouse":
                time_factor = 0.85  # Even better control
            elif growing_conditions.environment.value == "outdoor":
                time_factor = 1.1  # Weather dependent, potentially slower
        
        # Adjust based on trait characteristics
        if trait_analysis.breeding_potential > 0.8:
            time_factor *= 0.95  # High potential may develop faster
        
        adjusted_min = base_min * time_factor
        adjusted_max = base_max * time_factor
        
        # Format as readable string
        if adjusted_min == adjusted_max:
            return f"{adjusted_min:.1f} months"
        else:
            return f"{adjusted_min:.1f}-{adjusted_max:.1f} months"
    
    def _get_default_breeding_knowledge(self) -> Dict[str, Any]:
        """
        Provide default breeding knowledge when configuration is not available.
        
        Returns:
            Dictionary containing default breeding knowledge
        """
        return {
            "techniques": {
                "cross_pollination": {
                    "description": "Combining genetic material from two different plants",
                    "difficulty": "intermediate",
                    "time_investment": "high"
                },
                "self_pollination": {
                    "description": "Allowing a plant to pollinate itself",
                    "difficulty": "beginner",
                    "time_investment": "low"
                },
                "grafting": {
                    "description": "Joining parts from two plants to grow as one",
                    "difficulty": "advanced",
                    "time_investment": "medium"
                },
                "cloning": {
                    "description": "Creating genetically identical copies through cuttings",
                    "difficulty": "beginner",
                    "time_investment": "low"
                }
            }
        }
    
    def get_confidence_level_description(self, confidence: float) -> str:
        """
        Convert confidence score to descriptive level.
        
        Args:
            confidence: Confidence score between 0.0 and 1.0
            
        Returns:
            Descriptive confidence level string
        """
        if confidence >= 0.8:
            return RecommendationConfidence.VERY_HIGH.value
        elif confidence >= 0.6:
            return RecommendationConfidence.HIGH.value
        elif confidence >= 0.4:
            return RecommendationConfidence.MODERATE.value
        elif confidence >= 0.2:
            return RecommendationConfidence.LOW.value
        else:
            return RecommendationConfidence.VERY_LOW.value
    
    def get_success_rate_description(self, success_rate: float) -> str:
        """
        Convert success rate to descriptive level.
        
        Args:
            success_rate: Success rate between 0.0 and 1.0
            
        Returns:
            Descriptive success rate level string
        """
        if success_rate >= 0.85:
            return SuccessRate.VERY_HIGH.value
        elif success_rate >= 0.70:
            return SuccessRate.HIGH.value
        elif success_rate >= 0.50:
            return SuccessRate.MODERATE.value
        elif success_rate >= 0.30:
            return SuccessRate.LOW.value
        else:
            return SuccessRate.VERY_LOW.value
    
    # Specific breeding method advisors
    
    def get_cross_pollination_advice(self, genotype: str, 
                                   available_partners: List[str],
                                   partner_analyses: Dict[str, TraitAnalysis]) -> CrossPollinationAdvice:
        """
        Generate specific cross-pollination advice with partner selection.
        
        Args:
            genotype: Target genotype identifier
            available_partners: List of available partner genotype identifiers
            partner_analyses: Dictionary mapping partner genotypes to their TraitAnalysis
            
        Returns:
            CrossPollinationAdvice object with partner recommendations
        """
        if not available_partners or not partner_analyses:
            return CrossPollinationAdvice(
                recommended_partners=[],
                partner_scores={},
                genetic_diversity_benefits=[],
                expected_traits={}
            )
        
        # Get trait analysis for the target genotype (assume it's available)
        target_analysis = None
        if genotype in partner_analyses:
            target_analysis = partner_analyses[genotype]
        
        partner_scores = {}
        genetic_diversity_benefits = []
        expected_traits = {}
        
        # Evaluate each potential partner
        for partner_id in available_partners:
            if partner_id == genotype:  # Skip self
                continue
                
            if partner_id not in partner_analyses:
                continue
                
            partner_analysis = partner_analyses[partner_id]
            
            # Calculate compatibility score
            compatibility_score = self._calculate_partner_compatibility(
                target_analysis, partner_analysis
            )
            partner_scores[partner_id] = compatibility_score
            
            # Predict expected traits from cross
            if target_analysis:
                expected_cross_traits = self._predict_cross_traits(
                    target_analysis, partner_analysis
                )
                expected_traits[partner_id] = expected_cross_traits
        
        # Sort partners by compatibility score
        sorted_partners = sorted(partner_scores.items(), key=lambda x: x[1], reverse=True)
        recommended_partners = [partner for partner, score in sorted_partners[:5]]  # Top 5
        
        # Generate diversity benefits
        if target_analysis:
            genetic_diversity_benefits = self._identify_diversity_benefits(
                target_analysis, [partner_analyses[p] for p in recommended_partners if p in partner_analyses]
            )
        
        return CrossPollinationAdvice(
            recommended_partners=recommended_partners,
            partner_scores=partner_scores,
            genetic_diversity_benefits=genetic_diversity_benefits,
            expected_traits=expected_traits
        )
    
    def _calculate_partner_compatibility(self, target_analysis: Optional[TraitAnalysis],
                                       partner_analysis: TraitAnalysis) -> float:
        """
        Calculate compatibility score between target and partner genotypes.
        
        Args:
            target_analysis: TraitAnalysis for target genotype (can be None)
            partner_analysis: TraitAnalysis for potential partner
            
        Returns:
            Compatibility score between 0.0 and 1.0
        """
        if not target_analysis:
            # If no target analysis, score based on partner's breeding potential
            return partner_analysis.breeding_potential
        
        compatibility_score = 0.0
        total_weight = 0.0
        
        # Check trait complementarity
        for trait in target_analysis.normalized_traits:
            if trait in partner_analysis.normalized_traits:
                target_z = target_analysis.normalized_traits[trait]
                partner_z = partner_analysis.normalized_traits[trait]
                
                # Calculate complementarity for this trait
                trait_weight = 1.0
                
                # Strong complementarity: one strong, one weak
                if ((target_z >= 0.75 and partner_z <= -0.5) or 
                    (partner_z >= 0.75 and target_z <= -0.5)):
                    trait_compatibility = 1.0
                    trait_weight = 1.5  # Higher weight for strong complementarity
                
                # Moderate complementarity: different performance levels
                elif abs(target_z - partner_z) > 1.0:
                    trait_compatibility = 0.7
                
                # Both strong (good for hybrid vigor)
                elif target_z >= 0.5 and partner_z >= 0.5:
                    trait_compatibility = 0.8
                
                # Average compatibility
                elif abs(target_z - partner_z) > 0.3:
                    trait_compatibility = 0.5
                
                # Poor compatibility (too similar and mediocre)
                else:
                    trait_compatibility = 0.2
                
                compatibility_score += trait_compatibility * trait_weight
                total_weight += trait_weight
        
        # Normalize score
        if total_weight > 0:
            compatibility_score /= total_weight
        
        # Bonus for high breeding potential in partner
        potential_bonus = partner_analysis.breeding_potential * 0.2
        
        # Final compatibility score
        final_score = min(1.0, compatibility_score + potential_bonus)
        
        return max(0.0, final_score)
    
    def _predict_cross_traits(self, target_analysis: TraitAnalysis,
                            partner_analysis: TraitAnalysis) -> Dict[str, float]:
        """
        Predict expected trait values from crossing two genotypes.
        
        Args:
            target_analysis: TraitAnalysis for target genotype
            partner_analysis: TraitAnalysis for partner genotype
            
        Returns:
            Dictionary of predicted trait values for offspring
        """
        predicted_traits = {}
        
        # Simple prediction: average of parents with some hybrid vigor
        for trait in target_analysis.normalized_traits:
            if trait in partner_analysis.normalized_traits:
                target_z = target_analysis.normalized_traits[trait]
                partner_z = partner_analysis.normalized_traits[trait]
                
                # Average of parents
                average_trait = (target_z + partner_z) / 2.0
                
                # Add hybrid vigor bonus if both parents are reasonably good
                if target_z > 0.0 and partner_z > 0.0:
                    hybrid_vigor = min(0.3, (target_z + partner_z) * 0.1)
                    average_trait += hybrid_vigor
                
                predicted_traits[trait] = average_trait
        
        return predicted_traits
    
    def _identify_diversity_benefits(self, target_analysis: TraitAnalysis,
                                   partner_analyses: List[TraitAnalysis]) -> List[str]:
        """
        Identify genetic diversity benefits from crossing with recommended partners.
        
        Args:
            target_analysis: TraitAnalysis for target genotype
            partner_analyses: List of TraitAnalysis for recommended partners
            
        Returns:
            List of diversity benefit descriptions
        """
        benefits = []
        
        # Check for trait improvement opportunities
        for improvement_area in target_analysis.improvement_areas:
            for partner in partner_analyses:
                if improvement_area in partner.dominant_traits:
                    benefits.append(f"Improve {improvement_area} through partner's strength")
                    break
        
        # Check for trait preservation
        if target_analysis.dominant_traits:
            benefits.append(f"Preserve strong {', '.join(target_analysis.dominant_traits)} traits")
        
        # Check for hybrid vigor potential
        strong_partners = [p for p in partner_analyses if p.breeding_potential > 0.7]
        if strong_partners and target_analysis.breeding_potential > 0.6:
            benefits.append("Potential for hybrid vigor in offspring")
        
        # Check for genetic diversity increase
        if len(partner_analyses) > 1:
            benefits.append("Increase genetic diversity through multiple crossing options")
        
        return benefits
    
    def get_grafting_recommendations(self, scion_traits: TraitAnalysis,
                                   available_rootstocks: List[str],
                                   rootstock_data: Dict[str, Dict[str, float]]) -> GraftingAdvice:
        """
        Generate grafting recommendations with rootstock selection.
        
        Args:
            scion_traits: TraitAnalysis for the scion (top part)
            available_rootstocks: List of available rootstock variety identifiers
            rootstock_data: Dictionary mapping rootstock IDs to their trait characteristics
            
        Returns:
            GraftingAdvice object with rootstock recommendations
        """
        if not available_rootstocks or not rootstock_data:
            return GraftingAdvice(
                recommended_rootstocks=[],
                rootstock_benefits={},
                compatibility_scores={}
            )
        
        compatibility_scores = {}
        rootstock_benefits = {}
        
        # Evaluate each rootstock option
        for rootstock_id in available_rootstocks:
            if rootstock_id not in rootstock_data:
                continue
            
            rootstock_traits = rootstock_data[rootstock_id]
            
            # Calculate compatibility score
            compatibility = self._calculate_grafting_compatibility(scion_traits, rootstock_traits)
            compatibility_scores[rootstock_id] = compatibility
            
            # Identify specific benefits
            benefits = self._identify_grafting_benefits(scion_traits, rootstock_traits)
            rootstock_benefits[rootstock_id] = benefits
        
        # Sort rootstocks by compatibility
        sorted_rootstocks = sorted(compatibility_scores.items(), key=lambda x: x[1], reverse=True)
        recommended_rootstocks = [rootstock for rootstock, score in sorted_rootstocks[:3]]  # Top 3
        
        return GraftingAdvice(
            recommended_rootstocks=recommended_rootstocks,
            rootstock_benefits=rootstock_benefits,
            compatibility_scores=compatibility_scores
        )
    
    def _calculate_grafting_compatibility(self, scion_traits: TraitAnalysis,
                                        rootstock_traits: Dict[str, float]) -> float:
        """
        Calculate compatibility between scion and rootstock for grafting.
        
        Args:
            scion_traits: TraitAnalysis for scion
            rootstock_traits: Dictionary of rootstock trait values
            
        Returns:
            Compatibility score between 0.0 and 1.0
        """
        compatibility_score = 0.5  # Base compatibility
        
        # Check if rootstock addresses scion weaknesses
        improvement_bonus = 0.0
        for weakness in scion_traits.improvement_areas:
            if weakness in rootstock_traits:
                rootstock_value = rootstock_traits[weakness]
                if rootstock_value > 0.5:  # Rootstock is strong in this area
                    improvement_bonus += 0.2
        
        # Check root system compatibility (most important for grafting)
        if "root_fill" in rootstock_traits:
            root_score = rootstock_traits["root_fill"]
            if root_score > 0.0:  # Good root system
                compatibility_score += 0.3
            elif root_score > -0.5:  # Adequate root system
                compatibility_score += 0.1
        
        # Check structural compatibility
        structural_compatibility = 0.0
        if "width" in rootstock_traits and "width" in scion_traits.normalized_traits:
            # Similar width is good for grafting success
            width_diff = abs(rootstock_traits["width"] - scion_traits.normalized_traits["width"])
            if width_diff < 0.5:
                structural_compatibility += 0.1
        
        final_score = min(1.0, compatibility_score + improvement_bonus + structural_compatibility)
        return max(0.0, final_score)
    
    def _identify_grafting_benefits(self, scion_traits: TraitAnalysis,
                                  rootstock_traits: Dict[str, float]) -> List[str]:
        """
        Identify specific benefits of grafting with a particular rootstock.
        
        Args:
            scion_traits: TraitAnalysis for scion
            rootstock_traits: Dictionary of rootstock trait values
            
        Returns:
            List of benefit descriptions
        """
        benefits = []
        
        # Check for weakness improvements
        for weakness in scion_traits.improvement_areas:
            if weakness in rootstock_traits and rootstock_traits[weakness] > 0.5:
                benefits.append(f"Improves {weakness} performance")
        
        # Check for root system benefits
        if "root_fill" in rootstock_traits and rootstock_traits["root_fill"] > 0.0:
            benefits.append("Provides superior root system")
        
        # Check for growth benefits
        if "growth_rate" in rootstock_traits and rootstock_traits["growth_rate"] > 0.5:
            benefits.append("Enhances overall growth rate")
        
        # Check for structural support
        if "width" in rootstock_traits and rootstock_traits["width"] > 0.5:
            benefits.append("Provides strong structural foundation")
        
        # General grafting benefits
        benefits.append("Maintains scion's desirable traits")
        benefits.append("Potentially increases disease resistance")
        
        return benefits
    
    def get_cloning_guidance(self, traits: TraitAnalysis,
                           growing_conditions: Optional[GrowingConditions] = None) -> CloningAdvice:
        """
        Generate cloning guidance based on trait analysis.
        
        Args:
            traits: TraitAnalysis for the plant to be cloned
            growing_conditions: Optional growing conditions for customized advice
            
        Returns:
            CloningAdvice object with preservation reasons and methods
        """
        preservation_reasons = []
        cloning_methods = []
        success_factors = []
        
        # Identify preservation reasons
        preservation_reasons = self._identify_preservation_reasons(traits)
        
        # Recommend cloning methods based on conditions
        cloning_methods = self._recommend_cloning_methods(traits, growing_conditions)
        
        # Identify success factors
        success_factors = self._identify_cloning_success_factors(traits, growing_conditions)
        
        return CloningAdvice(
            preservation_reasons=preservation_reasons,
            cloning_methods=cloning_methods,
            success_factors=success_factors
        )
    
    def _identify_preservation_reasons(self, traits: TraitAnalysis) -> List[str]:
        """
        Identify reasons why this genotype should be preserved through cloning.
        
        Args:
            traits: TraitAnalysis for the genotype
            
        Returns:
            List of preservation reason descriptions
        """
        reasons = []
        
        # Exceptional traits
        if traits.dominant_traits:
            reasons.append(f"Preserve exceptional {', '.join(traits.dominant_traits)} characteristics")
        
        # High breeding potential
        if traits.breeding_potential > 0.8:
            reasons.append(f"Maintain high breeding potential ({traits.breeding_potential:.2f})")
        
        # Unique trait combinations
        if len(traits.dominant_traits) >= 2:
            reasons.append("Preserve unique combination of strong traits")
        
        # Stable performance
        if len(traits.improvement_areas) <= 1:
            reasons.append("Maintain stable, well-balanced trait profile")
        
        # High composite score
        if traits.composite_score > 0.8:
            reasons.append(f"Preserve superior overall performance ({traits.composite_score:.2f})")
        
        return reasons
    
    def _recommend_cloning_methods(self, traits: TraitAnalysis,
                                 growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """
        Recommend specific cloning methods based on traits and conditions.
        
        Args:
            traits: TraitAnalysis for the genotype
            growing_conditions: Optional growing conditions
            
        Returns:
            List of recommended cloning method descriptions
        """
        methods = []
        
        # Basic cutting method (always recommended)
        methods.append("Stem cuttings - most reliable method for most plants")
        
        # Condition-specific methods
        if growing_conditions:
            if growing_conditions.environment == Environment.INDOOR:
                methods.append("Hydroponic propagation - ideal for controlled indoor environment")
            
            if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                methods.append("Water rooting - simple method for beginners")
            elif growing_conditions.experience_level == ExperienceLevel.ADVANCED:
                methods.append("Air layering - advanced technique for difficult-to-root varieties")
                methods.append("Tissue culture - for maximum genetic fidelity")
        
        # Trait-specific methods
        if "root_fill" in traits.improvement_areas:
            methods.append("Use rooting hormone to enhance root development")
        
        if traits.breeding_potential > 0.9:
            methods.append("Multiple propagation methods to ensure preservation")
        
        return methods
    
    def _identify_cloning_success_factors(self, traits: TraitAnalysis,
                                        growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """
        Identify factors that will contribute to cloning success.
        
        Args:
            traits: TraitAnalysis for the genotype
            growing_conditions: Optional growing conditions
            
        Returns:
            List of success factor descriptions
        """
        factors = []
        
        # General success factors
        factors.append("Select healthy, disease-free parent material")
        factors.append("Maintain consistent moisture without waterlogging")
        factors.append("Provide bright, indirect light during rooting")
        factors.append("Keep humidity high (70-80%) during initial rooting phase")
        
        # Condition-specific factors
        if growing_conditions:
            if growing_conditions.environment == Environment.INDOOR:
                factors.append("Use grow lights to supplement natural light")
            
            if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                factors.append("Start with easy-to-root varieties to build confidence")
                factors.append("Keep detailed records of timing and conditions")
            
            if growing_conditions.space_available < 2.0:
                factors.append("Use compact propagation setups to maximize space efficiency")
        
        # Trait-specific factors
        if "growth_rate" in traits.dominant_traits:
            factors.append("Fast-growing varieties typically root more easily")
        
        if traits.composite_score > 0.8:
            factors.append("High-quality parent plants generally produce better clones")
        
        return factors
    
    def get_self_pollination_guidance(self, traits: TraitAnalysis,
                                    growing_conditions: Optional[GrowingConditions] = None) -> Dict[str, Any]:
        """
        Generate self-pollination guidance based on trait analysis.
        
        Args:
            traits: TraitAnalysis for the plant to be self-pollinated
            growing_conditions: Optional growing conditions for customized advice
            
        Returns:
            Dictionary containing self-pollination guidance
        """
        guidance = {
            "suitability_score": 0.0,
            "preservation_targets": [],
            "isolation_methods": [],
            "timing_recommendations": [],
            "success_indicators": [],
            "potential_risks": []
        }
        
        # Calculate suitability score
        guidance["suitability_score"] = self._calculate_self_pollination_suitability(traits)
        
        # Identify traits to preserve
        guidance["preservation_targets"] = self._identify_self_pollination_targets(traits)
        
        # Recommend isolation methods
        guidance["isolation_methods"] = self._recommend_isolation_methods(growing_conditions)
        
        # Provide timing recommendations
        guidance["timing_recommendations"] = self._get_self_pollination_timing(growing_conditions)
        
        # Identify success indicators
        guidance["success_indicators"] = self._get_self_pollination_success_indicators()
        
        # Identify potential risks
        guidance["potential_risks"] = self._identify_self_pollination_risks(traits)
        
        return guidance
    
    def _calculate_self_pollination_suitability(self, traits: TraitAnalysis) -> float:
        """Calculate suitability score for self-pollination."""
        suitability = 0.5  # Base suitability
        
        # Bonus for strong traits to preserve
        if traits.dominant_traits:
            suitability += len(traits.dominant_traits) * 0.1
        
        # Bonus for high composite score
        if traits.composite_score > 0.7:
            suitability += 0.2
        
        # Penalty for many weak traits (crossing might be better)
        if len(traits.improvement_areas) > 2:
            suitability -= 0.2
        
        # Bonus for trait stability
        trait_variance = len(traits.improvement_areas) / max(1, len(traits.normalized_traits))
        if trait_variance < 0.3:  # Low variance = stable traits
            suitability += 0.2
        
        return max(0.0, min(1.0, suitability))
    
    def _identify_self_pollination_targets(self, traits: TraitAnalysis) -> List[str]:
        """Identify specific traits to preserve through self-pollination."""
        targets = []
        
        if traits.dominant_traits:
            targets.extend([f"Preserve {trait} excellence" for trait in traits.dominant_traits])
        
        if traits.composite_score > 0.8:
            targets.append("Maintain overall superior performance")
        
        if len(traits.improvement_areas) <= 1:
            targets.append("Preserve well-balanced trait profile")
        
        return targets
    
    def _recommend_isolation_methods(self, growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Recommend isolation methods for self-pollination."""
        methods = [
            "Use paper or cloth bags to cover flower buds before opening",
            "Secure bags with twist ties or rubber bands",
            "Label each isolated flower with date and plant ID"
        ]
        
        if growing_conditions:
            if growing_conditions.environment == Environment.OUTDOOR:
                methods.append("Check bags regularly for weather damage")
            elif growing_conditions.environment == Environment.INDOOR:
                methods.append("Ensure adequate air circulation around bagged flowers")
        
        return methods
    
    def _get_self_pollination_timing(self, growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Get timing recommendations for self-pollination."""
        timing = [
            "Isolate buds 1-2 days before expected opening",
            "Allow natural self-pollination for 3-5 days",
            "Remove bags after pollination is complete"
        ]
        
        if growing_conditions:
            if growing_conditions.environment == Environment.OUTDOOR:
                timing.append("Time isolation to avoid rainy periods")
        
        return timing
    
    def _get_self_pollination_success_indicators(self) -> List[str]:
        """Get success indicators for self-pollination."""
        return [
            "Flower petals wilt and drop naturally",
            "Fruit or seed pod begins to develop within 1-2 weeks",
            "No signs of flower abortion or premature dropping",
            "Developing fruits show normal size and color progression"
        ]
    
    def _identify_self_pollination_risks(self, traits: TraitAnalysis) -> List[str]:
        """Identify potential risks of self-pollination."""
        risks = []
        
        if len(traits.improvement_areas) > 2:
            risks.append("May perpetuate multiple weak traits")
        
        if traits.breeding_potential < 0.5:
            risks.append("Low breeding potential may result in poor offspring")
        
        risks.extend([
            "Potential for inbreeding depression over multiple generations",
            "Reduced genetic diversity in offspring",
            "May not address existing trait weaknesses"
        ])
        
        return risks