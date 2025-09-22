"""
Unit tests for breeding system exception classes and error recovery mechanisms.

Tests cover custom exceptions, graceful degradation, and fallback recommendations
for various error scenarios in the breeding recommendations system.
"""
import pytest
from typing import Dict, Any
from breeding_exceptions import (
    BreedingSystemError,
    InsufficientTraitDataError,
    InvalidGrowingConditionsError,
    RuleConfigurationError,
    ForecastingError,
    RecommendationGenerationError,
    DataValidationError,
    ErrorRecoveryManager
)


class TestBreedingSystemError:
    """Test the base BreedingSystemError class."""
    
    def test_basic_error_creation(self):
        """Test creating a basic breeding system error."""
        error = BreedingSystemError("Test error message")
        
        assert str(error) == "Test error message"
        assert error.message == "Test error message"
        assert error.error_code == "BREEDING_ERROR"
        assert error.details == {}
    
    def test_error_with_code_and_details(self):
        """Test creating error with custom code and details."""
        details = {"field": "value", "count": 5}
        error = BreedingSystemError(
            "Custom error", 
            error_code="CUSTOM_ERROR", 
            details=details
        )
        
        assert error.message == "Custom error"
        assert error.error_code == "CUSTOM_ERROR"
        assert error.details == details


class TestInsufficientTraitDataError:
    """Test the InsufficientTraitDataError class."""
    
    def test_error_with_missing_traits(self):
        """Test error creation with specific missing traits."""
        missing = ["length", "width"]
        available = ["root_fill"]
        
        error = InsufficientTraitDataError(
            missing_traits=missing,
            available_traits=available,
            minimum_required=3
        )
        
        assert "Missing required traits: length, width" in str(error)
        assert error.missing_traits == missing
        assert error.available_traits == available
        assert error.minimum_required == 3
        assert error.error_code == "INSUFFICIENT_TRAIT_DATA"
    
    def test_error_with_insufficient_count(self):
        """Test error creation when trait count is insufficient."""
        available = ["root_fill"]
        
        error = InsufficientTraitDataError(
            available_traits=available,
            minimum_required=2
        )
        
        assert "need at least 2 traits, got 1" in str(error)
        assert error.available_traits == available
        assert error.minimum_required == 2
        assert error.details["available_count"] == 1
    
    def test_custom_message(self):
        """Test error creation with custom message."""
        custom_message = "Custom trait data error"
        error = InsufficientTraitDataError(message=custom_message)
        
        assert str(error) == custom_message
        assert error.message == custom_message


class TestInvalidGrowingConditionsError:
    """Test the InvalidGrowingConditionsError class."""
    
    def test_error_with_invalid_fields(self):
        """Test error creation with specific invalid fields."""
        invalid_fields = {
            "space_available": "Must be positive number",
            "environment": "Invalid environment type"
        }
        
        error = InvalidGrowingConditionsError(invalid_fields=invalid_fields)
        
        error_message = str(error)
        assert "space_available: Must be positive number" in error_message
        assert "environment: Invalid environment type" in error_message
        assert error.invalid_fields == invalid_fields
        assert error.error_code == "INVALID_GROWING_CONDITIONS"
    
    def test_error_without_fields(self):
        """Test error creation without specific field information."""
        error = InvalidGrowingConditionsError()
        
        assert "Invalid growing conditions provided" in str(error)
        assert error.invalid_fields == {}
    
    def test_custom_message(self):
        """Test error creation with custom message."""
        custom_message = "Custom growing conditions error"
        error = InvalidGrowingConditionsError(message=custom_message)
        
        assert str(error) == custom_message


class TestRuleConfigurationError:
    """Test the RuleConfigurationError class."""
    
    def test_error_with_config_file_and_errors(self):
        """Test error creation with config file and validation errors."""
        config_file = "breeding_rules.json"
        validation_errors = ["Invalid threshold value", "Missing required field"]
        
        error = RuleConfigurationError(
            config_file=config_file,
            validation_errors=validation_errors
        )
        
        error_message = str(error)
        assert config_file in error_message
        assert "Invalid threshold value" in error_message
        assert "Missing required field" in error_message
        assert error.config_file == config_file
        assert error.validation_errors == validation_errors
        assert error.error_code == "RULE_CONFIGURATION_ERROR"
    
    def test_error_with_config_file_only(self):
        """Test error creation with only config file."""
        config_file = "growth_models.json"
        error = RuleConfigurationError(config_file=config_file)
        
        assert f"Configuration error in {config_file}" in str(error)
        assert error.config_file == config_file
    
    def test_error_without_details(self):
        """Test error creation without specific details."""
        error = RuleConfigurationError()
        
        assert "Rule configuration error" in str(error)


class TestForecastingError:
    """Test the ForecastingError class."""
    
    def test_error_with_calculation_step(self):
        """Test error creation with specific calculation step."""
        step = "yield_calculation"
        input_values = {"length": 5.0, "width": 3.0}
        
        error = ForecastingError(
            calculation_step=step,
            input_values=input_values
        )
        
        assert f"failed at step: {step}" in str(error)
        assert error.calculation_step == step
        assert error.input_values == input_values
        assert error.error_code == "FORECASTING_ERROR"
    
    def test_error_without_step(self):
        """Test error creation without specific step."""
        error = ForecastingError()
        
        assert "Yield forecasting calculation error" in str(error)


class TestRecommendationGenerationError:
    """Test the RecommendationGenerationError class."""
    
    def test_error_with_recommendation_type(self):
        """Test error creation with specific recommendation type."""
        rec_type = "cross_pollination"
        context = {"genotype": "123456", "traits": ["length", "width"]}
        
        error = RecommendationGenerationError(
            recommendation_type=rec_type,
            context=context
        )
        
        assert f"Failed to generate {rec_type} recommendation" in str(error)
        assert error.recommendation_type == rec_type
        assert error.context == context
        assert error.error_code == "RECOMMENDATION_GENERATION_ERROR"


class TestDataValidationError:
    """Test the DataValidationError class."""
    
    def test_error_with_field_details(self):
        """Test error creation with field validation details."""
        field_name = "breeding_potential"
        expected_type = "float"
        actual_value = "invalid_string"
        
        error = DataValidationError(
            field_name=field_name,
            expected_type=expected_type,
            actual_value=actual_value
        )
        
        error_message = str(error)
        assert field_name in error_message
        assert expected_type in error_message
        assert "str" in error_message  # actual type
        assert error.field_name == field_name
        assert error.expected_type == expected_type
        assert error.actual_value == actual_value
        assert error.error_code == "DATA_VALIDATION_ERROR"


class TestErrorRecoveryManager:
    """Test the ErrorRecoveryManager class and its recovery methods."""
    
    def test_fallback_trait_analysis(self):
        """Test generating fallback trait analysis."""
        genotype = "test_genotype_123"
        available_traits = {"length": 1.5, "width": -0.5}
        
        fallback = ErrorRecoveryManager.get_fallback_trait_analysis(
            genotype, available_traits
        )
        
        assert fallback["genotype"] == genotype
        assert fallback["normalized_traits"]["length"] == 1.5
        assert fallback["normalized_traits"]["width"] == -0.5
        assert fallback["normalized_traits"]["root_fill"] == 0.0  # Default
        assert fallback["normalized_traits"]["growth_rate"] == 0.0  # Default
        assert fallback["breeding_potential"] == 0.5  # Conservative
        assert fallback["dominant_traits"] == []
        assert fallback["improvement_areas"] == []
        assert fallback["confidence_level"] == "low"
        assert fallback["fallback_used"] is True
        assert fallback["available_trait_count"] == 2
    
    def test_fallback_trait_analysis_empty_traits(self):
        """Test fallback trait analysis with no available traits."""
        genotype = "empty_genotype"
        available_traits = {}
        
        fallback = ErrorRecoveryManager.get_fallback_trait_analysis(
            genotype, available_traits
        )
        
        assert fallback["genotype"] == genotype
        assert all(v == 0.0 for v in fallback["normalized_traits"].values())
        assert fallback["composite_score"] == 0.0
        assert fallback["breeding_potential"] == 0.5
        assert fallback["available_trait_count"] == 0
    
    def test_fallback_growing_conditions(self):
        """Test generating fallback growing conditions."""
        fallback = ErrorRecoveryManager.get_fallback_growing_conditions()
        
        assert fallback["environment"] == "indoor"
        assert fallback["climate_zone"] == "temperate"
        assert fallback["space_available"] == 2.0
        assert fallback["experience_level"] == "intermediate"
        assert fallback["available_time"] == "medium"
        assert fallback["fallback_used"] is True
        assert fallback["confidence_level"] == "low"
    
    def test_fallback_recommendations(self):
        """Test generating fallback recommendations."""
        genotype = "fallback_genotype"
        
        fallback = ErrorRecoveryManager.get_fallback_recommendations(genotype)
        
        # Check primary recommendation
        primary = fallback["primary_recommendation"]
        assert primary["technique"] == "self_pollination"
        assert primary["confidence"] == 0.3
        assert "Conservative recommendation" in primary["reasoning"]
        assert len(primary["steps"]) > 0
        assert len(primary["resources_needed"]) > 0
        assert primary["success_rate"] == 0.7
        
        # Check yield forecast
        yield_forecast = fallback["yield_forecast"]
        assert yield_forecast["estimated_yield"] == 1.0
        assert yield_forecast["productivity_gain_percent"] == 0.0
        assert yield_forecast["harvest_time_months"] == (3.0, 4.0)
        assert len(yield_forecast["assumptions"]) > 0
        
        # Check other fields
        assert fallback["alternative_options"] == []
        assert "limited data" in fallback["user_friendly_summary"].lower()
        assert len(fallback["detailed_steps"]) > 0
        assert len(fallback["warnings_and_tips"]) > 0
        assert fallback["fallback_used"] is True
        assert fallback["confidence_level"] == "low"
    
    def test_validate_and_recover_trait_data_valid(self):
        """Test trait data validation with valid data."""
        raw_traits = {
            "length": 2.5,
            "width": -1.0,
            "root_fill": 0.5,
            "growth_rate": 1.2
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_trait_data(raw_traits)
        
        assert cleaned == raw_traits
        assert len(cleaned) == 4
    
    def test_validate_and_recover_trait_data_mixed(self):
        """Test trait data validation with mixed valid/invalid data."""
        raw_traits = {
            "length": 2.5,          # Valid
            "width": "invalid",     # Invalid - not convertible
            "root_fill": "1.5",     # Valid - string convertible to float
            "growth_rate": None,    # Invalid - None
            123: "numeric_key",     # Invalid - non-string key
            "extreme": 50.0         # Invalid - outside reasonable range
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_trait_data(raw_traits)
        
        assert cleaned["length"] == 2.5
        assert cleaned["root_fill"] == 1.5
        assert "width" not in cleaned
        assert "growth_rate" not in cleaned
        assert 123 not in cleaned
        assert "extreme" not in cleaned
        assert len(cleaned) == 2
    
    def test_validate_and_recover_trait_data_empty(self):
        """Test trait data validation with no valid data."""
        raw_traits = {
            "invalid1": "not_a_number",
            "invalid2": None,
            "invalid3": []
        }
        
        with pytest.raises(InsufficientTraitDataError) as exc_info:
            ErrorRecoveryManager.validate_and_recover_trait_data(raw_traits)
        
        assert "No valid trait data found" in str(exc_info.value)
        assert exc_info.value.error_code == "INSUFFICIENT_TRAIT_DATA"
    
    def test_validate_and_recover_trait_data_not_dict(self):
        """Test trait data validation with non-dictionary input."""
        raw_traits = "not_a_dictionary"
        
        with pytest.raises(InsufficientTraitDataError) as exc_info:
            ErrorRecoveryManager.validate_and_recover_trait_data(raw_traits)
        
        assert "must be a dictionary" in str(exc_info.value)
    
    def test_validate_and_recover_growing_conditions_valid(self):
        """Test growing conditions validation with valid data."""
        raw_conditions = {
            "environment": "outdoor",
            "space_available": 5.0,
            "experience_level": "advanced",
            "available_time": "high",
            "climate_zone": "tropical"
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_growing_conditions(raw_conditions)
        
        assert cleaned["environment"] == "outdoor"
        assert cleaned["space_available"] == 5.0
        assert cleaned["experience_level"] == "advanced"
        assert cleaned["available_time"] == "high"
        assert cleaned["climate_zone"] == "tropical"
        assert "recovery_applied" not in cleaned
    
    def test_validate_and_recover_growing_conditions_invalid(self):
        """Test growing conditions validation with invalid data."""
        raw_conditions = {
            "environment": "invalid_env",
            "space_available": "not_a_number",
            "experience_level": "expert",  # Invalid value
            "available_time": None,
            "climate_zone": ""
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_growing_conditions(raw_conditions)
        
        # Check defaults were applied
        assert cleaned["environment"] == "indoor"
        assert cleaned["space_available"] == 2.0
        assert cleaned["experience_level"] == "intermediate"
        assert cleaned["available_time"] == "medium"
        assert cleaned["climate_zone"] == "temperate"
        
        # Check recovery information
        assert cleaned["recovery_applied"] is True
        assert "recovery_details" in cleaned
        assert len(cleaned["recovery_details"]) > 0
    
    def test_validate_and_recover_growing_conditions_partial(self):
        """Test growing conditions validation with partial data."""
        raw_conditions = {
            "environment": "greenhouse",
            "space_available": 10.0
            # Missing other fields
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_growing_conditions(raw_conditions)
        
        # Valid fields preserved
        assert cleaned["environment"] == "greenhouse"
        assert cleaned["space_available"] == 10.0
        
        # Missing fields get defaults
        assert cleaned["experience_level"] == "intermediate"
        assert cleaned["available_time"] == "medium"
        assert cleaned["climate_zone"] == "temperate"
    
    def test_validate_and_recover_growing_conditions_not_dict(self):
        """Test growing conditions validation with non-dictionary input."""
        raw_conditions = ["not", "a", "dictionary"]
        
        with pytest.raises(InvalidGrowingConditionsError) as exc_info:
            ErrorRecoveryManager.validate_and_recover_growing_conditions(raw_conditions)
        
        assert "must be a dictionary" in str(exc_info.value)
        assert exc_info.value.error_code == "INVALID_GROWING_CONDITIONS"
    
    def test_validate_and_recover_growing_conditions_extreme_values(self):
        """Test growing conditions validation with extreme values."""
        raw_conditions = {
            "environment": "OUTDOOR",  # Case insensitive
            "space_available": -5.0,   # Negative space
            "experience_level": "BEGINNER",  # Case insensitive
            "available_time": "LOW",   # Case insensitive
            "climate_zone": "   desert   "  # Whitespace
        }
        
        cleaned = ErrorRecoveryManager.validate_and_recover_growing_conditions(raw_conditions)
        
        assert cleaned["environment"] == "outdoor"  # Converted to lowercase
        assert cleaned["space_available"] == 2.0    # Default for invalid negative
        assert cleaned["experience_level"] == "beginner"  # Converted to lowercase
        assert cleaned["available_time"] == "low"   # Converted to lowercase
        assert cleaned["climate_zone"] == "desert"  # Whitespace stripped
        
        # Should have recovery info for space_available
        assert cleaned["recovery_applied"] is True
        assert "space_available" in cleaned["recovery_details"]


# Integration tests for error scenarios
class TestErrorIntegration:
    """Integration tests for error handling in realistic scenarios."""
    
    def test_complete_error_recovery_workflow(self):
        """Test complete error recovery workflow from invalid input to fallback output."""
        # Start with completely invalid input
        invalid_traits = {
            "length": "not_a_number",
            "width": None,
            "invalid_trait": 999.0
        }
        
        invalid_conditions = {
            "environment": "space_station",
            "space_available": "huge",
            "experience_level": "godlike"
        }
        
        # Attempt trait recovery
        try:
            cleaned_traits = ErrorRecoveryManager.validate_and_recover_trait_data(invalid_traits)
        except InsufficientTraitDataError:
            # Use fallback trait analysis
            fallback_traits = ErrorRecoveryManager.get_fallback_trait_analysis(
                "error_genotype", {}
            )
            assert fallback_traits["fallback_used"] is True
        
        # Attempt conditions recovery
        cleaned_conditions = ErrorRecoveryManager.validate_and_recover_growing_conditions(
            invalid_conditions
        )
        assert cleaned_conditions["recovery_applied"] is True
        
        # Generate fallback recommendations
        fallback_recommendations = ErrorRecoveryManager.get_fallback_recommendations(
            "error_genotype"
        )
        assert fallback_recommendations["fallback_used"] is True
        assert fallback_recommendations["confidence_level"] == "low"
    
    def test_partial_error_recovery(self):
        """Test error recovery when some data is valid."""
        # Partially valid traits
        mixed_traits = {
            "length": 2.0,      # Valid
            "width": "invalid", # Invalid
            "root_fill": 1.5    # Valid
        }
        
        # Partially valid conditions
        mixed_conditions = {
            "environment": "indoor",     # Valid
            "space_available": -1.0,     # Invalid
            "experience_level": "advanced"  # Valid
        }
        
        # Recover traits
        cleaned_traits = ErrorRecoveryManager.validate_and_recover_trait_data(mixed_traits)
        assert len(cleaned_traits) == 2  # Only valid traits
        assert cleaned_traits["length"] == 2.0
        assert cleaned_traits["root_fill"] == 1.5
        
        # Recover conditions
        cleaned_conditions = ErrorRecoveryManager.validate_and_recover_growing_conditions(
            mixed_conditions
        )
        assert cleaned_conditions["environment"] == "indoor"  # Valid preserved
        assert cleaned_conditions["space_available"] == 2.0   # Invalid replaced
        assert cleaned_conditions["experience_level"] == "advanced"  # Valid preserved
        assert cleaned_conditions["recovery_applied"] is True


if __name__ == "__main__":
    pytest.main([__file__])