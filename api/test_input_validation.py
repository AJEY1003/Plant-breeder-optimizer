"""
Unit tests for input validation and user feedback system.

Tests cover comprehensive input validation, helpful error messages,
and confidence warnings for the breeding recommendations system.
"""
import pytest
from typing import Dict, Any
from input_validation import (
    InputValidator,
    ValidationResult,
    ValidationMessage,
    ValidationSeverity
)
from breeding_models import TraitAnalysis, YieldForecast


class TestInputValidator:
    """Test the InputValidator class and its validation methods."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = InputValidator()
    
    def test_validate_growing_conditions_valid_complete(self):
        """Test validation with complete valid growing conditions."""
        conditions = {
            'environment': 'outdoor',
            'space_available': 5.0,
            'experience_level': 'advanced',
            'available_time': 'high',
            'climate_zone': 'tropical'
        }
        
        result = self.validator.validate_growing_conditions(conditions)
        
        assert result.is_valid is True
        assert len([msg for msg in result.messages if msg.severity == ValidationSeverity.ERROR]) == 0
        assert result.corrected_data['environment'] == 'outdoor'
        assert result.corrected_data['space_available'] == 5.0
        assert result.corrected_data['experience_level'] == 'advanced'
        assert result.corrected_data['available_time'] == 'high'
        assert result.corrected_data['climate_zone'] == 'tropical'
    
    def test_validate_growing_conditions_empty_dict(self):
        """Test validation with empty dictionary (all defaults)."""
        conditions = {}
        
        result = self.validator.validate_growing_conditions(conditions)
        
        assert result.is_valid is True
        # Should have info messages for all defaults
        info_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.INFO]
        assert len(info_messages) >= 4  # At least 4 default values set
        
        # Check defaults
        assert result.corrected_data['environment'] == 'indoor'
        assert result.corrected_data['space_available'] == 2.0
        assert result.corrected_data['experience_level'] == 'intermediate'
        assert result.corrected_data['available_time'] == 'medium'
        assert result.corrected_data['climate_zone'] == 'temperate'
    
    def test_validate_growing_conditions_invalid_types(self):
        """Test validation with invalid data types."""
        conditions = {
            'environment': 123,  # Should be string
            'space_available': 'huge',  # Should be number
            'experience_level': ['advanced'],  # Should be string
            'available_time': None,  # Will use default
            'climate_zone': {}  # Should be string
        }
        
        result = self.validator.validate_growing_conditions(conditions)
        
        assert result.is_valid is False
        error_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.ERROR]
        assert len(error_messages) >= 3  # At least 3 type errors
        
        # Should still provide corrected values
        assert result.corrected_data['environment'] == 'indoor'  # Default fallback
        assert result.corrected_data['space_available'] == 2.0   # Default fallback
        assert result.corrected_data['experience_level'] == 'intermediate'  # Default fallback
    
    def test_validate_growing_conditions_not_dict(self):
        """Test validation with non-dictionary input."""
        conditions = "not a dictionary"
        
        result = self.validator.validate_growing_conditions(conditions)
        
        assert result.is_valid is False
        assert len(result.messages) == 1
        assert result.messages[0].severity == ValidationSeverity.ERROR
        assert "dictionary" in result.messages[0].message.lower()
    
    def test_validate_environment_valid_values(self):
        """Test environment validation with valid values."""
        for env in ['indoor', 'outdoor', 'greenhouse']:
            result = self.validator._validate_environment(env)
            assert result.is_valid is True
            assert result.corrected_data['environment'] == env
    
    def test_validate_environment_case_insensitive(self):
        """Test environment validation is case insensitive."""
        result = self.validator._validate_environment('OUTDOOR')
        assert result.is_valid is True
        assert result.corrected_data['environment'] == 'outdoor'
    
    def test_validate_environment_fuzzy_matching(self):
        """Test environment validation with fuzzy matching."""
        test_cases = [
            ('inside', 'indoor'),
            ('house', 'indoor'),
            ('outside', 'outdoor'),
            ('garden', 'outdoor'),
            ('glasshouse', 'greenhouse')
        ]
        
        for input_val, expected in test_cases:
            result = self.validator._validate_environment(input_val)
            assert result.is_valid is False  # Invalid but corrected
            assert result.corrected_data['environment'] == expected
    
    def test_validate_space_available_valid_ranges(self):
        """Test space validation with valid ranges."""
        test_cases = [0.5, 1.0, 2.5, 10.0, 50.0]
        
        for space in test_cases:
            result = self.validator._validate_space_available(space)
            assert result.is_valid is True
            assert result.corrected_data['space_available'] == space
    
    def test_validate_space_available_warnings(self):
        """Test space validation warnings for unusual values."""
        # Very small space
        result = self.validator._validate_space_available(0.3)
        assert result.is_valid is True
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert len(warning_messages) == 1
        assert "small space" in warning_messages[0].message.lower()
        
        # Very large space
        result = self.validator._validate_space_available(100.0)
        assert result.is_valid is True
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert len(warning_messages) == 1
        assert "large space" in warning_messages[0].message.lower()
    
    def test_validate_space_available_invalid_values(self):
        """Test space validation with invalid values."""
        # Negative space
        result = self.validator._validate_space_available(-1.0)
        assert result.is_valid is False
        assert "too small" in result.messages[0].message.lower()
        
        # Extremely large space
        result = self.validator._validate_space_available(2000.0)
        assert result.is_valid is False
        assert "unusually large" in result.messages[0].message.lower()
        
        # Non-numeric
        result = self.validator._validate_space_available("big")
        assert result.is_valid is False
        assert "must be a number" in result.messages[0].message.lower()
    
    def test_validate_experience_level_valid_values(self):
        """Test experience level validation with valid values."""
        for level in ['beginner', 'intermediate', 'advanced']:
            result = self.validator._validate_experience_level(level)
            assert result.is_valid is True
            assert result.corrected_data['experience_level'] == level
    
    def test_validate_experience_level_fuzzy_matching(self):
        """Test experience level validation with fuzzy matching."""
        test_cases = [
            ('novice', 'beginner'),
            ('new', 'beginner'),
            ('expert', 'advanced'),
            ('pro', 'advanced'),
            ('skilled', 'advanced')
        ]
        
        for input_val, expected in test_cases:
            result = self.validator._validate_experience_level(input_val)
            assert result.is_valid is False  # Invalid but corrected
            assert result.corrected_data['experience_level'] == expected
    
    def test_validate_available_time_valid_values(self):
        """Test time availability validation with valid values."""
        for time_val in ['low', 'medium', 'high']:
            result = self.validator._validate_available_time(time_val)
            assert result.is_valid is True
            assert result.corrected_data['available_time'] == time_val
    
    def test_validate_available_time_fuzzy_matching(self):
        """Test time availability validation with fuzzy matching."""
        test_cases = [
            ('little', 'low'),
            ('busy', 'low'),
            ('plenty', 'high'),
            ('flexible', 'high')
        ]
        
        for input_val, expected in test_cases:
            result = self.validator._validate_available_time(input_val)
            assert result.is_valid is False  # Invalid but corrected
            assert result.corrected_data['available_time'] == expected
    
    def test_validate_climate_zone_recognition(self):
        """Test climate zone validation and recognition."""
        test_cases = [
            ('tropical rainforest', 'tropical'),
            ('hot desert', 'arid'),
            ('temperate continental', 'temperate'),
            ('mediterranean climate', 'mediterranean')
        ]
        
        for input_val, expected_category in test_cases:
            result = self.validator._validate_climate_zone(input_val)
            assert result.is_valid is True
            assert result.corrected_data['climate_zone'] == input_val
            
            # Check if categorization message is present
            info_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.INFO]
            assert any(expected_category in msg.message for msg in info_messages)
    
    def test_validate_climate_zone_unrecognized(self):
        """Test climate zone validation with unrecognized zones."""
        result = self.validator._validate_climate_zone('alien planet climate')
        assert result.is_valid is True  # Still valid, just unrecognized
        assert result.corrected_data['climate_zone'] == 'alien planet climate'
        
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert len(warning_messages) == 1
        assert "unrecognized" in warning_messages[0].message.lower()
    
    def test_validate_trait_data_valid_complete(self):
        """Test trait data validation with complete valid data."""
        traits = {
            'length': 2.5,
            'width': 1.0,
            'root_fill': -0.5,
            'growth_rate': 1.2
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True
        assert result.corrected_data['confidence_level'] == 'high'
        assert result.corrected_data['trait_count'] == 4
        assert result.corrected_data['traits'] == traits
        
        # Should have info message about high confidence
        info_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.INFO]
        assert any("high confidence" in msg.message.lower() for msg in info_messages)
    
    def test_validate_trait_data_medium_confidence(self):
        """Test trait data validation with medium confidence data."""
        traits = {
            'length': 2.5,
            'width': 1.0,
            'root_fill': -0.5
            # Missing growth_rate for high confidence
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True
        assert result.corrected_data['confidence_level'] == 'medium'
        assert result.corrected_data['trait_count'] == 3
        
        # Should have warning about medium confidence
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert any("medium confidence" in msg.message.lower() for msg in warning_messages)
        
        # Should have confidence warning
        assert len(result.confidence_warnings) > 0
        assert any("medium confidence" in warning.lower() for warning in result.confidence_warnings)
    
    def test_validate_trait_data_low_confidence(self):
        """Test trait data validation with low confidence data."""
        traits = {
            'length': 2.5,
            'width': 1.0
            # Missing root_fill and growth_rate
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True
        assert result.corrected_data['confidence_level'] == 'low'
        assert result.corrected_data['trait_count'] == 2
        
        # Should have warning about low confidence
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert any("low confidence" in msg.message.lower() for msg in warning_messages)
        
        # Should have confidence warning
        assert len(result.confidence_warnings) > 0
        assert any("low confidence" in warning.lower() for warning in result.confidence_warnings)
    
    def test_validate_trait_data_minimal_confidence(self):
        """Test trait data validation with minimal data."""
        traits = {
            'length': 2.5
            # Only one trait
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True
        assert result.corrected_data['confidence_level'] == 'minimal'
        assert result.corrected_data['trait_count'] == 1
        
        # Should have warning about minimal confidence
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert any("minimal" in msg.message.lower() for msg in warning_messages)
        
        # Should have confidence warning
        assert len(result.confidence_warnings) > 0
        assert any("very low confidence" in warning.lower() for warning in result.confidence_warnings)
    
    def test_validate_trait_data_mixed_valid_invalid(self):
        """Test trait data validation with mixed valid and invalid data."""
        traits = {
            'length': 2.5,          # Valid
            'width': 'invalid',     # Invalid - not convertible
            'root_fill': 1.0,       # Valid
            'extreme': 50.0,        # Invalid - outside range
            123: 'numeric_key'      # Invalid - non-string key
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True  # Still valid with some good data
        assert result.corrected_data['trait_count'] == 2  # Only length and root_fill
        assert 'length' in result.corrected_data['traits']
        assert 'root_fill' in result.corrected_data['traits']
        assert 'width' not in result.corrected_data['traits']
        
        # Should have warning about invalid data
        warning_messages = [msg for msg in result.messages if msg.severity == ValidationSeverity.WARNING]
        assert any("invalid trait data ignored" in msg.message.lower() for msg in warning_messages)
    
    def test_validate_trait_data_extreme_values(self):
        """Test trait data validation with extreme but valid values."""
        traits = {
            'length': 5.0,   # Extreme but within range
            'width': -4.5    # Extreme but within range
        }
        
        result = self.validator.validate_trait_data(traits)
        
        assert result.is_valid is True
        assert len(result.confidence_warnings) >= 2  # Should warn about both extreme values
        
        # Check that at least some warnings are about extreme values
        extreme_warnings = [w for w in result.confidence_warnings if "extreme" in w.lower()]
        assert len(extreme_warnings) >= 2  # Should have warnings for both extreme values
    
    def test_validate_trait_data_empty(self):
        """Test trait data validation with empty data."""
        result = self.validator.validate_trait_data({})
        
        assert result.is_valid is False
        assert len(result.messages) == 1
        assert "no trait data provided" in result.messages[0].message.lower()
    
    def test_validate_trait_data_not_dict(self):
        """Test trait data validation with non-dictionary input."""
        result = self.validator.validate_trait_data("not a dictionary")
        
        assert result.is_valid is False
        assert "dictionary" in result.messages[0].message.lower()
    
    def test_generate_confidence_warnings_trait_analysis(self):
        """Test confidence warning generation for trait analysis."""
        # Create trait analysis with limited data
        trait_analysis = TraitAnalysis(
            genotype="test_genotype",
            normalized_traits={'length': 2.0},  # Only one trait
            composite_score=0.5,
            breeding_potential=0.2,  # Low potential
            dominant_traits=[],
            improvement_areas=['width', 'root_fill']
        )
        
        # Create yield forecast with high uncertainty
        yield_forecast = YieldForecast(
            estimated_yield=1.0,
            productivity_gain_percent=-25.0,  # Negative gain
            harvest_time_months=(2.0, 5.0),  # Wide range
            confidence_interval=(0.3, 1.7),  # High uncertainty
            assumptions=["Limited data"]
        )
        
        warnings = self.validator.generate_confidence_warnings(trait_analysis, yield_forecast)
        
        assert len(warnings) >= 3  # Should have multiple warnings
        
        # Check for specific warning types
        warning_text = ' '.join(warnings).lower()
        assert "limited trait data" in warning_text
        assert "low breeding potential" in warning_text
        assert "productivity decrease" in warning_text
        assert "wide harvest time range" in warning_text or "high uncertainty" in warning_text
    
    def test_generate_confidence_warnings_high_quality(self):
        """Test confidence warning generation with high quality data."""
        # Create trait analysis with complete data
        trait_analysis = TraitAnalysis(
            genotype="test_genotype",
            normalized_traits={'length': 1.0, 'width': 0.5, 'root_fill': 0.8, 'growth_rate': 1.2},
            composite_score=1.0,
            breeding_potential=0.7,  # Good potential
            dominant_traits=['length', 'growth_rate'],
            improvement_areas=[]
        )
        
        # Create yield forecast with low uncertainty
        yield_forecast = YieldForecast(
            estimated_yield=1.5,
            productivity_gain_percent=15.0,  # Positive gain
            harvest_time_months=(3.0, 3.5),  # Narrow range
            confidence_interval=(1.3, 1.7),  # Low uncertainty
            assumptions=["Complete data"]
        )
        
        warnings = self.validator.generate_confidence_warnings(trait_analysis, yield_forecast)
        
        # Should have few or no warnings with high quality data
        assert len(warnings) <= 1
    
    def test_format_user_feedback_valid_input(self):
        """Test user feedback formatting for valid input."""
        messages = [
            ValidationMessage(
                field="environment",
                severity=ValidationSeverity.INFO,
                message="Using default environment",
                suggestion="Specify environment for better results"
            )
        ]
        
        validation_result = ValidationResult(
            is_valid=True,
            messages=messages,
            corrected_data={'environment': 'indoor'},
            confidence_warnings=[]
        )
        
        feedback = self.validator.format_user_feedback(validation_result)
        
        assert feedback["status"] == "valid"
        assert "valid" in feedback["summary"].lower()
        assert len(feedback["details"]) == 1
        assert feedback["details"][0]["field"] == "environment"
        assert feedback["details"][0]["type"] == "info"
        assert len(feedback["suggestions"]) == 1
    
    def test_format_user_feedback_invalid_input(self):
        """Test user feedback formatting for invalid input."""
        messages = [
            ValidationMessage(
                field="space_available",
                severity=ValidationSeverity.ERROR,
                message="Invalid space value",
                suggestion="Provide a positive number",
                corrected_value=2.0
            ),
            ValidationMessage(
                field="environment",
                severity=ValidationSeverity.WARNING,
                message="Unrecognized environment",
                suggestion="Use standard environment types"
            )
        ]
        
        validation_result = ValidationResult(
            is_valid=False,
            messages=messages,
            confidence_warnings=["Low confidence due to errors"]
        )
        
        feedback = self.validator.format_user_feedback(validation_result)
        
        assert feedback["status"] == "invalid"
        assert "failed" in feedback["summary"].lower()
        assert "1 error" in feedback["summary"]
        assert len(feedback["details"]) == 2
        assert len(feedback["warnings"]) == 1
        assert len(feedback["suggestions"]) == 2
        
        # Check error detail has corrected value
        error_detail = next(d for d in feedback["details"] if d["type"] == "error")
        assert "corrected_value" in error_detail
        assert error_detail["corrected_value"] == 2.0


# Integration tests
class TestInputValidationIntegration:
    """Integration tests for input validation with real-world scenarios."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = InputValidator()
    
    def test_complete_validation_workflow_valid(self):
        """Test complete validation workflow with valid inputs."""
        # Valid growing conditions
        conditions = {
            'environment': 'greenhouse',
            'space_available': 10.0,
            'experience_level': 'intermediate',
            'available_time': 'medium',
            'climate_zone': 'temperate continental'
        }
        
        # Valid trait data
        traits = {
            'length': 2.0,
            'width': 1.5,
            'root_fill': 0.8,
            'growth_rate': 1.1
        }
        
        # Validate conditions
        conditions_result = self.validator.validate_growing_conditions(conditions)
        assert conditions_result.is_valid is True
        
        # Validate traits
        traits_result = self.validator.validate_trait_data(traits)
        assert traits_result.is_valid is True
        assert traits_result.corrected_data['confidence_level'] == 'high'
        
        # Format feedback
        conditions_feedback = self.validator.format_user_feedback(conditions_result)
        traits_feedback = self.validator.format_user_feedback(traits_result)
        
        assert conditions_feedback["status"] == "valid"
        assert traits_feedback["status"] == "valid"
    
    def test_complete_validation_workflow_mixed(self):
        """Test complete validation workflow with mixed valid/invalid inputs."""
        # Partially invalid growing conditions
        conditions = {
            'environment': 'spaceship',  # Invalid
            'space_available': 'medium',  # Invalid type
            'experience_level': 'expert',  # Invalid but correctable
            'available_time': 'high',     # Valid
            'climate_zone': ''            # Invalid empty
        }
        
        # Partially invalid trait data
        traits = {
            'length': 2.0,        # Valid
            'width': 'unknown',   # Invalid
            'root_fill': 100.0,   # Invalid range
            'new_trait': 1.5      # Valid but unknown
        }
        
        # Validate conditions
        conditions_result = self.validator.validate_growing_conditions(conditions)
        assert conditions_result.is_valid is False
        assert conditions_result.corrected_data is not None
        
        # Validate traits
        traits_result = self.validator.validate_trait_data(traits)
        assert traits_result.is_valid is True  # Some valid data remains
        assert traits_result.corrected_data['trait_count'] == 2  # length and new_trait
        
        # Check that warnings and errors are properly categorized
        conditions_feedback = self.validator.format_user_feedback(conditions_result)
        traits_feedback = self.validator.format_user_feedback(traits_result)
        
        assert conditions_feedback["status"] == "invalid"
        assert len(conditions_feedback["suggestions"]) > 0
        
        assert traits_feedback["status"] == "valid"
        assert len(traits_feedback["warnings"]) > 0  # Should warn about ignored data
    
    def test_validation_with_recovery_and_fallbacks(self):
        """Test validation system's recovery and fallback mechanisms."""
        # Completely invalid conditions
        conditions = {
            'environment': 12345,
            'space_available': 'infinite',
            'experience_level': None,
            'available_time': {'high': True},
            'climate_zone': []
        }
        
        # Mostly invalid traits
        traits = {
            'invalid1': 'not_a_number',
            'invalid2': None,
            'length': 2.0,  # Only one valid trait
            'invalid3': [1, 2, 3]
        }
        
        # Validate and check recovery
        conditions_result = self.validator.validate_growing_conditions(conditions)
        traits_result = self.validator.validate_trait_data(traits)
        
        # Should recover with defaults/fallbacks
        assert conditions_result.corrected_data is not None
        assert all(key in conditions_result.corrected_data for key in 
                  ['environment', 'space_available', 'experience_level', 'available_time', 'climate_zone'])
        
        assert traits_result.is_valid is True  # One valid trait is enough
        assert traits_result.corrected_data['trait_count'] == 1
        assert traits_result.corrected_data['confidence_level'] == 'minimal'
        
        # Should have appropriate warnings
        assert len(traits_result.confidence_warnings) > 0


if __name__ == "__main__":
    pytest.main([__file__])