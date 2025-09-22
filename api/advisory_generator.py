"""
Advisory Output Generator for creating user-friendly breeding recommendations.

This module implements the AdvisoryGenerator class that converts technical breeding
recommendations into clear, actionable advice for plant breeders of all experience levels.
"""
from typing import Dict, List, Optional, Tuple, Any
import logging
from dataclasses import dataclass
from enum import Enum

from breeding_models import (
    TraitAnalysis, TechniqueRecommendation, BreedingAdvice, YieldForecast,
    BreedingTechnique, GrowingConditions, Environment, ExperienceLevel, TimeAvailability
)


class AdviceComplexity(Enum):
    """Complexity levels for advice output."""
    SIMPLE = "simple"          # Beginner-friendly, minimal technical terms
    DETAILED = "detailed"      # Intermediate level with more explanation
    COMPREHENSIVE = "comprehensive"  # Advanced level with full technical details


class OutputFormat(Enum):
    """Output format options for advice."""
    SUMMARY = "summary"        # Brief overview
    STEP_BY_STEP = "step_by_step"  # Detailed instructions
    COMPARISON = "comparison"   # Multiple options with pros/cons


@dataclass
class AdviceTemplate:
    """Template for generating formatted advice output."""
    technique_name: str
    user_friendly_name: str
    summary_template: str
    detailed_template: str
    pros_template: List[str]
    cons_template: List[str]
    beginner_tips: List[str]
    advanced_tips: List[str]


class AdvisoryGenerator:
    """
    Generates user-friendly breeding advice from technical recommendations.
    
    This class converts technical breeding recommendations into clear, actionable
    advice tailored to the user's experience level and growing conditions.
    """
    
    def __init__(self):
        """Initialize the AdvisoryGenerator with templates and formatting rules."""
        self.logger = logging.getLogger(__name__)
        
        # Initialize advice templates for each breeding technique
        self.advice_templates = self._initialize_advice_templates()
        
        # User-friendly technique names
        self.technique_names = {
            BreedingTechnique.CROSS_POLLINATION: "Cross-Breeding",
            BreedingTechnique.SELF_POLLINATION: "Self-Breeding", 
            BreedingTechnique.GRAFTING: "Grafting",
            BreedingTechnique.CLONING: "Cloning"
        }
        
        # Confidence level descriptions
        self.confidence_descriptions = {
            (0.8, 1.0): "highly recommended",
            (0.6, 0.8): "recommended", 
            (0.4, 0.6): "moderately suitable",
            (0.2, 0.4): "potentially suitable",
            (0.0, 0.2): "not strongly recommended"
        }
        
        # Success rate descriptions
        self.success_rate_descriptions = {
            (0.85, 1.0): "very high success rate",
            (0.70, 0.85): "high success rate",
            (0.50, 0.70): "moderate success rate", 
            (0.30, 0.50): "lower success rate",
            (0.0, 0.30): "challenging success rate"
        }
    
    def generate_breeding_advice(self, recommendations: List[TechniqueRecommendation],
                               yield_forecast: YieldForecast,
                               growing_conditions: Optional[GrowingConditions] = None,
                               complexity: AdviceComplexity = AdviceComplexity.DETAILED) -> BreedingAdvice:
        """
        Generate comprehensive breeding advice from recommendations and forecast.
        
        Args:
            recommendations: List of TechniqueRecommendation objects
            yield_forecast: YieldForecast object with productivity predictions
            growing_conditions: Optional GrowingConditions for context
            complexity: AdviceComplexity level for output detail
            
        Returns:
            BreedingAdvice object with user-friendly recommendations
        """
        if not recommendations:
            return self._generate_fallback_advice(yield_forecast)
        
        # Sort recommendations by confidence (highest first)
        sorted_recommendations = sorted(recommendations, key=lambda r: r.confidence, reverse=True)
        primary_recommendation = sorted_recommendations[0]
        alternative_options = sorted_recommendations[1:3]  # Top 2 alternatives
        
        # Generate user-friendly summary
        user_friendly_summary = self._generate_summary(
            primary_recommendation, yield_forecast, growing_conditions, complexity
        )
        
        # Generate detailed steps
        detailed_steps = self._generate_detailed_steps(
            primary_recommendation, growing_conditions, complexity
        )
        
        # Generate warnings and tips
        warnings_and_tips = self._generate_warnings_and_tips(
            primary_recommendation, alternative_options, growing_conditions
        )
        
        return BreedingAdvice(
            primary_recommendation=primary_recommendation,
            alternative_options=alternative_options,
            yield_forecast=yield_forecast,
            user_friendly_summary=user_friendly_summary,
            detailed_steps=detailed_steps,
            warnings_and_tips=warnings_and_tips
        )
    
    def _generate_summary(self, recommendation: TechniqueRecommendation,
                         yield_forecast: YieldForecast,
                         growing_conditions: Optional[GrowingConditions],
                         complexity: AdviceComplexity) -> str:
        """
        Generate a user-friendly summary of the breeding recommendation.
        
        Args:
            recommendation: Primary TechniqueRecommendation
            yield_forecast: YieldForecast object
            growing_conditions: Optional growing conditions
            complexity: Complexity level for output
            
        Returns:
            User-friendly summary string
        """
        technique_name = self.technique_names[recommendation.technique]
        confidence_desc = self._get_confidence_description(recommendation.confidence)
        success_desc = self._get_success_rate_description(recommendation.success_rate)
        
        # Format productivity information
        productivity_text = self._format_productivity_gain(yield_forecast.productivity_gain_percent)
        time_text = self._format_time_estimate(yield_forecast.harvest_time_months)
        
        if complexity == AdviceComplexity.SIMPLE:
            return (f"{technique_name} is {confidence_desc} for your plant. "
                   f"Expected results in {time_text} with {productivity_text}. "
                   f"This method has a {success_desc}.")
        
        elif complexity == AdviceComplexity.DETAILED:
            return (f"Based on your plant's characteristics, {technique_name.lower()} is "
                   f"{confidence_desc}. Reasoning: {recommendation.reasoning} "
                   f"You can expect results in {time_text} with {productivity_text}. "
                   f"This approach has a {success_desc} given your situation.")
        
        else:  # COMPREHENSIVE
            confidence_percent = f"{recommendation.confidence * 100:.0f}%"
            success_percent = f"{recommendation.success_rate * 100:.0f}%"
            return (f"Technical Analysis: {technique_name} shows {confidence_percent} "
                   f"recommendation confidence with {success_percent} expected success rate. "
                   f"{recommendation.reasoning} Projected timeline: {time_text}. "
                   f"Expected outcome: {productivity_text}.")
    
    def _generate_detailed_steps(self, recommendation: TechniqueRecommendation,
                               growing_conditions: Optional[GrowingConditions],
                               complexity: AdviceComplexity) -> List[str]:
        """
        Generate detailed step-by-step instructions.
        
        Args:
            recommendation: TechniqueRecommendation object
            growing_conditions: Optional growing conditions
            complexity: Complexity level for output
            
        Returns:
            List of detailed step instructions
        """
        base_steps = recommendation.steps.copy()
        
        # Add context-specific guidance
        if growing_conditions:
            base_steps.extend(self._get_context_specific_steps(
                recommendation.technique, growing_conditions
            ))
        
        # Add resource preparation step
        resource_step = self._format_resource_preparation(recommendation.resources_needed)
        base_steps.insert(0, resource_step)
        
        # Add complexity-appropriate details
        if complexity == AdviceComplexity.SIMPLE:
            # Simplify language and combine related steps
            return self._simplify_steps(base_steps)
        elif complexity == AdviceComplexity.COMPREHENSIVE:
            # Add technical details and troubleshooting
            return self._enhance_steps_with_details(base_steps, recommendation)
        
        return base_steps  # DETAILED level uses base steps as-is
    
    def _generate_warnings_and_tips(self, primary: TechniqueRecommendation,
                                  alternatives: List[TechniqueRecommendation],
                                  growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """
        Generate warnings, tips, and risk mitigation advice.
        
        Args:
            primary: Primary TechniqueRecommendation
            alternatives: List of alternative recommendations
            growing_conditions: Optional growing conditions
            
        Returns:
            List of warnings and tips
        """
        warnings_and_tips = []
        
        # Confidence-based warnings
        if primary.confidence < 0.6:
            warnings_and_tips.append(
                "⚠️ Moderate confidence: Consider trying multiple approaches or "
                "gathering more information about your plant's characteristics."
            )
        
        # Success rate warnings
        if primary.success_rate < 0.5:
            warnings_and_tips.append(
                "⚠️ Lower success rate: This method may be challenging. "
                "Consider starting with easier alternatives or seeking expert guidance."
            )
        
        # Technique-specific tips
        technique_tips = self._get_technique_specific_tips(primary.technique, growing_conditions)
        warnings_and_tips.extend(technique_tips)
        
        # Alternative options tip
        if alternatives:
            alt_names = [self.technique_names[alt.technique] for alt in alternatives[:2]]
            warnings_and_tips.append(
                f"💡 Alternative approaches: Consider {' or '.join(alt_names)} "
                f"if the primary method doesn't suit your situation."
            )
        
        # Experience-based tips
        if growing_conditions:
            exp_tips = self._get_experience_based_tips(growing_conditions.experience_level)
            warnings_and_tips.extend(exp_tips)
        
        return warnings_and_tips
    
    def format_cross_advice(self, parent1: str, parent2: str, 
                          forecast: YieldForecast) -> str:
        """
        Format specific cross-pollination advice.
        
        Args:
            parent1: First parent plant identifier
            parent2: Second parent plant identifier
            forecast: YieldForecast for the cross
            
        Returns:
            Formatted cross-pollination advice string
        """
        productivity_text = self._format_productivity_gain(forecast.productivity_gain_percent)
        time_text = self._format_time_estimate(forecast.harvest_time_months)
        
        return (f"Cross Plant {parent1} with Plant {parent2} → "
               f"expect harvest in {time_text}, with {productivity_text}")
    
    def create_step_by_step_guide(self, recommendation: TechniqueRecommendation,
                                growing_conditions: Optional[GrowingConditions] = None) -> List[str]:
        """
        Create a comprehensive step-by-step guide for a technique.
        
        Args:
            recommendation: TechniqueRecommendation object
            growing_conditions: Optional growing conditions for customization
            
        Returns:
            List of detailed step-by-step instructions
        """
        guide = []
        
        # Add preparation section
        guide.append("🔧 PREPARATION:")
        guide.extend([f"  • {resource}" for resource in recommendation.resources_needed])
        guide.append("")
        
        # Add main steps (including context-specific ones)
        all_steps = recommendation.steps.copy()
        if growing_conditions:
            context_steps = self._get_context_specific_steps(recommendation.technique, growing_conditions)
            all_steps.extend(context_steps)
        
        guide.append("📋 STEP-BY-STEP INSTRUCTIONS:")
        for i, step in enumerate(all_steps, 1):
            # Clean up step numbering if it already exists
            clean_step = step
            if step.strip().startswith(f"{i}."):
                clean_step = step.strip()[len(f"{i}."):]
            elif any(step.strip().startswith(f"{j}.") for j in range(1, 20)):
                # Remove any existing numbering
                clean_step = '. '.join(step.split('.')[1:])
            
            guide.append(f"  {i}. {clean_step.strip()}")
        
        # Add timing information
        guide.append("")
        guide.append("⏱️ TIMELINE:")
        guide.append(f"  • Expected results: {recommendation.time_to_results}")
        guide.append(f"  • Success rate: {recommendation.success_rate * 100:.0f}%")
        
        # Add technique-specific tips
        if growing_conditions:
            tips = self._get_technique_specific_tips(recommendation.technique, growing_conditions)
            if tips:
                guide.append("")
                guide.append("💡 TIPS:")
                guide.extend([f"  • {tip.replace('💡 ', '')}" for tip in tips])
        
        return guide
    
    def generate_comprehensive_advice_package(self, recommendations: List[TechniqueRecommendation],
                                            yield_forecast: YieldForecast,
                                            growing_conditions: Optional[GrowingConditions] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive advice package with multiple options and detailed guidance.
        
        Args:
            recommendations: List of TechniqueRecommendation objects
            yield_forecast: YieldForecast object
            growing_conditions: Optional growing conditions for context
            
        Returns:
            Dictionary containing comprehensive advice package
        """
        if not recommendations:
            return self._generate_fallback_advice_package(yield_forecast)
        
        # Sort recommendations by confidence
        sorted_recommendations = sorted(recommendations, key=lambda r: r.confidence, reverse=True)
        
        # Generate main advice
        main_advice = self.generate_breeding_advice(
            recommendations, yield_forecast, growing_conditions
        )
        
        # Generate pros/cons comparison
        pros_cons = self.create_pros_cons_comparison(sorted_recommendations)
        
        # Generate risk assessment and mitigation
        risk_assessment = self._generate_risk_assessment(sorted_recommendations, growing_conditions)
        
        # Generate step-by-step guides for top options
        step_guides = {}
        for rec in sorted_recommendations[:3]:  # Top 3 options
            technique_name = self.technique_names[rec.technique]
            step_guides[technique_name] = self.create_step_by_step_guide(rec, growing_conditions)
        
        # Generate decision matrix
        decision_matrix = self._create_decision_matrix(sorted_recommendations, growing_conditions)
        
        return {
            "main_advice": main_advice,
            "pros_cons_comparison": pros_cons,
            "risk_assessment": risk_assessment,
            "step_by_step_guides": step_guides,
            "decision_matrix": decision_matrix,
            "summary": self._generate_package_summary(main_advice, len(sorted_recommendations))
        }
    
    def create_pros_cons_comparison(self, recommendations: List[TechniqueRecommendation]) -> Dict[str, Dict[str, List[str]]]:
        """
        Create a pros/cons comparison for multiple recommendations.
        
        Args:
            recommendations: List of TechniqueRecommendation objects to compare
            
        Returns:
            Dictionary with technique names as keys and pros/cons as values
        """
        comparison = {}
        
        for rec in recommendations:
            technique_name = self.technique_names[rec.technique]
            
            # Generate pros
            pros = []
            if rec.confidence >= 0.7:
                pros.append("High confidence recommendation")
            if rec.success_rate >= 0.7:
                pros.append("Good success rate")
            
            # Add technique-specific pros
            template = self.advice_templates.get(rec.technique)
            if template:
                pros.extend(template.pros_template)
            
            # Generate cons
            cons = []
            if rec.confidence < 0.5:
                cons.append("Lower confidence recommendation")
            if rec.success_rate < 0.5:
                cons.append("Challenging success rate")
            
            # Add technique-specific cons
            if template:
                cons.extend(template.cons_template)
            
            comparison[technique_name] = {
                "pros": pros,
                "cons": cons,
                "confidence": f"{rec.confidence * 100:.0f}%",
                "success_rate": f"{rec.success_rate * 100:.0f}%",
                "time_estimate": rec.time_to_results
            }
        
        return comparison
    
    def _initialize_advice_templates(self) -> Dict[BreedingTechnique, AdviceTemplate]:
        """Initialize advice templates for each breeding technique."""
        templates = {}
        
        # Cross-pollination template
        templates[BreedingTechnique.CROSS_POLLINATION] = AdviceTemplate(
            technique_name="cross_pollination",
            user_friendly_name="Cross-Breeding",
            summary_template="Combine traits from two plants to create improved offspring",
            detailed_template="Cross-pollination allows you to combine the best traits from two different plants",
            pros_template=[
                "Creates genetic diversity",
                "Can combine best traits from both parents",
                "Potential for significant improvements"
            ],
            cons_template=[
                "Requires compatible parent plants",
                "Results are not guaranteed",
                "Takes longer to see final results"
            ],
            beginner_tips=[
                "Start with plants that have large, easily accessible flowers",
                "Keep detailed records of all crosses"
            ],
            advanced_tips=[
                "Consider trait heritability when selecting parents",
                "Plan multiple generations for trait stabilization"
            ]
        )
        
        # Self-pollination template
        templates[BreedingTechnique.SELF_POLLINATION] = AdviceTemplate(
            technique_name="self_pollination",
            user_friendly_name="Self-Breeding",
            summary_template="Allow the plant to breed with itself to preserve existing traits",
            detailed_template="Self-pollination helps stabilize and preserve the plant's current good traits",
            pros_template=[
                "Preserves existing good traits",
                "Simple and reliable method",
                "No need for compatible partners"
            ],
            cons_template=[
                "No genetic improvement possible",
                "May reinforce negative traits",
                "Reduces genetic diversity"
            ],
            beginner_tips=[
                "Ideal for preserving plants you already love",
                "Use isolation bags to prevent cross-contamination"
            ],
            advanced_tips=[
                "Monitor for inbreeding depression over generations",
                "Select only the best individuals for continued self-pollination"
            ]
        )
        
        # Grafting template
        templates[BreedingTechnique.GRAFTING] = AdviceTemplate(
            technique_name="grafting",
            user_friendly_name="Grafting",
            summary_template="Join your plant with a stronger root system for better performance",
            detailed_template="Grafting combines your plant's good traits with a rootstock's superior root system",
            pros_template=[
                "Improves root performance immediately",
                "Combines benefits of two plants",
                "Can overcome soil limitations"
            ],
            cons_template=[
                "Requires technical skill",
                "Risk of graft failure",
                "Need compatible rootstock"
            ],
            beginner_tips=[
                "Practice grafting technique on less valuable plants first",
                "Ensure clean cuts and proper alignment"
            ],
            advanced_tips=[
                "Consider rootstock disease resistance",
                "Match growth vigor between scion and rootstock"
            ]
        )
        
        # Cloning template
        templates[BreedingTechnique.CLONING] = AdviceTemplate(
            technique_name="cloning",
            user_friendly_name="Cloning",
            summary_template="Create identical copies of your best plant",
            detailed_template="Cloning produces genetically identical plants that preserve all current traits",
            pros_template=[
                "Preserves exceptional traits perfectly",
                "Quick and reliable results",
                "No genetic variation"
            ],
            cons_template=[
                "No genetic improvement",
                "All clones share same weaknesses",
                "Requires healthy parent plant"
            ],
            beginner_tips=[
                "Take cuttings from healthy, vigorous growth",
                "Maintain high humidity during rooting"
            ],
            advanced_tips=[
                "Time cuttings with plant's natural growth cycles",
                "Consider tissue culture for disease-free clones"
            ]
        )
        
        return templates
    
    def _get_confidence_description(self, confidence: float) -> str:
        """Get user-friendly confidence description."""
        for (min_val, max_val), description in self.confidence_descriptions.items():
            if min_val <= confidence < max_val:
                return description
        return "not recommended"
    
    def _get_success_rate_description(self, success_rate: float) -> str:
        """Get user-friendly success rate description."""
        for (min_val, max_val), description in self.success_rate_descriptions.items():
            if min_val <= success_rate < max_val:
                return description
        return "very low success rate"
    
    def _format_productivity_gain(self, gain_percent: float) -> str:
        """Format productivity gain as user-friendly text."""
        if gain_percent > 20:
            return f"~{gain_percent:.0f}% higher productivity"
        elif gain_percent > 5:
            return f"~{gain_percent:.0f}% better productivity"
        elif gain_percent > -5:
            return "similar productivity"
        elif gain_percent > -20:
            return f"~{abs(gain_percent):.0f}% lower productivity"
        else:
            return f"~{abs(gain_percent):.0f}% significantly lower productivity"
    
    def _format_time_estimate(self, time_range: Tuple[float, float]) -> str:
        """Format time estimate as user-friendly text."""
        min_time, max_time = time_range
        
        if min_time == max_time:
            return f"{min_time:.1f} months"
        elif max_time - min_time <= 0.5:
            avg_time = (min_time + max_time) / 2
            return f"about {avg_time:.1f} months"
        else:
            return f"{min_time:.1f}-{max_time:.1f} months"
    
    def _format_resource_preparation(self, resources: List[str]) -> str:
        """Format resource preparation step."""
        if len(resources) <= 3:
            resource_list = ", ".join(resources)
            return f"Gather required materials: {resource_list}"
        else:
            main_resources = resources[:3]
            additional_count = len(resources) - 3
            resource_list = ", ".join(main_resources)
            return f"Gather required materials: {resource_list} and {additional_count} other items"
    
    def _get_context_specific_steps(self, technique: BreedingTechnique,
                                  growing_conditions: GrowingConditions) -> List[str]:
        """Get additional steps based on growing conditions."""
        additional_steps = []
        
        # Environment-specific steps
        if growing_conditions.environment == Environment.INDOOR:
            if technique == BreedingTechnique.CROSS_POLLINATION:
                additional_steps.append("Use a small brush for manual pollination since natural pollinators aren't available indoors")
        elif growing_conditions.environment == Environment.OUTDOOR:
            additional_steps.append("Monitor weather conditions and protect from rain during critical periods")
        
        # Experience-level adjustments
        if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
            additional_steps.append("Take photos at each step to track progress and learn from the process")
            additional_steps.append("Start with just one or two plants to gain experience")
        
        return additional_steps
    
    def _simplify_steps(self, steps: List[str]) -> List[str]:
        """Simplify steps for beginner users."""
        simplified = []
        for step in steps:
            # Remove technical jargon and combine related steps
            simple_step = step.replace("stigma", "female flower part")
            simple_step = simple_step.replace("stamens", "male flower parts")
            simple_step = simple_step.replace("cambium layers", "growing layers")
            simplified.append(simple_step)
        return simplified
    
    def _enhance_steps_with_details(self, steps: List[str], 
                                  recommendation: TechniqueRecommendation) -> List[str]:
        """Enhance steps with technical details for advanced users."""
        enhanced = []
        for step in steps:
            enhanced.append(step)
            # Add technical notes where appropriate
            if "pollination" in step.lower():
                enhanced.append("  → Technical note: Optimal pollination occurs when stigma is receptive (slightly sticky)")
            elif "grafting" in step.lower() and "cut" in step.lower():
                enhanced.append("  → Technical note: Use sharp, sterile tools and make cuts at 45-degree angles")
        return enhanced
    
    def _get_technique_specific_tips(self, technique: BreedingTechnique,
                                   growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Get technique-specific tips and warnings."""
        tips = []
        template = self.advice_templates.get(technique)
        
        if not template:
            return tips
        
        # Add experience-appropriate tips
        if growing_conditions:
            if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                tips.extend([f"💡 {tip}" for tip in template.beginner_tips])
            elif growing_conditions.experience_level == ExperienceLevel.ADVANCED:
                tips.extend([f"💡 {tip}" for tip in template.advanced_tips])
        
        # Add general technique tips
        if technique == BreedingTechnique.CROSS_POLLINATION:
            tips.append("💡 Best results when both parents are healthy and vigorous")
        elif technique == BreedingTechnique.GRAFTING:
            tips.append("💡 Success depends on proper timing and environmental conditions")
        elif technique == BreedingTechnique.CLONING:
            tips.append("💡 Take cuttings in the morning when plants are well-hydrated")
        
        return tips
    
    def _get_experience_based_tips(self, experience_level: ExperienceLevel) -> List[str]:
        """Get tips based on user experience level."""
        tips = []
        
        if experience_level == ExperienceLevel.BEGINNER:
            tips.extend([
                "💡 Keep detailed records of what you do and when",
                "💡 Don't be discouraged if first attempts don't work perfectly",
                "💡 Consider joining local gardening groups for hands-on learning"
            ])
        elif experience_level == ExperienceLevel.INTERMEDIATE:
            tips.extend([
                "💡 Experiment with timing to optimize success rates",
                "💡 Consider environmental factors like humidity and temperature"
            ])
        elif experience_level == ExperienceLevel.ADVANCED:
            tips.extend([
                "💡 Document results for future breeding program planning",
                "💡 Consider genetic principles when planning multi-generation crosses"
            ])
        
        return tips
    
    def _generate_fallback_advice(self, yield_forecast: YieldForecast) -> BreedingAdvice:
        """Generate fallback advice when no recommendations are available."""
        # Create a basic self-pollination recommendation as fallback
        fallback_recommendation = TechniqueRecommendation(
            technique=BreedingTechnique.SELF_POLLINATION,
            confidence=0.5,
            reasoning="Default recommendation when specific analysis is not available",
            steps=[
                "Allow your plant to self-pollinate naturally",
                "Collect seeds when mature",
                "Plant seeds to evaluate offspring"
            ],
            resources_needed=["Seed collection containers", "Plant labels"],
            success_rate=0.7,
            time_to_results="3-4 months"
        )
        
        return BreedingAdvice(
            primary_recommendation=fallback_recommendation,
            alternative_options=[],
            yield_forecast=yield_forecast,
            user_friendly_summary="Allow your plant to self-pollinate naturally as a basic breeding approach when detailed analysis is not available.",
            detailed_steps=fallback_recommendation.steps,
            warnings_and_tips=["💡 Consider gathering more plant data for better recommendations"]
        )
    
    def _generate_risk_assessment(self, recommendations: List[TechniqueRecommendation],
                                growing_conditions: Optional[GrowingConditions]) -> Dict[str, Any]:
        """
        Generate comprehensive risk assessment and mitigation strategies.
        
        Args:
            recommendations: List of TechniqueRecommendation objects
            growing_conditions: Optional growing conditions
            
        Returns:
            Dictionary containing risk assessment and mitigation strategies
        """
        risk_assessment = {
            "overall_risk_level": "low",
            "technique_risks": {},
            "mitigation_strategies": [],
            "success_factors": [],
            "warning_signs": []
        }
        
        # Assess overall risk level based on confidence and success rates
        avg_confidence = sum(r.confidence for r in recommendations) / len(recommendations)
        avg_success_rate = sum(r.success_rate for r in recommendations) / len(recommendations)
        
        if avg_confidence < 0.4 or avg_success_rate < 0.5:
            risk_assessment["overall_risk_level"] = "high"
        elif avg_confidence < 0.6 or avg_success_rate < 0.7:
            risk_assessment["overall_risk_level"] = "moderate"
        
        # Assess risks for each technique
        for rec in recommendations:
            technique_name = self.technique_names[rec.technique]
            risks = self._assess_technique_risks(rec, growing_conditions)
            risk_assessment["technique_risks"][technique_name] = risks
        
        # Generate mitigation strategies
        risk_assessment["mitigation_strategies"] = self._generate_mitigation_strategies(
            recommendations, growing_conditions
        )
        
        # Generate success factors
        risk_assessment["success_factors"] = self._generate_success_factors(
            recommendations, growing_conditions
        )
        
        # Generate warning signs to watch for
        risk_assessment["warning_signs"] = self._generate_warning_signs(recommendations)
        
        return risk_assessment
    
    def _assess_technique_risks(self, recommendation: TechniqueRecommendation,
                              growing_conditions: Optional[GrowingConditions]) -> Dict[str, Any]:
        """Assess risks specific to a breeding technique."""
        risks = {
            "risk_level": "low",
            "specific_risks": [],
            "difficulty_factors": [],
            "resource_constraints": []
        }
        
        # Base risk assessment on confidence and success rate
        if recommendation.confidence < 0.4 or recommendation.success_rate < 0.5:
            risks["risk_level"] = "high"
        elif recommendation.confidence < 0.6 or recommendation.success_rate < 0.7:
            risks["risk_level"] = "moderate"
        
        # Technique-specific risks
        technique = recommendation.technique
        if technique == BreedingTechnique.CROSS_POLLINATION:
            risks["specific_risks"].extend([
                "Pollination timing is critical",
                "Weather can interfere with process",
                "Results vary between offspring"
            ])
            if growing_conditions and growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                risks["difficulty_factors"].append("Requires precise timing and technique")
        
        elif technique == BreedingTechnique.GRAFTING:
            risks["specific_risks"].extend([
                "Graft union may fail",
                "Requires compatible rootstock",
                "Technical skill needed"
            ])
            risks["difficulty_factors"].append("Most technically challenging method")
        
        elif technique == BreedingTechnique.CLONING:
            risks["specific_risks"].extend([
                "Cuttings may fail to root",
                "Disease can spread to all clones",
                "No genetic improvement"
            ])
        
        elif technique == BreedingTechnique.SELF_POLLINATION:
            risks["specific_risks"].extend([
                "May reinforce negative traits",
                "Reduces genetic diversity",
                "Inbreeding depression possible"
            ])
        
        # Resource constraint assessment
        if growing_conditions:
            if growing_conditions.available_time == TimeAvailability.LOW:
                if technique in [BreedingTechnique.CROSS_POLLINATION, BreedingTechnique.GRAFTING]:
                    risks["resource_constraints"].append("Requires significant time investment")
            
            if growing_conditions.space_available < 3.0:
                if technique == BreedingTechnique.CROSS_POLLINATION:
                    risks["resource_constraints"].append("Limited space for multiple parent plants")
        
        return risks
    
    def _generate_mitigation_strategies(self, recommendations: List[TechniqueRecommendation],
                                      growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate risk mitigation strategies."""
        strategies = []
        
        # General strategies
        strategies.extend([
            "🛡️ Start with small test batches before scaling up",
            "🛡️ Keep detailed records to learn from both successes and failures",
            "🛡️ Have backup plans ready if primary method doesn't work"
        ])
        
        # Experience-based strategies
        if growing_conditions:
            if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                strategies.extend([
                    "🛡️ Practice techniques on less valuable plants first",
                    "🛡️ Seek guidance from experienced growers or local gardening groups",
                    "🛡️ Focus on one technique at a time to build confidence"
                ])
            elif growing_conditions.experience_level == ExperienceLevel.ADVANCED:
                strategies.extend([
                    "🛡️ Document environmental conditions for future optimization",
                    "🛡️ Consider multiple breeding approaches simultaneously"
                ])
        
        # Technique-specific strategies
        techniques_present = [rec.technique for rec in recommendations]
        
        if BreedingTechnique.CROSS_POLLINATION in techniques_present:
            strategies.append("🛡️ For crosses: Use isolation bags and label everything clearly")
        
        if BreedingTechnique.GRAFTING in techniques_present:
            strategies.append("🛡️ For grafting: Ensure sterile tools and proper environmental conditions")
        
        if BreedingTechnique.CLONING in techniques_present:
            strategies.append("🛡️ For cloning: Take multiple cuttings to increase success odds")
        
        return strategies
    
    def _generate_success_factors(self, recommendations: List[TechniqueRecommendation],
                                growing_conditions: Optional[GrowingConditions]) -> List[str]:
        """Generate key success factors."""
        factors = []
        
        # Universal success factors
        factors.extend([
            "✅ Healthy parent plants are essential for all methods",
            "✅ Proper timing based on plant growth cycles",
            "✅ Consistent environmental conditions during critical periods"
        ])
        
        # Environment-specific factors
        if growing_conditions:
            if growing_conditions.environment == Environment.INDOOR:
                factors.append("✅ Maintain stable temperature and humidity indoors")
            elif growing_conditions.environment == Environment.OUTDOOR:
                factors.append("✅ Monitor weather patterns and protect from extremes")
            elif growing_conditions.environment == Environment.GREENHOUSE:
                factors.append("✅ Utilize controlled environment for optimal conditions")
        
        # Technique-specific factors
        techniques_present = [rec.technique for rec in recommendations]
        
        if BreedingTechnique.CROSS_POLLINATION in techniques_present:
            factors.append("✅ For crosses: Select parents with complementary strengths")
        
        if BreedingTechnique.GRAFTING in techniques_present:
            factors.append("✅ For grafting: Ensure cambium layer alignment and secure union")
        
        if BreedingTechnique.CLONING in techniques_present:
            factors.append("✅ For cloning: High humidity during rooting phase is critical")
        
        return factors
    
    def _generate_warning_signs(self, recommendations: List[TechniqueRecommendation]) -> List[str]:
        """Generate warning signs to watch for during breeding process."""
        warning_signs = []
        
        # General warning signs
        warning_signs.extend([
            "⚠️ Wilting or yellowing of parent plants",
            "⚠️ Signs of disease or pest infestation",
            "⚠️ Unusual growth patterns or stunted development"
        ])
        
        # Technique-specific warning signs
        techniques_present = [rec.technique for rec in recommendations]
        
        if BreedingTechnique.CROSS_POLLINATION in techniques_present:
            warning_signs.extend([
                "⚠️ Flowers dropping before seed formation",
                "⚠️ Poor pollen viability (dry, dusty appearance)"
            ])
        
        if BreedingTechnique.GRAFTING in techniques_present:
            warning_signs.extend([
                "⚠️ Graft union showing signs of separation or disease",
                "⚠️ Rootstock or scion showing incompatibility symptoms"
            ])
        
        if BreedingTechnique.CLONING in techniques_present:
            warning_signs.extend([
                "⚠️ Cuttings turning black or mushy at the base",
                "⚠️ Leaves dropping excessively from cuttings"
            ])
        
        return warning_signs
    
    def _create_decision_matrix(self, recommendations: List[TechniqueRecommendation],
                              growing_conditions: Optional[GrowingConditions]) -> Dict[str, Any]:
        """Create a decision matrix to help users choose between options."""
        matrix = {
            "criteria": ["Confidence", "Success Rate", "Time Required", "Difficulty", "Resource Needs"],
            "techniques": {},
            "recommendations": []
        }
        
        for rec in recommendations:
            technique_name = self.technique_names[rec.technique]
            
            # Score each criterion (1-5 scale)
            confidence_score = int(rec.confidence * 5) + 1
            success_score = int(rec.success_rate * 5) + 1
            
            # Time score (lower time = higher score)
            time_months = self._extract_time_estimate(rec.time_to_results)
            time_score = max(1, 6 - int(time_months / 2))
            
            # Difficulty score (technique-specific)
            difficulty_score = self._get_difficulty_score(rec.technique, growing_conditions)
            
            # Resource score (fewer resources = higher score)
            resource_score = max(1, 6 - len(rec.resources_needed))
            
            matrix["techniques"][technique_name] = {
                "Confidence": confidence_score,
                "Success Rate": success_score,
                "Time Required": time_score,
                "Difficulty": difficulty_score,
                "Resource Needs": resource_score,
                "Total Score": confidence_score + success_score + time_score + difficulty_score + resource_score
            }
        
        # Generate recommendations based on matrix
        sorted_by_score = sorted(
            matrix["techniques"].items(),
            key=lambda x: x[1]["Total Score"],
            reverse=True
        )
        
        matrix["recommendations"] = [
            f"Based on overall scoring, {name} ranks #{i+1} with {scores['Total Score']}/25 points"
            for i, (name, scores) in enumerate(sorted_by_score)
        ]
        
        return matrix
    
    def _extract_time_estimate(self, time_string: str) -> float:
        """Extract numeric time estimate from time string."""
        try:
            # Handle ranges like "3-4 months" or single values like "3.5 months"
            if "-" in time_string:
                parts = time_string.split("-")
                return float(parts[0])
            else:
                # Extract first number found
                import re
                numbers = re.findall(r'\d+\.?\d*', time_string)
                return float(numbers[0]) if numbers else 3.0
        except (ValueError, IndexError):
            return 3.0  # Default fallback
    
    def _get_difficulty_score(self, technique: BreedingTechnique,
                            growing_conditions: Optional[GrowingConditions]) -> int:
        """Get difficulty score for a technique (1=hardest, 5=easiest)."""
        base_scores = {
            BreedingTechnique.CLONING: 4,
            BreedingTechnique.SELF_POLLINATION: 5,
            BreedingTechnique.CROSS_POLLINATION: 3,
            BreedingTechnique.GRAFTING: 2
        }
        
        score = base_scores.get(technique, 3)
        
        # Adjust based on experience level
        if growing_conditions:
            if growing_conditions.experience_level == ExperienceLevel.BEGINNER:
                if technique in [BreedingTechnique.GRAFTING, BreedingTechnique.CROSS_POLLINATION]:
                    score = max(1, score - 1)
            elif growing_conditions.experience_level == ExperienceLevel.ADVANCED:
                score = min(5, score + 1)
        
        return score
    
    def _generate_package_summary(self, main_advice: BreedingAdvice, num_options: int) -> str:
        """Generate a summary of the comprehensive advice package."""
        primary_technique = self.technique_names[main_advice.primary_recommendation.technique]
        
        summary = f"Comprehensive breeding guidance package with {num_options} technique options. "
        summary += f"Primary recommendation: {primary_technique} "
        summary += f"(confidence: {main_advice.primary_recommendation.confidence:.0%}). "
        
        if main_advice.alternative_options:
            alt_names = [self.technique_names[alt.technique] for alt in main_advice.alternative_options[:2]]
            summary += f"Alternative options include: {', '.join(alt_names)}. "
        
        summary += "Package includes detailed risk assessment, step-by-step guides, and decision matrix."
        
        return summary
    
    def _generate_fallback_advice_package(self, yield_forecast: YieldForecast) -> Dict[str, Any]:
        """Generate fallback advice package when no recommendations are available."""
        fallback_advice = self._generate_fallback_advice(yield_forecast)
        
        return {
            "main_advice": fallback_advice,
            "pros_cons_comparison": {
                "Self-Breeding": {
                    "pros": ["Simple and reliable", "Preserves existing traits"],
                    "cons": ["No genetic improvement", "Limited options"],
                    "confidence": "50%",
                    "success_rate": "70%",
                    "time_estimate": "3-4 months"
                }
            },
            "risk_assessment": {
                "overall_risk_level": "low",
                "technique_risks": {
                    "Self-Breeding": {
                        "risk_level": "low",
                        "specific_risks": ["May reinforce existing weaknesses"],
                        "difficulty_factors": [],
                        "resource_constraints": []
                    }
                },
                "mitigation_strategies": ["🛡️ Monitor plant health carefully"],
                "success_factors": ["✅ Use healthy parent plants"],
                "warning_signs": ["⚠️ Signs of disease or stress"]
            },
            "step_by_step_guides": {
                "Self-Breeding": self.create_step_by_step_guide(fallback_advice.primary_recommendation)
            },
            "decision_matrix": {
                "criteria": ["Confidence", "Success Rate", "Time Required", "Difficulty", "Resource Needs"],
                "techniques": {
                    "Self-Breeding": {
                        "Confidence": 3,
                        "Success Rate": 4,
                        "Time Required": 4,
                        "Difficulty": 5,
                        "Resource Needs": 5,
                        "Total Score": 21
                    }
                },
                "recommendations": ["Self-Breeding is the only available option with 21/25 points"]
            },
            "summary": "Basic breeding guidance with self-pollination as the primary option."
        }