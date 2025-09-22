"""
Input validation and user feedback system for the breeding recommendations system.

This module provides comprehensive validation for user inputs, helpful error messages,
and confidence warnings for uncertain predictions.
"""
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import re
from breeding_models import (
    GrowingConditions, Environment, ExperienceLevel, TimeAvailability,
    TraitAnalysis, YieldForecast, BreedingAdvice
)
from breeding_exceptions import (
    InvalidGrowingConditionsError,
    InsufficientTraitDataError,
    DataValidationError
)


class ValidationSeverity(Enum):
    """Severity levels for validation messages."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class ValidationMessage:
    """A validation message with severity and helpful guidance."""
    field: str
    severity: ValidationSeverity
    message: str
    suggestion: Optional[str] = None
    corrected_value: Optional[Any] = None


@dataclass
class ValidationResult:
    """Result of input validation with messages and corrected data."""
    is_valid: bool
    messages: List[ValidationMessage]
    corrected_data: Optional[Dict[str, Any]] = None
    confidence_warnings: List[str] = None
    
    def __post_init__(self):
        if self.confidence_warnings is None:
            self.confidence_warnings = []


class InputValidator:
    """
    Comprehensive input validator with user-friendly error messages and suggestions.
    
    This class validates all user inputs to the breeding system and provides
    helpful feedback and suggestions for corrections.
    """
    
    def __init__(self):
        """Initialize the input validator with validation rules."""
        # Valid climate zone patterns
        self.climate_patterns = {
            'tropical': ['tropical', 'tropic', 'equatorial', 'rainforest'],
            'subtropical': ['subtropical', 'subtropic', 'warm temperate'],
            'temperate': ['temperate', 'moderate', 'continental', 'four season'],
            'mediterranean': ['mediterranean', 'med', 'dry summer'],
            'arid': ['arid', 'desert', 'dry', 'hot dry'],
            'semi-arid': ['semi-arid', 'semiarid', 'semi arid', 'steppe'],
            'humid': ['humid', 'wet', 'moist', 'high humidity'],
            'cold': ['cold', 'arctic', 'subarctic', 'polar', 'frigid']
        }
        
        # Reasonable ranges for validation
        self.space_ranges = {
            'min': 0.1,      # 0.1 sq meters (very small container)
            'max': 1000.0,   # 1000 sq meters (very large space)
            'typical_min': 0.5,  # Typical minimum for meaningful growing
            'typical_max': 50.0  # Typical maximum for home growing
        }
        
        # Required traits for different confidence levels
        self.trait_requirements = {
            'high_confidence': ['length', 'width', 'root_fill', 'growth_rate'],
            'medium_confidence': ['length', 'width', 'root_fill'],
            'low_confidence': ['length', 'width'],
            'minimum_viable': ['length']  # Absolute minimum
        }
    
    def validate_growing_conditions(self, raw_conditions: Dict[str, Any]) -> ValidationResult:
        """
        Validate growing conditions with comprehensive error checking and suggestions.
        
        Args:
            raw_conditions: Raw growing conditions input from user
            
        Returns:
            ValidationResult with validation status, messages, and corrected data
        """
        messages = []
        corrected_data = {}
        is_valid = True
        
        # Validate input type
        if not isinstance(raw_conditions, dict):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="input",
                    severity=ValidationSeverity.ERROR,
                    message="Growing conditions must be provided as a dictionary/object",
                    suggestion="Provide growing conditions in the format: {'environment': 'indoor', 'space_available': 2.0, ...}"
                )]
            )
        
        # Validate environment
        env_result = self._validate_environment(raw_conditions.get('environment'))
        messages.extend(env_result.messages)
        corrected_data['environment'] = env_result.corrected_data.get('environment')
        if not env_result.is_valid:
            is_valid = False
        
        # Validate space_available
        space_result = self._validate_space_available(raw_conditions.get('space_available'))
        messages.extend(space_result.messages)
        corrected_data['space_available'] = space_result.corrected_data.get('space_available')
        if not space_result.is_valid:
            is_valid = False
        
        # Validate experience_level
        exp_result = self._validate_experience_level(raw_conditions.get('experience_level'))
        messages.extend(exp_result.messages)
        corrected_data['experience_level'] = exp_result.corrected_data.get('experience_level')
        if not exp_result.is_valid:
            is_valid = False
        
        # Validate available_time
        time_result = self._validate_available_time(raw_conditions.get('available_time'))
        messages.extend(time_result.messages)
        corrected_data['available_time'] = time_result.corrected_data.get('available_time')
        if not time_result.is_valid:
            is_valid = False
        
        # Validate climate_zone
        climate_result = self._validate_climate_zone(raw_conditions.get('climate_zone'))
        messages.extend(climate_result.messages)
        corrected_data['climate_zone'] = climate_result.corrected_data.get('climate_zone')
        if not climate_result.is_valid:
            is_valid = False
        
        return ValidationResult(
            is_valid=is_valid,
            messages=messages,
            corrected_data=corrected_data
        )
    
    def _validate_environment(self, environment: Any) -> ValidationResult:
        """Validate environment field."""
        valid_environments = ['indoor', 'outdoor', 'greenhouse']
        
        if environment is None:
            return ValidationResult(
                is_valid=True,
                messages=[ValidationMessage(
                    field="environment",
                    severity=ValidationSeverity.INFO,
                    message="No environment specified, using 'indoor' as default",
                    suggestion="Specify 'indoor', 'outdoor', or 'greenhouse' for better recommendations"
                )],
                corrected_data={'environment': 'indoor'}
            )
        
        if not isinstance(environment, str):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="environment",
                    severity=ValidationSeverity.ERROR,
                    message=f"Environment must be text, got {type(environment).__name__}",
                    suggestion="Use one of: 'indoor', 'outdoor', 'greenhouse'"
                )],
                corrected_data={'environment': 'indoor'}
            )
        
        env_lower = environment.lower().strip()
        
        if env_lower in valid_environments:
            return ValidationResult(
                is_valid=True,
                messages=[],
                corrected_data={'environment': env_lower}
            )
        
        # Try to match partial or similar terms
        suggestions = []
        # Check greenhouse first (more specific)
        if 'green' in env_lower or 'glass' in env_lower or 'conservatory' in env_lower:
            suggestions.append('greenhouse')
        elif 'in' in env_lower or 'house' in env_lower or 'room' in env_lower:
            suggestions.append('indoor')
        elif 'out' in env_lower or 'garden' in env_lower or 'yard' in env_lower:
            suggestions.append('outdoor')
        
        if suggestions:
            corrected_value = suggestions[0]
            suggestion_text = f"Did you mean '{corrected_value}'? Valid options: {', '.join(valid_environments)}"
        else:
            corrected_value = 'indoor'
            suggestion_text = f"Valid options are: {', '.join(valid_environments)}"
        
        return ValidationResult(
            is_valid=False,
            messages=[ValidationMessage(
                field="environment",
                severity=ValidationSeverity.ERROR,
                message=f"Invalid environment '{environment}'",
                suggestion=suggestion_text
            )],
            corrected_data={'environment': corrected_value}
        )
    
    def _validate_space_available(self, space: Any) -> ValidationResult:
        """Validate space_available field."""
        if space is None:
            return ValidationResult(
                is_valid=True,
                messages=[ValidationMessage(
                    field="space_available",
                    severity=ValidationSeverity.INFO,
                    message="No space specified, using 2.0 square meters as default",
                    suggestion="Specify your available growing space in square meters for accurate recommendations"
                )],
                corrected_data={'space_available': 2.0}
            )
        
        # Try to convert to float
        try:
            space_float = float(space)
        except (ValueError, TypeError):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="space_available",
                    severity=ValidationSeverity.ERROR,
                    message=f"Space must be a number, got '{space}'",
                    suggestion="Provide space in square meters (e.g., 2.5 for 2.5 square meters)"
                )],
                corrected_data={'space_available': 2.0}
            )
        
        # Check ranges
        if space_float < self.space_ranges['min']:
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="space_available",
                    severity=ValidationSeverity.ERROR,
                    message=f"Space too small: {space_float} sq meters (minimum: {self.space_ranges['min']})",
                    suggestion="Consider container gardening or increase available space"
                )],
                corrected_data={'space_available': self.space_ranges['min']}
            )
        
        if space_float > self.space_ranges['max']:
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="space_available",
                    severity=ValidationSeverity.ERROR,
                    message=f"Space unusually large: {space_float} sq meters (maximum: {self.space_ranges['max']})",
                    suggestion="Please verify the space measurement or contact support for large-scale operations"
                )],
                corrected_data={'space_available': self.space_ranges['max']}
            )
        
        # Provide warnings for unusual but valid values
        messages = []
        if space_float < self.space_ranges['typical_min']:
            messages.append(ValidationMessage(
                field="space_available",
                severity=ValidationSeverity.WARNING,
                message=f"Small space ({space_float} sq meters) may limit growing options",
                suggestion="Consider vertical growing or compact varieties for small spaces"
            ))
        elif space_float > self.space_ranges['typical_max']:
            messages.append(ValidationMessage(
                field="space_available",
                severity=ValidationSeverity.WARNING,
                message=f"Large space ({space_float} sq meters) detected",
                suggestion="Consider multiple varieties or commercial growing techniques"
            ))
        
        return ValidationResult(
            is_valid=True,
            messages=messages,
            corrected_data={'space_available': space_float}
        )
    
    def _validate_experience_level(self, experience: Any) -> ValidationResult:
        """Validate experience_level field."""
        valid_levels = ['beginner', 'intermediate', 'advanced']
        
        if experience is None:
            return ValidationResult(
                is_valid=True,
                messages=[ValidationMessage(
                    field="experience_level",
                    severity=ValidationSeverity.INFO,
                    message="No experience level specified, using 'intermediate' as default",
                    suggestion="Specify your experience level for personalized recommendations"
                )],
                corrected_data={'experience_level': 'intermediate'}
            )
        
        if not isinstance(experience, str):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="experience_level",
                    severity=ValidationSeverity.ERROR,
                    message=f"Experience level must be text, got {type(experience).__name__}",
                    suggestion="Use one of: 'beginner', 'intermediate', 'advanced'"
                )],
                corrected_data={'experience_level': 'intermediate'}
            )
        
        exp_lower = experience.lower().strip()
        
        if exp_lower in valid_levels:
            return ValidationResult(
                is_valid=True,
                messages=[],
                corrected_data={'experience_level': exp_lower}
            )
        
        # Try to match similar terms
        if any(term in exp_lower for term in ['new', 'start', 'first', 'learn', 'novice']):
            corrected_value = 'beginner'
        elif any(term in exp_lower for term in ['expert', 'pro', 'master', 'skilled']):
            corrected_value = 'advanced'
        else:
            corrected_value = 'intermediate'
        
        return ValidationResult(
            is_valid=False,
            messages=[ValidationMessage(
                field="experience_level",
                severity=ValidationSeverity.ERROR,
                message=f"Invalid experience level '{experience}'",
                suggestion=f"Did you mean '{corrected_value}'? Valid options: {', '.join(valid_levels)}"
            )],
            corrected_data={'experience_level': corrected_value}
        )
    
    def _validate_available_time(self, time_avail: Any) -> ValidationResult:
        """Validate available_time field."""
        valid_times = ['low', 'medium', 'high']
        
        if time_avail is None:
            return ValidationResult(
                is_valid=True,
                messages=[ValidationMessage(
                    field="available_time",
                    severity=ValidationSeverity.INFO,
                    message="No time availability specified, using 'medium' as default",
                    suggestion="Specify your available time commitment for realistic recommendations"
                )],
                corrected_data={'available_time': 'medium'}
            )
        
        if not isinstance(time_avail, str):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="available_time",
                    severity=ValidationSeverity.ERROR,
                    message=f"Time availability must be text, got {type(time_avail).__name__}",
                    suggestion="Use one of: 'low', 'medium', 'high'"
                )],
                corrected_data={'available_time': 'medium'}
            )
        
        time_lower = time_avail.lower().strip()
        
        if time_lower in valid_times:
            return ValidationResult(
                is_valid=True,
                messages=[],
                corrected_data={'available_time': time_lower}
            )
        
        # Try to match similar terms
        if any(term in time_lower for term in ['little', 'busy', 'limited', 'minimal']):
            corrected_value = 'low'
        elif any(term in time_lower for term in ['lot', 'much', 'plenty', 'unlimited', 'flexible']):
            corrected_value = 'high'
        else:
            corrected_value = 'medium'
        
        return ValidationResult(
            is_valid=False,
            messages=[ValidationMessage(
                field="available_time",
                severity=ValidationSeverity.ERROR,
                message=f"Invalid time availability '{time_avail}'",
                suggestion=f"Did you mean '{corrected_value}'? Valid options: {', '.join(valid_times)}"
            )],
            corrected_data={'available_time': corrected_value}
        )
    
    def _validate_climate_zone(self, climate: Any) -> ValidationResult:
        """Validate climate_zone field."""
        if climate is None:
            return ValidationResult(
                is_valid=True,
                messages=[ValidationMessage(
                    field="climate_zone",
                    severity=ValidationSeverity.INFO,
                    message="No climate zone specified, using 'temperate' as default",
                    suggestion="Specify your climate zone for environment-specific recommendations"
                )],
                corrected_data={'climate_zone': 'temperate'}
            )
        
        if not isinstance(climate, str):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="climate_zone",
                    severity=ValidationSeverity.ERROR,
                    message=f"Climate zone must be text, got {type(climate).__name__}",
                    suggestion="Describe your climate (e.g., 'tropical', 'temperate', 'arid')"
                )],
                corrected_data={'climate_zone': 'temperate'}
            )
        
        climate_clean = climate.strip()
        if not climate_clean:
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="climate_zone",
                    severity=ValidationSeverity.ERROR,
                    message="Climate zone cannot be empty",
                    suggestion="Describe your climate (e.g., 'tropical', 'temperate', 'arid')"
                )],
                corrected_data={'climate_zone': 'temperate'}
            )
        
        # Try to categorize the climate zone
        climate_lower = climate_clean.lower()
        matched_category = None
        
        for category, patterns in self.climate_patterns.items():
            if any(pattern in climate_lower for pattern in patterns):
                matched_category = category
                break
        
        messages = []
        if matched_category:
            messages.append(ValidationMessage(
                field="climate_zone",
                severity=ValidationSeverity.INFO,
                message=f"Climate zone '{climate_clean}' categorized as '{matched_category}'",
                suggestion="This categorization will be used for environmental adjustments"
            ))
        else:
            messages.append(ValidationMessage(
                field="climate_zone",
                severity=ValidationSeverity.WARNING,
                message=f"Unrecognized climate zone '{climate_clean}', using as-is",
                suggestion="For better recommendations, use standard terms like 'tropical', 'temperate', 'arid'"
            ))
        
        return ValidationResult(
            is_valid=True,
            messages=messages,
            corrected_data={'climate_zone': climate_clean}
        )
    
    def validate_trait_data(self, raw_traits: Dict[str, Any]) -> ValidationResult:
        """
        Validate trait data with completeness checks and confidence warnings.
        
        Args:
            raw_traits: Raw trait data from user or prediction system
            
        Returns:
            ValidationResult with validation status and confidence warnings
        """
        messages = []
        confidence_warnings = []
        corrected_data = {}
        is_valid = True
        
        # Validate input type
        if not isinstance(raw_traits, dict):
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="traits",
                    severity=ValidationSeverity.ERROR,
                    message="Trait data must be provided as a dictionary/object",
                    suggestion="Provide traits in the format: {'length': 2.5, 'width': 1.0, ...}"
                )]
            )
        
        if not raw_traits:
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="traits",
                    severity=ValidationSeverity.ERROR,
                    message="No trait data provided",
                    suggestion="At least one trait value is required for analysis"
                )]
            )
        
        # Validate individual traits
        valid_traits = {}
        invalid_traits = []
        
        for trait_name, value in raw_traits.items():
            if not isinstance(trait_name, str):
                invalid_traits.append(f"Non-string trait name: {trait_name}")
                continue
            
            # Try to convert value to float
            try:
                if isinstance(value, (int, float)):
                    float_value = float(value)
                elif isinstance(value, str):
                    float_value = float(value)
                else:
                    invalid_traits.append(f"{trait_name}: invalid type {type(value).__name__}")
                    continue
                
                # Check for reasonable ranges (z-scores typically -4 to 4)
                if -10.0 <= float_value <= 10.0:
                    valid_traits[trait_name] = float_value
                    
                    # Add warnings for extreme values
                    if abs(float_value) > 4.0:
                        confidence_warnings.append(
                            f"Extreme {trait_name} value ({float_value:.2f}) - predictions may be less reliable"
                        )
                else:
                    invalid_traits.append(f"{trait_name}: value {float_value} outside reasonable range (-10 to 10)")
                    
            except (ValueError, TypeError):
                invalid_traits.append(f"{trait_name}: cannot convert '{value}' to number")
        
        # Report invalid traits
        if invalid_traits:
            messages.append(ValidationMessage(
                field="traits",
                severity=ValidationSeverity.WARNING,
                message=f"Invalid trait data ignored: {'; '.join(invalid_traits)}",
                suggestion="Ensure trait values are numbers within reasonable ranges"
            ))
        
        # Check trait completeness and confidence
        trait_count = len(valid_traits)
        
        if trait_count == 0:
            return ValidationResult(
                is_valid=False,
                messages=[ValidationMessage(
                    field="traits",
                    severity=ValidationSeverity.ERROR,
                    message="No valid trait data found after validation",
                    suggestion="Provide at least one valid numeric trait value"
                )]
            )
        
        # Determine confidence level based on available traits
        available_trait_names = set(valid_traits.keys())
        
        if available_trait_names >= set(self.trait_requirements['high_confidence']):
            confidence_level = "high"
            messages.append(ValidationMessage(
                field="traits",
                severity=ValidationSeverity.INFO,
                message=f"Complete trait data available ({trait_count} traits) - high confidence predictions",
                suggestion="All major traits present for reliable recommendations"
            ))
        elif available_trait_names >= set(self.trait_requirements['medium_confidence']):
            confidence_level = "medium"
            missing_traits = set(self.trait_requirements['high_confidence']) - available_trait_names
            messages.append(ValidationMessage(
                field="traits",
                severity=ValidationSeverity.WARNING,
                message=f"Good trait data ({trait_count} traits) - medium confidence predictions",
                suggestion=f"Consider adding {', '.join(missing_traits)} for higher confidence"
            ))
            confidence_warnings.append("Medium confidence: some traits missing, predictions may be less precise")
        elif available_trait_names >= set(self.trait_requirements['low_confidence']):
            confidence_level = "low"
            missing_traits = set(self.trait_requirements['medium_confidence']) - available_trait_names
            messages.append(ValidationMessage(
                field="traits",
                severity=ValidationSeverity.WARNING,
                message=f"Limited trait data ({trait_count} traits) - low confidence predictions",
                suggestion=f"Add {', '.join(missing_traits)} for better recommendations"
            ))
            confidence_warnings.append("Low confidence: limited trait data, recommendations will be conservative")
        else:
            confidence_level = "minimal"
            messages.append(ValidationMessage(
                field="traits",
                severity=ValidationSeverity.WARNING,
                message=f"Minimal trait data ({trait_count} traits) - very low confidence",
                suggestion="Add more trait data for meaningful recommendations"
            ))
            confidence_warnings.append("Very low confidence: minimal data, fallback recommendations will be used")
        
        corrected_data = {
            'traits': valid_traits,
            'confidence_level': confidence_level,
            'trait_count': trait_count
        }
        
        return ValidationResult(
            is_valid=True,
            messages=messages,
            corrected_data=corrected_data,
            confidence_warnings=confidence_warnings
        )
    
    def generate_confidence_warnings(self, trait_analysis: TraitAnalysis, 
                                   yield_forecast: YieldForecast) -> List[str]:
        """
        Generate confidence warnings for predictions based on data quality.
        
        Args:
            trait_analysis: Analyzed trait data
            yield_forecast: Yield forecast results
            
        Returns:
            List of confidence warning messages
        """
        warnings = []
        
        # Check trait data completeness
        trait_count = len(trait_analysis.normalized_traits)
        if trait_count < 3:
            warnings.append(
                f"Limited trait data ({trait_count} traits) - recommendations may be less accurate"
            )
        
        # Check breeding potential confidence
        if trait_analysis.breeding_potential < 0.3:
            warnings.append(
                "Low breeding potential detected - consider alternative varieties or techniques"
            )
        elif trait_analysis.breeding_potential > 0.9:
            warnings.append(
                "Exceptionally high breeding potential - verify trait predictions are accurate"
            )
        
        # Check yield forecast confidence
        confidence_range = yield_forecast.confidence_interval[1] - yield_forecast.confidence_interval[0]
        relative_uncertainty = confidence_range / yield_forecast.estimated_yield if yield_forecast.estimated_yield > 0 else 1.0
        
        if relative_uncertainty > 0.5:
            warnings.append(
                f"High uncertainty in yield predictions (±{relative_uncertainty*100:.0f}%) - results may vary significantly"
            )
        elif relative_uncertainty > 0.3:
            warnings.append(
                f"Moderate uncertainty in yield predictions (±{relative_uncertainty*100:.0f}%) - monitor results carefully"
            )
        
        # Check for extreme harvest time ranges
        time_range = yield_forecast.harvest_time_months[1] - yield_forecast.harvest_time_months[0]
        if time_range > 2.0:
            warnings.append(
                f"Wide harvest time range ({time_range:.1f} months) - timing may vary based on conditions"
            )
        
        # Check for negative productivity gains
        if yield_forecast.productivity_gain_percent < -20:
            warnings.append(
                f"Predicted productivity decrease ({yield_forecast.productivity_gain_percent:.1f}%) - consider alternative approaches"
            )
        
        return warnings
    
    def format_user_feedback(self, validation_result: ValidationResult) -> Dict[str, Any]:
        """
        Format validation results into user-friendly feedback.
        
        Args:
            validation_result: Result from validation process
            
        Returns:
            Dictionary with formatted user feedback
        """
        feedback = {
            "status": "valid" if validation_result.is_valid else "invalid",
            "summary": "",
            "details": [],
            "suggestions": [],
            "warnings": validation_result.confidence_warnings or []
        }
        
        # Count message types
        error_count = sum(1 for msg in validation_result.messages if msg.severity == ValidationSeverity.ERROR)
        warning_count = sum(1 for msg in validation_result.messages if msg.severity == ValidationSeverity.WARNING)
        info_count = sum(1 for msg in validation_result.messages if msg.severity == ValidationSeverity.INFO)
        
        # Generate summary
        if validation_result.is_valid:
            if error_count == 0 and warning_count == 0:
                feedback["summary"] = "All inputs are valid and complete"
            elif warning_count > 0:
                feedback["summary"] = f"Inputs are valid with {warning_count} warning(s)"
            else:
                feedback["summary"] = "Inputs processed successfully"
        else:
            feedback["summary"] = f"Input validation failed with {error_count} error(s)"
        
        # Format detailed messages
        for message in validation_result.messages:
            detail = {
                "field": message.field,
                "type": message.severity.value,
                "message": message.message
            }
            
            if message.suggestion:
                detail["suggestion"] = message.suggestion
            
            if message.corrected_value is not None:
                detail["corrected_value"] = message.corrected_value
            
            feedback["details"].append(detail)
        
        # Collect unique suggestions
        suggestions = set()
        for message in validation_result.messages:
            if message.suggestion:
                suggestions.add(message.suggestion)
        
        feedback["suggestions"] = list(suggestions)
        
        return feedback