"""
Custom exception classes for the breeding recommendations system.

This module defines specific exceptions for error handling and provides
graceful degradation mechanisms for missing or invalid data scenarios.
"""
from typing import Dict, List, Optional, Any


class BreedingSystemError(Exception):
    """Base exception class for all breeding system errors."""
    
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        """
        Initialize breeding system error.
        
        Args:
            message: Human-readable error message
            error_code: Machine-readable error code
            details: Additional error details for debugging
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "BREEDING_ERROR"
        self.details = details or {}


class InsufficientTraitDataError(BreedingSystemError):
    """
    Raised when trait predictions are incomplete or insufficient for analysis.
    
    This error occurs when:
    - Required traits are missing from predictions
    - Trait data quality is too low for reliable recommendations
    - Minimum data requirements are not met
    """
    
    def __init__(self, missing_traits: List[str] = None, available_traits: List[str] = None, 
                 minimum_required: int = 2, message: str = None):
        """
        Initialize insufficient trait data error.
        
        Args:
            missing_traits: List of missing required traits
            available_traits: List of available traits
            minimum_required: Minimum number of traits required
            message: Custom error message
        """
        self.missing_traits = missing_traits or []
        self.available_traits = available_traits or []
        self.minimum_required = minimum_required
        
        if not message:
            if self.missing_traits:
                message = f"Missing required traits: {', '.join(self.missing_traits)}"
            else:
                message = f"Insufficient trait data: need at least {minimum_required} traits, got {len(self.available_traits)}"
        
        details = {
            "missing_traits": self.missing_traits,
            "available_traits": self.available_traits,
            "minimum_required": self.minimum_required,
            "available_count": len(self.available_traits)
        }
        
        super().__init__(message, "INSUFFICIENT_TRAIT_DATA", details)


class InvalidGrowingConditionsError(BreedingSystemError):
    """
    Raised when user-provided growing conditions are invalid or unrealistic.
    
    This error occurs when:
    - Growing conditions contain invalid values
    - Environmental parameters are outside realistic ranges
    - Required growing condition fields are missing
    """
    
    def __init__(self, invalid_fields: Dict[str, str] = None, message: str = None):
        """
        Initialize invalid growing conditions error.
        
        Args:
            invalid_fields: Dictionary mapping field names to validation error messages
            message: Custom error message
        """
        self.invalid_fields = invalid_fields or {}
        
        if not message:
            if self.invalid_fields:
                field_errors = [f"{field}: {error}" for field, error in self.invalid_fields.items()]
                message = f"Invalid growing conditions - {'; '.join(field_errors)}"
            else:
                message = "Invalid growing conditions provided"
        
        details = {
            "invalid_fields": self.invalid_fields,
            "field_count": len(self.invalid_fields)
        }
        
        super().__init__(message, "INVALID_GROWING_CONDITIONS", details)


class RuleConfigurationError(BreedingSystemError):
    """
    Raised when breeding rule configuration is malformed or invalid.
    
    This error occurs when:
    - Rule configuration files are corrupted or missing
    - Rule thresholds are outside valid ranges
    - Required rule parameters are missing
    """
    
    def __init__(self, config_file: str = None, validation_errors: List[str] = None, message: str = None):
        """
        Initialize rule configuration error.
        
        Args:
            config_file: Name of the problematic configuration file
            validation_errors: List of specific validation error messages
            message: Custom error message
        """
        self.config_file = config_file
        self.validation_errors = validation_errors or []
        
        if not message:
            if config_file and self.validation_errors:
                message = f"Invalid configuration in {config_file}: {'; '.join(self.validation_errors)}"
            elif config_file:
                message = f"Configuration error in {config_file}"
            else:
                message = "Rule configuration error"
        
        details = {
            "config_file": self.config_file,
            "validation_errors": self.validation_errors,
            "error_count": len(self.validation_errors)
        }
        
        super().__init__(message, "RULE_CONFIGURATION_ERROR", details)


class ForecastingError(BreedingSystemError):
    """
    Raised when yield forecasting calculations fail.
    
    This error occurs when:
    - Yield calculation algorithms encounter invalid inputs
    - Environmental modifiers produce unrealistic results
    - Baseline data is missing or corrupted
    """
    
    def __init__(self, calculation_step: str = None, input_values: Dict[str, Any] = None, message: str = None):
        """
        Initialize forecasting error.
        
        Args:
            calculation_step: The specific calculation step that failed
            input_values: Input values that caused the error
            message: Custom error message
        """
        self.calculation_step = calculation_step
        self.input_values = input_values or {}
        
        if not message:
            if calculation_step:
                message = f"Yield forecasting failed at step: {calculation_step}"
            else:
                message = "Yield forecasting calculation error"
        
        details = {
            "calculation_step": self.calculation_step,
            "input_values": self.input_values
        }
        
        super().__init__(message, "FORECASTING_ERROR", details)


class RecommendationGenerationError(BreedingSystemError):
    """
    Raised when breeding recommendation generation fails.
    
    This error occurs when:
    - Rule evaluation produces conflicting results
    - Recommendation algorithms cannot determine suitable techniques
    - Output formatting fails
    """
    
    def __init__(self, recommendation_type: str = None, context: Dict[str, Any] = None, message: str = None):
        """
        Initialize recommendation generation error.
        
        Args:
            recommendation_type: Type of recommendation that failed to generate
            context: Context information when the error occurred
            message: Custom error message
        """
        self.recommendation_type = recommendation_type
        self.context = context or {}
        
        if not message:
            if recommendation_type:
                message = f"Failed to generate {recommendation_type} recommendation"
            else:
                message = "Recommendation generation failed"
        
        details = {
            "recommendation_type": self.recommendation_type,
            "context": self.context
        }
        
        super().__init__(message, "RECOMMENDATION_GENERATION_ERROR", details)


class DataValidationError(BreedingSystemError):
    """
    Raised when input data validation fails.
    
    This error occurs when:
    - Input data types are incorrect
    - Required fields are missing
    - Data values are outside acceptable ranges
    """
    
    def __init__(self, field_name: str = None, expected_type: str = None, 
                 actual_value: Any = None, message: str = None):
        """
        Initialize data validation error.
        
        Args:
            field_name: Name of the field that failed validation
            expected_type: Expected data type or format
            actual_value: The actual value that failed validation
            message: Custom error message
        """
        self.field_name = field_name
        self.expected_type = expected_type
        self.actual_value = actual_value
        
        if not message:
            if field_name and expected_type:
                message = f"Invalid {field_name}: expected {expected_type}, got {type(actual_value).__name__}"
            else:
                message = "Data validation failed"
        
        details = {
            "field_name": self.field_name,
            "expected_type": self.expected_type,
            "actual_value": str(self.actual_value),
            "actual_type": type(self.actual_value).__name__
        }
        
        super().__init__(message, "DATA_VALIDATION_ERROR", details)


# Error recovery and fallback utilities
class ErrorRecoveryManager:
    """
    Manages error recovery and graceful degradation for the breeding system.
    
    This class provides fallback mechanisms when errors occur, ensuring
    the system can still provide basic functionality even with incomplete data.
    """
    
    @staticmethod
    def get_fallback_trait_analysis(genotype: str, available_traits: Dict[str, float]) -> Dict[str, Any]:
        """
        Generate fallback trait analysis when insufficient data is available.
        
        Args:
            genotype: Genotype identifier
            available_traits: Whatever trait data is available
            
        Returns:
            Dictionary containing fallback analysis results
        """
        # Use conservative estimates for missing traits
        fallback_traits = {
            "length": 0.0,  # Average performance
            "width": 0.0,   # Average performance
            "root_fill": 0.0,  # Average performance
            "growth_rate": 0.0  # Average performance
        }
        
        # Update with available data
        fallback_traits.update(available_traits)
        
        # Calculate conservative composite score
        composite_score = sum(fallback_traits.values()) / len(fallback_traits)
        
        # Conservative breeding potential
        breeding_potential = 0.5  # Neutral potential when data is limited
        
        return {
            "genotype": genotype,
            "normalized_traits": fallback_traits,
            "composite_score": composite_score,
            "breeding_potential": breeding_potential,
            "dominant_traits": [],  # No dominant traits with limited data
            "improvement_areas": [],  # Cannot identify improvement areas
            "confidence_level": "low",  # Indicate low confidence
            "fallback_used": True,
            "available_trait_count": len(available_traits)
        }
    
    @staticmethod
    def get_fallback_growing_conditions() -> Dict[str, Any]:
        """
        Generate fallback growing conditions for invalid or missing data.
        
        Returns:
            Dictionary containing conservative growing conditions
        """
        return {
            "environment": "indoor",  # Conservative choice
            "climate_zone": "temperate",  # Neutral climate
            "space_available": 2.0,  # Moderate space
            "experience_level": "intermediate",  # Assume some experience
            "available_time": "medium",  # Moderate time commitment
            "fallback_used": True,
            "confidence_level": "low"
        }
    
    @staticmethod
    def get_fallback_recommendations(genotype: str) -> Dict[str, Any]:
        """
        Generate conservative fallback recommendations when analysis fails.
        
        Args:
            genotype: Genotype identifier
            
        Returns:
            Dictionary containing safe fallback recommendations
        """
        return {
            "primary_recommendation": {
                "technique": "self_pollination",  # Safest option
                "confidence": 0.3,  # Low confidence
                "reasoning": "Conservative recommendation due to limited data",
                "steps": [
                    "Allow plant to self-pollinate naturally",
                    "Monitor for seed development",
                    "Collect seeds when mature"
                ],
                "resources_needed": ["Basic gardening tools", "Seed collection containers"],
                "success_rate": 0.7,  # Conservative estimate
                "time_to_results": "2-4 months"
            },
            "alternative_options": [],  # No alternatives with limited data
            "yield_forecast": {
                "estimated_yield": 1.0,  # Conservative baseline
                "productivity_gain_percent": 0.0,  # No gain assumed
                "harvest_time_months": (3.0, 4.0),  # Conservative timing
                "confidence_interval": (0.5, 1.5),  # Wide interval
                "assumptions": [
                    "Limited trait data available",
                    "Conservative estimates used",
                    "Assumes basic growing conditions"
                ]
            },
            "user_friendly_summary": "Due to limited data, we recommend the safest breeding approach: self-pollination. This preserves existing traits while minimizing risk.",
            "detailed_steps": [
                "Start with self-pollination to preserve current traits",
                "Monitor plant health and development carefully",
                "Collect data on resulting offspring for future breeding decisions"
            ],
            "warnings_and_tips": [
                "Limited data available - recommendations are conservative",
                "Consider gathering more trait data for better recommendations",
                "Monitor results carefully to improve future predictions"
            ],
            "fallback_used": True,
            "confidence_level": "low"
        }
    
    @staticmethod
    def validate_and_recover_trait_data(raw_traits: Dict[str, Any]) -> Dict[str, float]:
        """
        Validate trait data and recover from common issues.
        
        Args:
            raw_traits: Raw trait data that may contain errors
            
        Returns:
            Cleaned and validated trait data
            
        Raises:
            InsufficientTraitDataError: If data cannot be recovered
        """
        if not isinstance(raw_traits, dict):
            raise InsufficientTraitDataError(
                message="Trait data must be a dictionary"
            )
        
        cleaned_traits = {}
        invalid_traits = []
        
        for trait_name, value in raw_traits.items():
            if not isinstance(trait_name, str):
                continue  # Skip non-string keys
            
            # Try to convert value to float
            try:
                if isinstance(value, (int, float)):
                    cleaned_value = float(value)
                elif isinstance(value, str):
                    cleaned_value = float(value)
                else:
                    invalid_traits.append(trait_name)
                    continue
                
                # Check for reasonable ranges (z-scores typically -4 to 4)
                if -10.0 <= cleaned_value <= 10.0:
                    cleaned_traits[trait_name] = cleaned_value
                else:
                    invalid_traits.append(trait_name)
                    
            except (ValueError, TypeError):
                invalid_traits.append(trait_name)
        
        # Check if we have minimum viable data
        if len(cleaned_traits) < 1:
            raise InsufficientTraitDataError(
                available_traits=list(cleaned_traits.keys()),
                minimum_required=1,
                message="No valid trait data found after cleaning"
            )
        
        return cleaned_traits
    
    @staticmethod
    def validate_and_recover_growing_conditions(raw_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate growing conditions and recover from common issues.
        
        Args:
            raw_conditions: Raw growing conditions that may contain errors
            
        Returns:
            Cleaned and validated growing conditions
            
        Raises:
            InvalidGrowingConditionsError: If conditions cannot be recovered
        """
        if not isinstance(raw_conditions, dict):
            raise InvalidGrowingConditionsError(
                message="Growing conditions must be a dictionary"
            )
        
        cleaned_conditions = {}
        invalid_fields = {}
        
        # Validate environment
        environment = raw_conditions.get('environment', 'indoor')
        valid_environments = ['indoor', 'outdoor', 'greenhouse']
        if isinstance(environment, str) and environment.lower() in valid_environments:
            cleaned_conditions['environment'] = environment.lower()
        else:
            cleaned_conditions['environment'] = 'indoor'  # Safe default
            if environment not in valid_environments:
                invalid_fields['environment'] = f"Invalid environment '{environment}', using 'indoor'"
        
        # Validate space_available
        space = raw_conditions.get('space_available', 2.0)
        try:
            space_float = float(space)
            if 0.1 <= space_float <= 1000.0:  # Reasonable range
                cleaned_conditions['space_available'] = space_float
            else:
                cleaned_conditions['space_available'] = 2.0  # Default
                invalid_fields['space_available'] = f"Space {space_float} out of range, using 2.0"
        except (ValueError, TypeError):
            cleaned_conditions['space_available'] = 2.0
            invalid_fields['space_available'] = f"Invalid space value '{space}', using 2.0"
        
        # Validate experience_level
        experience = raw_conditions.get('experience_level', 'intermediate')
        valid_experience = ['beginner', 'intermediate', 'advanced']
        if isinstance(experience, str) and experience.lower() in valid_experience:
            cleaned_conditions['experience_level'] = experience.lower()
        else:
            cleaned_conditions['experience_level'] = 'intermediate'
            if experience not in valid_experience:
                invalid_fields['experience_level'] = f"Invalid experience '{experience}', using 'intermediate'"
        
        # Validate available_time
        time_avail = raw_conditions.get('available_time', 'medium')
        valid_time = ['low', 'medium', 'high']
        if isinstance(time_avail, str) and time_avail.lower() in valid_time:
            cleaned_conditions['available_time'] = time_avail.lower()
        else:
            cleaned_conditions['available_time'] = 'medium'
            if time_avail not in valid_time:
                invalid_fields['available_time'] = f"Invalid time availability '{time_avail}', using 'medium'"
        
        # Validate climate_zone
        climate = raw_conditions.get('climate_zone', 'temperate')
        if isinstance(climate, str) and climate.strip():
            cleaned_conditions['climate_zone'] = climate.strip()
        else:
            cleaned_conditions['climate_zone'] = 'temperate'
            invalid_fields['climate_zone'] = "Invalid climate zone, using 'temperate'"
        
        # Add recovery information
        if invalid_fields:
            cleaned_conditions['recovery_applied'] = True
            cleaned_conditions['recovery_details'] = invalid_fields
        
        return cleaned_conditions