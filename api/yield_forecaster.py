"""
Yield Forecasting Engine for the breeding recommendations system.

This module provides yield estimation, productivity gain calculations, and harvest time
predictions based on trait analysis and growing conditions.
"""
import math
from typing import Dict, List, Tuple, Optional, Any
import json
from pathlib import Path
from breeding_models import (
    TraitAnalysis, GrowingConditions, YieldForecast, BreedingTechnique,
    GrowthModelConfig, VarietyBaselineConfig, Environment, ExperienceLevel, TimeAvailability
)
from breeding_exceptions import (
    ForecastingError,
    InvalidGrowingConditionsError,
    RuleConfigurationError,
    ErrorRecoveryManager
)


class YieldForecaster:
    """
    Forecasts yield and productivity based on trait predictions and growing conditions.
    
    This class implements yield estimation algorithms using length × width × growth rate
    calculations, productivity gain comparisons against baseline varieties, and harvest
    time predictions with environmental adjustments.
    """
    
    def __init__(self, config_dir: str = "api/config"):
        """
        Initialize the YieldForecaster with configuration data.
        
        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = Path(config_dir)
        self.growth_config = self._load_growth_config()
        self.baseline_config = self._load_baseline_config()
        
        # Base harvest time in months for different techniques
        self.base_harvest_times = {
            BreedingTechnique.CROSS_POLLINATION: (3.0, 4.5),
            BreedingTechnique.SELF_POLLINATION: (2.5, 3.5),
            BreedingTechnique.GRAFTING: (4.0, 6.0),
            BreedingTechnique.CLONING: (1.5, 2.5)
        }
        
    def _load_growth_config(self) -> GrowthModelConfig:
        """Load growth model configuration from JSON file."""
        config_path = self.config_dir / "growth_models.json"
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
            return GrowthModelConfig.from_dict(data)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            # Return default configuration if file not found or invalid
            return GrowthModelConfig(
                base_growth_rates={
                    "length_factor": 1.2,
                    "width_factor": 1.0,
                    "composite_factor": 1.1
                },
                environmental_modifiers={
                    "indoor": {"growth_rate_modifier": 0.9, "harvest_time_modifier": 1.1},
                    "outdoor": {"growth_rate_modifier": 1.0, "harvest_time_modifier": 1.0},
                    "greenhouse": {"growth_rate_modifier": 1.2, "harvest_time_modifier": 0.9}
                },
                technique_time_modifiers={
                    "cross_pollination": 1.5,
                    "self_pollination": 1.0,
                    "grafting": 1.3,
                    "cloning": 0.8
                }
            )
    
    def _load_baseline_config(self) -> VarietyBaselineConfig:
        """Load variety baseline configuration from JSON file."""
        config_path = self.config_dir / "variety_baselines.json"
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
            return VarietyBaselineConfig.from_dict(data)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            # Return default configuration if file not found or invalid
            return VarietyBaselineConfig(
                baseline_varieties={
                    "standard_variety_1": {
                        "length": 5.0,
                        "width": 3.0,
                        "root_fill": 2.5,
                        "productivity": 100.0
                    }
                },
                productivity_standards={
                    "excellent": 120.0,
                    "good": 110.0,
                    "average": 100.0,
                    "below_average": 90.0
                }
            )
    
    def forecast_yield(self, traits: TraitAnalysis, conditions: GrowingConditions, 
                      breeding_technique: Optional[BreedingTechnique] = None) -> YieldForecast:
        """
        Generate comprehensive yield forecast based on traits and conditions with error handling.
        
        Args:
            traits: Analyzed trait data for the genotype
            conditions: Growing conditions and constraints
            breeding_technique: Optional breeding technique for time adjustments
            
        Returns:
            YieldForecast with estimated yield, productivity gain, and timing
            
        Raises:
            ForecastingError: When yield calculations fail
            InvalidGrowingConditionsError: When growing conditions are invalid
        """
        # Validate inputs
        if not isinstance(traits, TraitAnalysis):
            raise ForecastingError(
                calculation_step="input_validation",
                input_values={"traits_type": type(traits).__name__},
                message="Traits must be a TraitAnalysis object"
            )
        
        if not isinstance(conditions, GrowingConditions):
            raise InvalidGrowingConditionsError(
                message="Conditions must be a GrowingConditions object"
            )
        
        try:
            # Calculate base yield using length × width × growth rate
            estimated_yield = self._calculate_base_yield(traits, conditions)
            
            # Calculate productivity gain against baseline
            productivity_gain = self._calculate_productivity_gain(traits, estimated_yield)
            
            # Estimate harvest time with technique and environmental adjustments
            harvest_time = self._estimate_harvest_time(
                breeding_technique or BreedingTechnique.SELF_POLLINATION,
                traits,
                conditions
            )
            
            # Calculate confidence interval based on data quality and conditions
            confidence_interval = self._calculate_confidence_interval(
                estimated_yield, traits, conditions
            )
            
            # Generate assumptions list
            assumptions = self._generate_assumptions(traits, conditions, breeding_technique)
            
            return YieldForecast(
                estimated_yield=estimated_yield,
                productivity_gain_percent=productivity_gain,
                harvest_time_months=harvest_time,
                confidence_interval=confidence_interval,
                assumptions=assumptions
            )
            
        except Exception as e:
            if isinstance(e, (ForecastingError, InvalidGrowingConditionsError)):
                raise  # Re-raise our custom exceptions
            
            # Convert unexpected errors to ForecastingError
            raise ForecastingError(
                calculation_step="yield_forecast",
                input_values={
                    "genotype": traits.genotype,
                    "trait_count": len(traits.normalized_traits),
                    "environment": conditions.environment.value
                },
                message=f"Yield forecasting failed: {str(e)}"
            )
    
    def _calculate_base_yield(self, traits: TraitAnalysis, conditions: GrowingConditions) -> float:
        """
        Calculate base yield using length × width × growth rate formula with error handling.
        
        Args:
            traits: Trait analysis data
            conditions: Growing conditions
            
        Returns:
            Estimated yield value
            
        Raises:
            ForecastingError: When yield calculation fails
        """
        try:
            # Extract trait values, converting normalized z-scores to positive values
            # Normalized traits are z-scores, so we need to convert them to positive values
            length_z = traits.normalized_traits.get('length', 0.0)
            width_z = traits.normalized_traits.get('width', 0.0)
            root_fill_z = traits.normalized_traits.get('root_fill', 0.0)
            
            # Validate trait values are reasonable
            for trait_name, z_score in [('length', length_z), ('width', width_z), ('root_fill', root_fill_z)]:
                if not isinstance(z_score, (int, float)) or abs(z_score) > 10:
                    raise ForecastingError(
                        calculation_step="trait_validation",
                        input_values={trait_name: z_score},
                        message=f"Invalid {trait_name} z-score: {z_score}"
                    )
            
            # Convert z-scores to positive multipliers (z-score of 0 = 1.0, positive z-scores > 1.0)
            length = max(0.1, 1.0 + (length_z * 0.2))  # Each std dev adds 20% to base
            width = max(0.1, 1.0 + (width_z * 0.2))    # Each std dev adds 20% to base
            root_fill = root_fill_z  # Keep as z-score for bonus calculation
            
            # Apply growth rate factors from configuration
            length_factor = self.growth_config.base_growth_rates.get('length_factor', 1.2)
            width_factor = self.growth_config.base_growth_rates.get('width_factor', 1.0)
            composite_factor = self.growth_config.base_growth_rates.get('composite_factor', 1.1)
            
            # Validate configuration factors
            for factor_name, factor_value in [('length_factor', length_factor), 
                                            ('width_factor', width_factor), 
                                            ('composite_factor', composite_factor)]:
                if not isinstance(factor_value, (int, float)) or factor_value <= 0:
                    raise ForecastingError(
                        calculation_step="config_validation",
                        input_values={factor_name: factor_value},
                        message=f"Invalid growth factor {factor_name}: {factor_value}"
                    )
            
            # Base yield calculation: length × width × composite growth rate
            base_yield = (length * length_factor) * (width * width_factor) * composite_factor
            
            # Apply environmental modifier
            env_modifier = self._get_environmental_modifier(conditions)
            if not isinstance(env_modifier, (int, float)) or env_modifier <= 0:
                raise ForecastingError(
                    calculation_step="environmental_modifier",
                    input_values={"env_modifier": env_modifier},
                    message=f"Invalid environmental modifier: {env_modifier}"
                )
            
            adjusted_yield = base_yield * env_modifier
            
            # Apply root fill bonus (better root systems increase yield)
            root_bonus = 1.0 + (root_fill * 0.1)  # 10% bonus per unit of root fill
            final_yield = adjusted_yield * root_bonus
            
            # Validate final result
            if not isinstance(final_yield, (int, float)) or final_yield < 0:
                raise ForecastingError(
                    calculation_step="final_validation",
                    input_values={"final_yield": final_yield},
                    message=f"Invalid final yield calculation: {final_yield}"
                )
            
            return max(0.0, final_yield)  # Ensure non-negative yield
            
        except ForecastingError:
            raise  # Re-raise our custom exceptions
        except Exception as e:
            raise ForecastingError(
                calculation_step="base_yield_calculation",
                input_values={
                    "length_z": length_z,
                    "width_z": width_z,
                    "root_fill_z": root_fill_z
                },
                message=f"Base yield calculation failed: {str(e)}"
            )
    
    def _calculate_productivity_gain(self, traits: TraitAnalysis, estimated_yield: float) -> float:
        """
        Calculate productivity gain percentage against baseline varieties.
        
        Args:
            traits: Trait analysis data
            estimated_yield: Calculated yield estimate
            
        Returns:
            Productivity gain as percentage
        """
        # Calculate baseline yield using same method but with average traits (z-score = 0)
        baseline_traits = {
            'length': 0.0,  # Average z-score
            'width': 0.0,   # Average z-score
            'root_fill': 0.0  # Average z-score
        }
        
        # Convert z-scores to positive multipliers for baseline
        baseline_length = 1.0  # z-score of 0 = 1.0
        baseline_width = 1.0   # z-score of 0 = 1.0
        baseline_root_fill = 0.0  # z-score of 0
        
        # Apply same growth rate factors
        length_factor = self.growth_config.base_growth_rates.get('length_factor', 1.2)
        width_factor = self.growth_config.base_growth_rates.get('width_factor', 1.0)
        composite_factor = self.growth_config.base_growth_rates.get('composite_factor', 1.1)
        
        # Calculate baseline yield using same formula
        baseline_yield = (baseline_length * length_factor) * (baseline_width * width_factor) * composite_factor
        baseline_yield = baseline_yield * 1.0  # No root bonus for average
        
        # Calculate percentage gain
        if baseline_yield > 0:
            productivity_gain = ((estimated_yield - baseline_yield) / baseline_yield) * 100
        else:
            productivity_gain = 0.0
        
        return productivity_gain
    
    def _estimate_harvest_time(self, breeding_technique: BreedingTechnique, 
                              traits: TraitAnalysis, conditions: GrowingConditions) -> Tuple[float, float]:
        """
        Estimate harvest time with comprehensive technique and environmental adjustments.
        
        Args:
            breeding_technique: Selected breeding technique
            traits: Trait analysis data
            conditions: Growing conditions
            
        Returns:
            Tuple of (min_months, max_months) for harvest time
        """
        # Get base time for technique
        base_min, base_max = self.base_harvest_times.get(
            breeding_technique, (2.5, 3.5)
        )
        
        # Apply technique time modifier
        technique_key = breeding_technique.value
        technique_modifier = self.growth_config.technique_time_modifiers.get(
            technique_key, 1.0
        )
        
        # Apply environmental time modifier
        env_key = conditions.environment.value
        env_modifier = self.growth_config.environmental_modifiers.get(
            env_key, {}
        ).get('harvest_time_modifier', 1.0)
        
        # Apply climate zone time adjustments
        climate_time_modifier = self._get_climate_time_modifier(conditions.climate_zone)
        
        # Apply space constraint time adjustments
        space_time_modifier = self._get_space_time_modifier(conditions.space_available)
        
        # Apply experience level time adjustments
        experience_time_modifier = self._get_experience_time_modifier(conditions.experience_level)
        
        # Apply trait-based adjustments (faster growth for better traits)
        trait_modifier = 1.0 - (traits.composite_score * 0.1)  # Up to 10% faster
        trait_modifier = max(0.8, min(1.2, trait_modifier))  # Clamp between 80%-120%
        
        # Calculate final time range with all modifiers
        total_modifier = (technique_modifier * env_modifier * climate_time_modifier * 
                         space_time_modifier * experience_time_modifier * trait_modifier)
        
        final_min = base_min * total_modifier
        final_max = base_max * total_modifier
        
        return (max(0.5, final_min), max(1.0, final_max))  # Minimum reasonable times
    
    def _get_climate_time_modifier(self, climate_zone: str) -> float:
        """
        Calculate climate zone modifier for harvest timing.
        
        Args:
            climate_zone: Climate zone description
            
        Returns:
            Climate time modifier factor
        """
        climate_time_modifiers = {
            "tropical": 0.8,      # Faster growth in tropical climates
            "subtropical": 0.9,   # Slightly faster growth
            "temperate": 1.0,     # Baseline timing
            "mediterranean": 0.95, # Slightly faster due to good conditions
            "continental": 1.1,   # Slower due to seasonal variations
            "arid": 1.2,          # Slower growth in dry conditions
            "semi-arid": 1.15,    # Moderately slower
            "humid": 0.95,        # Slightly faster with good moisture
            "dry": 1.1,           # Slower in dry conditions
            "cold": 1.3,          # Much slower in cold climates
            "warm": 0.9           # Faster in warm conditions
        }
        
        # Check for partial matches in climate zone description
        climate_lower = climate_zone.lower()
        for zone, modifier in climate_time_modifiers.items():
            if zone in climate_lower:
                return modifier
        
        # Default to temperate timing if no match found
        return 1.0
    
    def _get_space_time_modifier(self, space_available: float) -> float:
        """
        Calculate space constraint modifier for harvest timing.
        
        Args:
            space_available: Available space in square meters
            
        Returns:
            Space time modifier factor
        """
        if space_available < 0.5:  # Very cramped - slower development
            return 1.2
        elif space_available < 1.0:  # Small space - slightly slower
            return 1.1
        elif space_available > 20.0:  # Very large space - optimal conditions
            return 0.9
        elif space_available > 10.0:  # Large space - good conditions
            return 0.95
        else:  # Adequate space
            return 1.0
    
    def _get_experience_time_modifier(self, experience_level: ExperienceLevel) -> float:
        """
        Calculate experience level modifier for harvest timing.
        
        Args:
            experience_level: User's experience level
            
        Returns:
            Experience time modifier factor
        """
        experience_time_modifiers = {
            ExperienceLevel.BEGINNER: 1.15,     # Slower due to learning curve
            ExperienceLevel.INTERMEDIATE: 1.0,   # Baseline timing
            ExperienceLevel.ADVANCED: 0.95      # Slightly faster due to expertise
        }
        
        return experience_time_modifiers.get(experience_level, 1.0)
    
    def _get_environmental_modifier(self, conditions: GrowingConditions) -> float:
        """
        Get comprehensive environmental growth rate modifier based on conditions.
        
        Args:
            conditions: Growing conditions
            
        Returns:
            Environmental modifier factor
        """
        env_key = conditions.environment.value
        base_modifier = self.growth_config.environmental_modifiers.get(
            env_key, {}
        ).get('growth_rate_modifier', 1.0)
        
        # Apply space constraint modifier
        space_modifier = self._get_space_modifier(conditions.space_available)
        
        # Apply climate zone modifier
        climate_modifier = self._get_climate_modifier(conditions.climate_zone)
        
        # Apply experience level modifier
        experience_modifier = self._get_experience_modifier(conditions.experience_level)
        
        # Apply time availability modifier
        time_modifier = self._get_time_availability_modifier(conditions.available_time)
        
        return base_modifier * space_modifier * climate_modifier * experience_modifier * time_modifier
    
    def _get_space_modifier(self, space_available: float) -> float:
        """
        Calculate space constraint modifier for yield.
        
        Args:
            space_available: Available space in square meters
            
        Returns:
            Space modifier factor
        """
        if space_available < 0.5:  # Very small space
            return 0.7
        elif space_available < 1.0:  # Small space
            return 0.85
        elif space_available < 2.0:  # Compact space
            return 0.95
        elif space_available > 20.0:  # Very large space
            return 1.15
        elif space_available > 10.0:  # Large space
            return 1.1
        elif space_available > 5.0:  # Medium-large space
            return 1.05
        else:  # Optimal space (2-5 sq meters)
            return 1.0
    
    def _get_climate_modifier(self, climate_zone: str) -> float:
        """
        Calculate climate zone modifier for yield.
        
        Args:
            climate_zone: Climate zone description
            
        Returns:
            Climate modifier factor
        """
        climate_modifiers = {
            "tropical": 1.2,
            "subtropical": 1.1,
            "temperate": 1.0,
            "mediterranean": 1.05,
            "continental": 0.9,
            "arid": 0.8,
            "semi-arid": 0.85,
            "humid": 1.1,
            "dry": 0.9,
            "cold": 0.8,
            "warm": 1.05
        }
        
        # Check for partial matches in climate zone description
        climate_lower = climate_zone.lower()
        for zone, modifier in climate_modifiers.items():
            if zone in climate_lower:
                return modifier
        
        # Default to temperate if no match found
        return 1.0
    
    def _get_experience_modifier(self, experience_level: ExperienceLevel) -> float:
        """
        Calculate experience level modifier for yield success.
        
        Args:
            experience_level: User's experience level
            
        Returns:
            Experience modifier factor
        """
        experience_modifiers = {
            ExperienceLevel.BEGINNER: 0.85,
            ExperienceLevel.INTERMEDIATE: 1.0,
            ExperienceLevel.ADVANCED: 1.1
        }
        
        return experience_modifiers.get(experience_level, 1.0)
    
    def _get_time_availability_modifier(self, available_time: TimeAvailability) -> float:
        """
        Calculate time availability modifier for yield success.
        
        Args:
            available_time: User's available time for plant care
            
        Returns:
            Time availability modifier factor
        """
        time_modifiers = {
            TimeAvailability.LOW: 0.9,
            TimeAvailability.MEDIUM: 1.0,
            TimeAvailability.HIGH: 1.05
        }
        
        return time_modifiers.get(available_time, 1.0)
    
    def _calculate_confidence_interval(self, estimated_yield: float, 
                                     traits: TraitAnalysis, 
                                     conditions: GrowingConditions) -> Tuple[float, float]:
        """
        Calculate confidence interval for yield estimate.
        
        Args:
            estimated_yield: Base yield estimate
            traits: Trait analysis data
            conditions: Growing conditions
            
        Returns:
            Tuple of (lower_bound, upper_bound) for confidence interval
        """
        # Base uncertainty is ±15%
        base_uncertainty = 0.15
        
        # Adjust uncertainty based on trait data quality
        trait_count = len(traits.normalized_traits)
        if trait_count < 3:
            uncertainty_modifier = 1.3  # Higher uncertainty with fewer traits
        elif trait_count >= 4:
            uncertainty_modifier = 0.8  # Lower uncertainty with more traits
        else:
            uncertainty_modifier = 1.0
        
        # Adjust for breeding potential confidence
        if traits.breeding_potential > 0.8:
            uncertainty_modifier *= 0.9  # More confident with high potential
        elif traits.breeding_potential < 0.3:
            uncertainty_modifier *= 1.2  # Less confident with low potential
        
        final_uncertainty = base_uncertainty * uncertainty_modifier
        margin = estimated_yield * final_uncertainty
        
        return (
            max(0.0, estimated_yield - margin),
            estimated_yield + margin
        )
    
    def _generate_assumptions(self, traits: TraitAnalysis, 
                            conditions: GrowingConditions,
                            breeding_technique: Optional[BreedingTechnique]) -> List[str]:
        """
        Generate list of assumptions used in yield calculations.
        
        Args:
            traits: Trait analysis data
            conditions: Growing conditions
            breeding_technique: Breeding technique used
            
        Returns:
            List of assumption strings
        """
        assumptions = [
            "Yield calculated using length × width × growth rate formula",
            f"Environmental conditions: {conditions.environment.value}",
            f"Available space: {conditions.space_available} square meters"
        ]
        
        if breeding_technique:
            assumptions.append(f"Breeding technique: {breeding_technique.value}")
        
        if len(traits.normalized_traits) < 4:
            assumptions.append("Limited trait data available - estimates may be less accurate")
        
        if conditions.experience_level.value == "beginner":
            assumptions.append("Beginner experience level - success rates may vary")
        
        assumptions.append("Assumes optimal care and no major environmental disruptions")
        
        return assumptions