"""
Trait Analysis Engine for the breeding recommendations system.

This module provides trait normalization, composite scoring, and trait categorization
functionality to support breeding technique recommendations.
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import statistics
import math
from breeding_models import TraitAnalysis
from breeding_exceptions import (
    InsufficientTraitDataError, 
    DataValidationError,
    ErrorRecoveryManager
)


class TraitAnalyzer:
    """
    Analyzes trait predictions to provide breeding-relevant metrics.
    
    This class processes raw trait predictions into normalized scores,
    calculates composite breeding potential, and identifies trait strengths
    and weaknesses for breeding recommendations.
    """
    
    def __init__(self, population_stats: Optional[Dict[str, Dict[str, float]]] = None):
        """
        Initialize the TraitAnalyzer.
        
        Args:
            population_stats: Dictionary containing population statistics for each trait.
                            Format: {trait_name: {"mean": float, "std": float, "min": float, "max": float}}
        """
        self.population_stats = population_stats or self._get_default_population_stats()
        
        # Trait weights for composite score calculation
        self.trait_weights = {
            "length": 0.25,
            "width": 0.25, 
            "root_fill": 0.20,
            "growth_rate": 0.30
        }
        
        # Thresholds for trait categorization
        self.strength_threshold = 0.75  # Z-score above which trait is considered strong
        self.weakness_threshold = -0.5  # Z-score below which trait needs improvement
        
    def _get_default_population_stats(self) -> Dict[str, Dict[str, float]]:
        """
        Provide default population statistics for trait normalization.
        
        These are placeholder values that should be replaced with actual
        population statistics from training data.
        """
        return {
            "length": {"mean": 5.0, "std": 1.2, "min": 2.0, "max": 8.5},
            "width": {"mean": 3.5, "std": 0.8, "min": 1.5, "max": 6.0},
            "root_fill": {"mean": 0.0, "std": 1.0, "min": -3.0, "max": 3.0},
            "growth_rate": {"mean": 1.0, "std": 0.3, "min": 0.3, "max": 2.0}
        }
    
    def normalize_trait(self, trait_name: str, raw_value: float) -> float:
        """
        Normalize a single trait value using population statistics.
        
        Args:
            trait_name: Name of the trait to normalize
            raw_value: Raw trait prediction value
            
        Returns:
            Normalized z-score for the trait
            
        Raises:
            ValueError: If trait_name is not in population_stats
        """
        if trait_name not in self.population_stats:
            raise ValueError(f"Unknown trait: {trait_name}")
        
        stats = self.population_stats[trait_name]
        
        # Handle edge case where std is 0
        if stats["std"] == 0:
            return 0.0
        
        # Calculate z-score
        z_score = (raw_value - stats["mean"]) / stats["std"]
        
        # Clamp extreme values to reasonable range
        return max(-4.0, min(4.0, z_score))
    
    def normalize_traits(self, raw_predictions: Dict[str, float]) -> Dict[str, float]:
        """
        Normalize multiple trait predictions.
        
        Args:
            raw_predictions: Dictionary of trait names to raw prediction values
            
        Returns:
            Dictionary of trait names to normalized z-scores
        """
        normalized = {}
        
        for trait_name, raw_value in raw_predictions.items():
            try:
                normalized[trait_name] = self.normalize_trait(trait_name, raw_value)
            except ValueError:
                # Skip unknown traits
                continue
                
        return normalized
    
    def calculate_composite_score(self, normalized_traits: Dict[str, float]) -> float:
        """
        Calculate a composite breeding score from normalized traits.
        
        The composite score represents overall breeding potential by combining
        multiple traits with appropriate weights.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Weighted composite score (higher is better)
        """
        if not normalized_traits:
            return 0.0
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for trait_name, z_score in normalized_traits.items():
            if trait_name in self.trait_weights:
                weight = self.trait_weights[trait_name]
                weighted_sum += z_score * weight
                total_weight += weight
        
        # If no known traits, use equal weighting
        if total_weight == 0:
            return statistics.mean(normalized_traits.values())
        
        return weighted_sum / total_weight
    
    def calculate_breeding_potential(self, normalized_traits: Dict[str, float]) -> float:
        """
        Calculate breeding potential score (0-1 scale).
        
        This converts the composite z-score to a 0-1 probability-like scale
        representing the likelihood of successful breeding outcomes.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Breeding potential score between 0 and 1
        """
        composite_score = self.calculate_composite_score(normalized_traits)
        
        # Convert z-score to probability using sigmoid-like function
        # This maps z-scores to 0-1 range with z=0 -> 0.5, z=2 -> ~0.88, z=-2 -> ~0.12
        breeding_potential = 1.0 / (1.0 + math.exp(-composite_score))
        
        return breeding_potential
    
    def identify_dominant_traits(self, normalized_traits: Dict[str, float]) -> List[str]:
        """
        Identify traits that are significantly above average (strengths).
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            List of trait names that are considered strengths
        """
        dominant_traits = []
        
        for trait_name, z_score in normalized_traits.items():
            if z_score >= self.strength_threshold:
                dominant_traits.append(trait_name)
        
        # Sort by z-score (strongest first)
        dominant_traits.sort(key=lambda t: normalized_traits[t], reverse=True)
        
        return dominant_traits
    
    def identify_improvement_areas(self, normalized_traits: Dict[str, float]) -> List[str]:
        """
        Identify traits that need improvement (weaknesses).
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            List of trait names that need improvement
        """
        improvement_areas = []
        
        for trait_name, z_score in normalized_traits.items():
            if z_score <= self.weakness_threshold:
                improvement_areas.append(trait_name)
        
        # Sort by z-score (weakest first)
        improvement_areas.sort(key=lambda t: normalized_traits[t])
        
        return improvement_areas
    
    def analyze_traits(self, genotype: str, raw_predictions: Dict[str, float]) -> TraitAnalysis:
        """
        Perform complete trait analysis for a genotype with error handling.
        
        This is the main entry point that combines all analysis functions
        to produce a comprehensive TraitAnalysis object. Includes graceful
        degradation for insufficient or invalid data.
        
        Args:
            genotype: Genotype identifier
            raw_predictions: Dictionary of trait names to raw prediction values
            
        Returns:
            TraitAnalysis object containing all analysis results
            
        Raises:
            InsufficientTraitDataError: When trait data is insufficient for analysis
            DataValidationError: When input data is invalid
        """
        # Validate genotype
        if not isinstance(genotype, str) or not genotype.strip():
            raise DataValidationError(
                field_name="genotype",
                expected_type="non-empty string",
                actual_value=genotype,
                message="Genotype must be a non-empty string"
            )
        
        # Validate and recover trait data
        try:
            cleaned_traits = ErrorRecoveryManager.validate_and_recover_trait_data(raw_predictions)
        except InsufficientTraitDataError as e:
            # Re-raise with additional context
            raise InsufficientTraitDataError(
                missing_traits=e.missing_traits,
                available_traits=e.available_traits,
                minimum_required=1,  # Minimum for basic analysis
                message=f"Cannot analyze traits for genotype {genotype}: {e.message}"
            )
        
        # Check if we have enough traits for meaningful analysis
        if len(cleaned_traits) < 2:
            # Use fallback analysis for very limited data
            fallback_data = ErrorRecoveryManager.get_fallback_trait_analysis(genotype, cleaned_traits)
            
            return TraitAnalysis(
                genotype=fallback_data["genotype"],
                normalized_traits=fallback_data["normalized_traits"],
                composite_score=fallback_data["composite_score"],
                breeding_potential=fallback_data["breeding_potential"],
                dominant_traits=fallback_data["dominant_traits"],
                improvement_areas=fallback_data["improvement_areas"]
            )
        
        try:
            # Normalize traits
            normalized_traits = self.normalize_traits(cleaned_traits)
            
            # Calculate scores
            composite_score = self.calculate_composite_score(normalized_traits)
            breeding_potential = self.calculate_breeding_potential(normalized_traits)
            
            # Identify strengths and weaknesses
            dominant_traits = self.identify_dominant_traits(normalized_traits)
            improvement_areas = self.identify_improvement_areas(normalized_traits)
            
            return TraitAnalysis(
                genotype=genotype,
                normalized_traits=normalized_traits,
                composite_score=composite_score,
                breeding_potential=breeding_potential,
                dominant_traits=dominant_traits,
                improvement_areas=improvement_areas
            )
            
        except Exception as e:
            # Fallback to conservative analysis if calculations fail
            fallback_data = ErrorRecoveryManager.get_fallback_trait_analysis(genotype, cleaned_traits)
            
            return TraitAnalysis(
                genotype=fallback_data["genotype"],
                normalized_traits=fallback_data["normalized_traits"],
                composite_score=fallback_data["composite_score"],
                breeding_potential=fallback_data["breeding_potential"],
                dominant_traits=fallback_data["dominant_traits"],
                improvement_areas=fallback_data["improvement_areas"]
            )
    
    def update_population_stats(self, new_stats: Dict[str, Dict[str, float]]) -> None:
        """
        Update population statistics for trait normalization.
        
        Args:
            new_stats: New population statistics in the same format as __init__
        """
        self.population_stats.update(new_stats)
    
    def get_trait_percentile(self, trait_name: str, raw_value: float) -> float:
        """
        Calculate the percentile rank of a trait value in the population.
        
        Args:
            trait_name: Name of the trait
            raw_value: Raw trait value
            
        Returns:
            Percentile rank (0-100)
            
        Raises:
            ValueError: If trait_name is not in population_stats
        """
        if trait_name not in self.population_stats:
            raise ValueError(f"Unknown trait: {trait_name}")
        
        z_score = self.normalize_trait(trait_name, raw_value)
        
        # Convert z-score to percentile using normal distribution approximation
        # This is a simplified calculation - could use scipy.stats.norm.cdf for precision
        percentile = 50 + 34.13 * z_score  # Approximate for z-scores within [-2, 2]
        
        return max(0, min(100, percentile))
    
    def detect_trait_patterns(self, normalized_traits: Dict[str, float]) -> Dict[str, Any]:
        """
        Detect advanced trait patterns and relationships.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Dictionary containing detected patterns and insights
        """
        patterns = {
            "balanced_profile": False,
            "specialist_profile": False,
            "high_variance_traits": [],
            "correlated_strengths": [],
            "trait_stability": 0.0
        }
        
        if not normalized_traits:
            return patterns
        
        trait_values = list(normalized_traits.values())
        
        # Calculate trait variance to detect balanced vs specialist profiles
        trait_variance = statistics.variance(trait_values) if len(trait_values) > 1 else 0.0
        patterns["trait_stability"] = 1.0 / (1.0 + trait_variance)  # Higher stability = lower variance
        
        # Balanced profile: low variance, all traits near average
        if trait_variance < 0.5 and all(abs(z) < 1.0 for z in trait_values):
            patterns["balanced_profile"] = True
        
        # Specialist profile: high variance, some very strong traits
        if trait_variance > 1.0 and any(z > 1.5 for z in trait_values):
            patterns["specialist_profile"] = True
        
        # Identify high variance traits (outliers)
        mean_z = statistics.mean(trait_values)
        for trait, z_score in normalized_traits.items():
            if abs(z_score - mean_z) > 1.5:
                patterns["high_variance_traits"].append(trait)
        
        # Detect correlated strengths (traits that are both strong)
        strong_traits = [trait for trait, z in normalized_traits.items() 
                        if z >= self.strength_threshold]
        if len(strong_traits) >= 2:
            patterns["correlated_strengths"] = strong_traits
        
        return patterns
    
    def categorize_trait_importance(self, normalized_traits: Dict[str, float]) -> Dict[str, str]:
        """
        Categorize traits by their breeding importance and performance level.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Dictionary mapping trait names to importance categories
        """
        categories = {}
        
        for trait_name, z_score in normalized_traits.items():
            # Get trait weight for importance assessment
            weight = self.trait_weights.get(trait_name, 0.1)  # Default low weight for unknown traits
            
            # Determine performance level
            if z_score >= self.strength_threshold:
                performance = "excellent"
            elif z_score >= 0.25:
                performance = "good"
            elif z_score >= self.weakness_threshold:
                performance = "average"
            else:
                performance = "poor"
            
            # Determine importance level based on weight
            if weight >= 0.25:
                importance = "critical"
            elif weight >= 0.15:
                importance = "important"
            else:
                importance = "minor"
            
            # Combine performance and importance
            categories[trait_name] = f"{performance}_{importance}"
        
        return categories
    
    def identify_breeding_priorities(self, normalized_traits: Dict[str, float]) -> Dict[str, List[str]]:
        """
        Identify breeding priorities based on trait performance and importance.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Dictionary with prioritized lists of traits for different breeding goals
        """
        priorities = {
            "preserve": [],      # Strong traits to preserve
            "improve": [],       # Weak traits that need improvement
            "enhance": [],       # Good traits that could be enhanced
            "monitor": []        # Average traits to monitor
        }
        
        trait_categories = self.categorize_trait_importance(normalized_traits)
        
        for trait_name, z_score in normalized_traits.items():
            category = trait_categories[trait_name]
            weight = self.trait_weights.get(trait_name, 0.1)
            
            # Prioritize based on performance and importance
            if "excellent" in category:
                priorities["preserve"].append(trait_name)
            elif "poor" in category and ("critical" in category or "important" in category):
                priorities["improve"].append(trait_name)
            elif "good" in category and weight >= 0.15:
                priorities["enhance"].append(trait_name)
            else:
                priorities["monitor"].append(trait_name)
        
        # Sort each priority list by trait weight (most important first)
        for priority_type in priorities:
            priorities[priority_type].sort(
                key=lambda t: self.trait_weights.get(t, 0.1), 
                reverse=True
            )
        
        return priorities
    
    def calculate_trait_complementarity(self, traits1: Dict[str, float], 
                                      traits2: Dict[str, float]) -> float:
        """
        Calculate how complementary two sets of traits are for breeding.
        
        Args:
            traits1: Normalized traits for first genotype
            traits2: Normalized traits for second genotype
            
        Returns:
            Complementarity score (0-1, higher is more complementary)
        """
        if not traits1 or not traits2:
            return 0.0
        
        complementarity_score = 0.0
        total_weight = 0.0
        
        # Check each trait for complementarity
        for trait in traits1:
            if trait in traits2:
                z1, z2 = traits1[trait], traits2[trait]
                weight = self.trait_weights.get(trait, 0.1)
                
                # Calculate complementarity for this trait
                trait_complementarity = 0.0
                
                # Strong complementarity: one strong, one weak
                if (z1 >= self.strength_threshold and z2 <= self.weakness_threshold) or \
                   (z2 >= self.strength_threshold and z1 <= self.weakness_threshold):
                    trait_complementarity = 1.0
                
                # Moderate complementarity: different performance levels
                elif abs(z1 - z2) > 1.0:
                    trait_complementarity = 0.6
                
                # Weak complementarity: both average but different
                elif abs(z1 - z2) > 0.5:
                    trait_complementarity = 0.3
                
                # No complementarity: similar performance
                else:
                    trait_complementarity = 0.0
                
                complementarity_score += trait_complementarity * weight
                total_weight += weight
        
        return complementarity_score / total_weight if total_weight > 0 else 0.0
    
    def analyze_genetic_diversity_potential(self, normalized_traits: Dict[str, float]) -> Dict[str, Any]:
        """
        Analyze the genetic diversity potential of a genotype for breeding.
        
        Args:
            normalized_traits: Dictionary of normalized trait z-scores
            
        Returns:
            Dictionary containing diversity analysis results
        """
        diversity_analysis = {
            "diversity_score": 0.0,
            "unique_strengths": [],
            "breeding_versatility": 0.0,
            "outcrossing_potential": 0.0,
            "inbreeding_risk": 0.0
        }
        
        if not normalized_traits:
            return diversity_analysis
        
        trait_values = list(normalized_traits.values())
        
        # Calculate diversity score based on trait variance
        trait_variance = statistics.variance(trait_values) if len(trait_values) > 1 else 0.0
        diversity_analysis["diversity_score"] = min(1.0, trait_variance / 2.0)
        
        # Identify unique strengths (very high z-scores)
        for trait, z_score in normalized_traits.items():
            if z_score >= 2.0:  # Very strong trait
                diversity_analysis["unique_strengths"].append(trait)
        
        # Calculate breeding versatility (ability to contribute to various crosses)
        strong_traits = len([z for z in trait_values if z >= self.strength_threshold])
        total_traits = len(trait_values)
        diversity_analysis["breeding_versatility"] = strong_traits / total_traits if total_traits > 0 else 0.0
        
        # Calculate outcrossing potential (benefit from crossing with others)
        weak_traits = len([z for z in trait_values if z <= self.weakness_threshold])
        diversity_analysis["outcrossing_potential"] = weak_traits / total_traits if total_traits > 0 else 0.0
        
        # Calculate inbreeding risk (risk of losing diversity through self-pollination)
        extreme_traits = len([z for z in trait_values if abs(z) >= 1.5])
        diversity_analysis["inbreeding_risk"] = extreme_traits / total_traits if total_traits > 0 else 0.0
        
        return diversity_analysis
    
    def compare_genotypes(self, genotype1_analysis: TraitAnalysis, 
                         genotype2_analysis: TraitAnalysis) -> Dict[str, Any]:
        """
        Compare two genotype analyses to identify complementary traits.
        
        Args:
            genotype1_analysis: TraitAnalysis for first genotype
            genotype2_analysis: TraitAnalysis for second genotype
            
        Returns:
            Dictionary containing comparison results and complementarity scores
        """
        comparison = {
            "genotype1": genotype1_analysis.genotype,
            "genotype2": genotype2_analysis.genotype,
            "complementary_traits": [],
            "shared_strengths": [],
            "combined_potential": 0.0,
            "complementarity_score": 0.0,
            "breeding_synergy": 0.0
        }
        
        # Calculate trait complementarity
        complementarity = self.calculate_trait_complementarity(
            genotype1_analysis.normalized_traits,
            genotype2_analysis.normalized_traits
        )
        comparison["complementarity_score"] = complementarity
        
        # Find complementary traits (one strong, other weak)
        for trait in genotype1_analysis.normalized_traits:
            if trait in genotype2_analysis.normalized_traits:
                z1 = genotype1_analysis.normalized_traits[trait]
                z2 = genotype2_analysis.normalized_traits[trait]
                
                # Check for complementarity
                if (z1 >= self.strength_threshold and z2 <= self.weakness_threshold) or \
                   (z2 >= self.strength_threshold and z1 <= self.weakness_threshold):
                    comparison["complementary_traits"].append(trait)
                
                # Check for shared strengths
                if z1 >= self.strength_threshold and z2 >= self.strength_threshold:
                    comparison["shared_strengths"].append(trait)
        
        # Calculate combined breeding potential
        avg_potential = (genotype1_analysis.breeding_potential + 
                        genotype2_analysis.breeding_potential) / 2
        
        # Bonus for complementary traits
        complementarity_bonus = len(comparison["complementary_traits"]) * 0.1
        
        comparison["combined_potential"] = min(1.0, avg_potential + complementarity_bonus)
        
        # Calculate breeding synergy (how well they work together)
        synergy = (complementarity * 0.6 + 
                  avg_potential * 0.3 + 
                  len(comparison["shared_strengths"]) * 0.1)
        comparison["breeding_synergy"] = min(1.0, synergy)
        
        return comparison