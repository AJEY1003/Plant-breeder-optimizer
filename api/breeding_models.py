"""
Core data models for the breeding recommendations system.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any
from enum import Enum
import json
import os
from pathlib import Path


class BreedingTechnique(Enum):
    """Enumeration of available breeding techniques."""
    CROSS_POLLINATION = "cross_pollination"
    SELF_POLLINATION = "self_pollination"
    GRAFTING = "grafting"
    CLONING = "cloning"


class Environment(Enum):
    """Growing environment types."""
    INDOOR = "indoor"
    OUTDOOR = "outdoor"
    GREENHOUSE = "greenhouse"


class ExperienceLevel(Enum):
    """User experience levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class TimeAvailability(Enum):
    """Time availability levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class TraitAnalysis:
    """Analysis results for trait predictions."""
    genotype: str
    normalized_traits: Dict[str, float]
    composite_score: float
    breeding_potential: float
    dominant_traits: List[str]
    improvement_areas: List[str]
    
    def __post_init__(self):
        """Validate trait analysis data."""
        if not isinstance(self.genotype, str) or not self.genotype.strip():
            raise ValueError("Genotype must be a non-empty string")
        if not isinstance(self.normalized_traits, dict):
            raise ValueError("Normalized traits must be a dictionary")
        if not isinstance(self.composite_score, (int, float)):
            raise ValueError("Composite score must be numeric")
        if not isinstance(self.breeding_potential, (int, float)):
            raise ValueError("Breeding potential must be numeric")


@dataclass
class GrowingConditions:
    """User's growing conditions and constraints."""
    environment: Environment
    climate_zone: str
    space_available: float  # square meters
    experience_level: ExperienceLevel
    available_time: TimeAvailability
    
    def __post_init__(self):
        """Validate growing conditions."""
        if not isinstance(self.environment, Environment):
            if isinstance(self.environment, str):
                self.environment = Environment(self.environment.lower())
            else:
                raise ValueError("Environment must be a valid Environment enum value")
        
        if not isinstance(self.experience_level, ExperienceLevel):
            if isinstance(self.experience_level, str):
                self.experience_level = ExperienceLevel(self.experience_level.lower())
            else:
                raise ValueError("Experience level must be a valid ExperienceLevel enum value")
        
        if not isinstance(self.available_time, TimeAvailability):
            if isinstance(self.available_time, str):
                self.available_time = TimeAvailability(self.available_time.lower())
            else:
                raise ValueError("Available time must be a valid TimeAvailability enum value")
        
        if not isinstance(self.space_available, (int, float)) or self.space_available <= 0:
            raise ValueError("Space available must be a positive number")
        
        if not isinstance(self.climate_zone, str) or not self.climate_zone.strip():
            raise ValueError("Climate zone must be a non-empty string")


@dataclass
class YieldForecast:
    """Yield and productivity forecasting results."""
    estimated_yield: float
    productivity_gain_percent: float
    harvest_time_months: Tuple[float, float]  # min, max
    confidence_interval: Tuple[float, float]
    assumptions: List[str]
    
    def __post_init__(self):
        """Validate yield forecast data."""
        if not isinstance(self.estimated_yield, (int, float)) or self.estimated_yield < 0:
            raise ValueError("Estimated yield must be a non-negative number")
        
        if not isinstance(self.productivity_gain_percent, (int, float)):
            raise ValueError("Productivity gain percent must be numeric")
        
        if (not isinstance(self.harvest_time_months, tuple) or 
            len(self.harvest_time_months) != 2 or
            not all(isinstance(x, (int, float)) for x in self.harvest_time_months) or
            self.harvest_time_months[0] > self.harvest_time_months[1]):
            raise ValueError("Harvest time months must be a tuple of (min, max) with min <= max")
        
        if (not isinstance(self.confidence_interval, tuple) or 
            len(self.confidence_interval) != 2 or
            not all(isinstance(x, (int, float)) for x in self.confidence_interval)):
            raise ValueError("Confidence interval must be a tuple of two numbers")


@dataclass
class TechniqueRecommendation:
    """Recommendation for a specific breeding technique."""
    technique: BreedingTechnique
    confidence: float
    reasoning: str
    steps: List[str]
    resources_needed: List[str]
    success_rate: float
    time_to_results: str
    
    def __post_init__(self):
        """Validate technique recommendation data."""
        if not isinstance(self.technique, BreedingTechnique):
            if isinstance(self.technique, str):
                self.technique = BreedingTechnique(self.technique.lower())
            else:
                raise ValueError("Technique must be a valid BreedingTechnique enum value")
        
        if not isinstance(self.confidence, (int, float)) or not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be a number between 0 and 1")
        
        if not isinstance(self.success_rate, (int, float)) or not 0 <= self.success_rate <= 1:
            raise ValueError("Success rate must be a number between 0 and 1")
        
        if not isinstance(self.reasoning, str) or not self.reasoning.strip():
            raise ValueError("Reasoning must be a non-empty string")
        
        if not isinstance(self.time_to_results, str) or not self.time_to_results.strip():
            raise ValueError("Time to results must be a non-empty string")


@dataclass
class BreedingAdvice:
    """Complete breeding advice package for the user."""
    primary_recommendation: TechniqueRecommendation
    alternative_options: List[TechniqueRecommendation]
    yield_forecast: YieldForecast
    user_friendly_summary: str
    detailed_steps: List[str]
    warnings_and_tips: List[str]
    
    def __post_init__(self):
        """Validate breeding advice data."""
        if not isinstance(self.primary_recommendation, TechniqueRecommendation):
            raise ValueError("Primary recommendation must be a TechniqueRecommendation")
        
        if not isinstance(self.alternative_options, list):
            raise ValueError("Alternative options must be a list")
        
        for option in self.alternative_options:
            if not isinstance(option, TechniqueRecommendation):
                raise ValueError("All alternative options must be TechniqueRecommendation instances")
        
        if not isinstance(self.yield_forecast, YieldForecast):
            raise ValueError("Yield forecast must be a YieldForecast instance")
        
        if not isinstance(self.user_friendly_summary, str) or not self.user_friendly_summary.strip():
            raise ValueError("User friendly summary must be a non-empty string")


@dataclass
class BreedingRecommendation:
    """Internal recommendation from rule engine."""
    technique: BreedingTechnique
    score: float
    rule_matches: List[str]
    confidence: float = 0.0
    
    def __post_init__(self):
        """Validate breeding recommendation data."""
        if not isinstance(self.technique, BreedingTechnique):
            if isinstance(self.technique, str):
                self.technique = BreedingTechnique(self.technique.lower())
            else:
                raise ValueError("Technique must be a valid BreedingTechnique enum value")
        
        if not isinstance(self.score, (int, float)):
            raise ValueError("Score must be numeric")
        
        if not isinstance(self.confidence, (int, float)) or not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be a number between 0 and 1")


@dataclass
class CrossPollinationAdvice:
    """Specific advice for cross-pollination breeding."""
    recommended_partners: List[str]
    partner_scores: Dict[str, float]
    genetic_diversity_benefits: List[str]
    expected_traits: Dict[str, float]
    
    def __post_init__(self):
        """Validate cross-pollination advice."""
        if not isinstance(self.recommended_partners, list):
            raise ValueError("Recommended partners must be a list")
        
        if not isinstance(self.partner_scores, dict):
            raise ValueError("Partner scores must be a dictionary")


@dataclass
class GraftingAdvice:
    """Specific advice for grafting breeding."""
    recommended_rootstocks: List[str]
    rootstock_benefits: Dict[str, List[str]]
    compatibility_scores: Dict[str, float]
    
    def __post_init__(self):
        """Validate grafting advice."""
        if not isinstance(self.recommended_rootstocks, list):
            raise ValueError("Recommended rootstocks must be a list")
        
        if not isinstance(self.rootstock_benefits, dict):
            raise ValueError("Rootstock benefits must be a dictionary")


@dataclass
class CloningAdvice:
    """Specific advice for cloning breeding."""
    preservation_reasons: List[str]
    cloning_methods: List[str]
    success_factors: List[str]
    
    def __post_init__(self):
        """Validate cloning advice."""
        if not isinstance(self.preservation_reasons, list):
            raise ValueError("Preservation reasons must be a list")
        
        if not isinstance(self.cloning_methods, list):
            raise ValueError("Cloning methods must be a list")


# Configuration data classes
@dataclass
class BreedingRuleConfig:
    """Configuration for breeding decision rules."""
    cross_pollination_rules: Dict[str, Any]
    self_pollination_rules: Dict[str, Any]
    grafting_rules: Dict[str, Any]
    cloning_rules: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BreedingRuleConfig':
        """Create from dictionary data."""
        return cls(
            cross_pollination_rules=data.get('cross_pollination_rules', {}),
            self_pollination_rules=data.get('self_pollination_rules', {}),
            grafting_rules=data.get('grafting_rules', {}),
            cloning_rules=data.get('cloning_rules', {})
        )


@dataclass
class GrowthModelConfig:
    """Configuration for growth and yield models."""
    base_growth_rates: Dict[str, float]
    environmental_modifiers: Dict[str, Dict[str, float]]
    technique_time_modifiers: Dict[str, float]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GrowthModelConfig':
        """Create from dictionary data."""
        return cls(
            base_growth_rates=data.get('base_growth_rates', {}),
            environmental_modifiers=data.get('environmental_modifiers', {}),
            technique_time_modifiers=data.get('technique_time_modifiers', {})
        )


@dataclass
class VarietyBaselineConfig:
    """Configuration for variety baseline data."""
    baseline_varieties: Dict[str, Dict[str, float]]
    productivity_standards: Dict[str, float]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VarietyBaselineConfig':
        """Create from dictionary data."""
        return cls(
            baseline_varieties=data.get('baseline_varieties', {}),
            productivity_standards=data.get('productivity_standards', {})
        )