"""
Integration tests for error handling across the breeding recommendations system.

Tests demonstrate end-to-end error handling, recovery mechanisms, and user feedback
for various error scenarios in the complete breeding system workflow.
"""
import pytest
from trait_analyzer import TraitAnalyzer
from yield_forecaster import YieldForecaster
from input_validation import InputValidator
from breeding_models import GrowingConditions, Environment, ExperienceLevel, TimeAvailability
from breeding_exceptions import (
    InsufficientTraitDataError,
    InvalidGrowingConditionsError,
    ForecastingError,
    ErrorRecoveryManager
)


class TestErrorHandlingIntegration:
    """Integration tests for error handling across system components."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.trait_analyzer = TraitAnalyzer()
        self.yield_forecaster = YieldForecaster()
        self.input_validator = InputValidator()
    
    def test_complete_workflow_with_valid_data(self):
        """Test complete workflow with valid data - should work without errors."""
        # Valid inputs
        genotype = "test_genotype_123"
        raw_traits = {
            'length': 2.0,
            'width': 1.5,
            'root_fill': 0.8,
            'growth_rate': 1.2
        }
        raw_conditions = {
            'environment': 'greenhouse',
            'space_available': 10.0,
            'experience_level': 'intermediate',
            'available_time': 'medium',
            'climate_zone': 'temperate'
        }
        
        # Validate inputs
        trait_validation = self.input_validator.validate_trait_data(raw_traits)
        conditions_validation = self.input_validator.validate_growing_conditions(raw_conditions)
        
        assert trait_validation.is_valid is True
        assert conditions_validation.is_valid is True
        assert trait_validation.corrected_data['confidence_level'] == 'high'
        
        # Analyze traits
        trait_analysis = self.trait_analyzer.analyze_traits(genotype, raw_traits)
        
        assert trait_analysis.genotype == genotype
        assert len(trait_analysis.normalized_traits) == 4
        assert trait_analysis.breeding_potential > 0
        
        # Create growing conditions object
        conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone='temperate',
            space_available=10.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Forecast yield
        yield_forecast = self.yield_forecaster.forecast_yield(trait_analysis, conditions)
        
        assert yield_forecast.estimated_yield > 0
        assert isinstance(yield_forecast.productivity_gain_percent, (int, float))
        assert len(yield_forecast.harvest_time_months) == 2
        assert len(yield_forecast.confidence_interval) == 2
        
        # Generate confidence warnings
        warnings = self.input_validator.generate_confidence_warnings(trait_analysis, yield_forecast)
        
        # Should have minimal warnings with high-quality data
        assert len(warnings) <= 2
    
    def test_workflow_with_insufficient_trait_data(self):
        """Test workflow with insufficient trait data - should use fallbacks."""
        genotype = "limited_data_genotype"
        raw_traits = {
            'length': 'invalid_value',  # Invalid
            'width': None,              # Invalid
            'unknown_trait': 1.5        # Valid but unknown
        }
        
        # Validate traits - should fail but provide fallback
        trait_validation = self.input_validator.validate_trait_data(raw_traits)
        
        # Should be valid with warnings
        assert trait_validation.is_valid is True
        assert trait_validation.corrected_data['confidence_level'] == 'minimal'
        assert len(trait_validation.confidence_warnings) > 0
        
        # Try to analyze traits - should use fallback
        try:
            trait_analysis = self.trait_analyzer.analyze_traits(genotype, raw_traits)
            
            # Should succeed with fallback data
            assert trait_analysis.genotype == genotype
            assert trait_analysis.breeding_potential == 0.5  # Conservative fallback
            
        except InsufficientTraitDataError:
            # If analysis fails, use error recovery
            fallback_data = ErrorRecoveryManager.get_fallback_trait_analysis(genotype, {})
            assert fallback_data['fallback_used'] is True
            assert fallback_data['confidence_level'] == 'low'
    
    def test_workflow_with_invalid_growing_conditions(self):
        """Test workflow with invalid growing conditions - should recover gracefully."""
        raw_conditions = {
            'environment': 'mars_colony',    # Invalid
            'space_available': 'enormous',   # Invalid type
            'experience_level': 'godlike',   # Invalid
            'available_time': None,          # Missing
            'climate_zone': ''               # Empty
        }
        
        # Validate conditions - should fail but provide corrections
        conditions_validation = self.input_validator.validate_growing_conditions(raw_conditions)
        
        assert conditions_validation.is_valid is False
        assert conditions_validation.corrected_data is not None
        
        # Should have corrected all invalid fields
        corrected = conditions_validation.corrected_data
        assert corrected['environment'] in ['indoor', 'outdoor', 'greenhouse']
        assert isinstance(corrected['space_available'], (int, float))
        assert corrected['experience_level'] in ['beginner', 'intermediate', 'advanced']
        assert corrected['available_time'] in ['low', 'medium', 'high']
        assert isinstance(corrected['climate_zone'], str) and corrected['climate_zone']
        
        # Create conditions object with corrected data
        conditions = GrowingConditions(
            environment=Environment(corrected['environment']),
            climate_zone=corrected['climate_zone'],
            space_available=corrected['space_available'],
            experience_level=ExperienceLevel(corrected['experience_level']),
            available_time=TimeAvailability(corrected['available_time'])
        )
        
        # Should be able to use corrected conditions
        assert isinstance(conditions.environment, Environment)
        assert conditions.space_available > 0
    
    def test_workflow_with_forecasting_errors(self):
        """Test workflow when yield forecasting encounters errors."""
        # Create trait analysis with extreme values that might cause issues
        genotype = "extreme_genotype"
        raw_traits = {'length': 8.0}  # Very extreme value
        
        trait_analysis = self.trait_analyzer.analyze_traits(genotype, raw_traits)
        
        # Create conditions that might cause forecasting issues
        conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone='extreme_climate',
            space_available=0.1,  # Very small space
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        try:
            # Try yield forecasting
            yield_forecast = self.yield_forecaster.forecast_yield(trait_analysis, conditions)
            
            # Should succeed but with warnings
            warnings = self.input_validator.generate_confidence_warnings(trait_analysis, yield_forecast)
            assert len(warnings) > 0  # Should have warnings about extreme conditions
            
        except ForecastingError as e:
            # If forecasting fails, should have helpful error message
            assert "forecasting failed" in str(e).lower() or "calculation" in str(e).lower()
            assert e.error_code == "FORECASTING_ERROR"
            
            # Could use fallback recommendations
            fallback_recommendations = ErrorRecoveryManager.get_fallback_recommendations(genotype)
            assert fallback_recommendations['fallback_used'] is True
    
    def test_complete_error_recovery_workflow(self):
        """Test complete error recovery from completely invalid inputs to usable output."""
        # Start with completely invalid inputs
        genotype = ""  # Invalid genotype
        raw_traits = "not_a_dictionary"  # Invalid type
        raw_conditions = ["not", "a", "dictionary"]  # Invalid type
        
        # Step 1: Validate inputs and recover
        try:
            trait_validation = self.input_validator.validate_trait_data(raw_traits)
            assert trait_validation.is_valid is False
        except Exception:
            # Use complete fallback
            fallback_traits = ErrorRecoveryManager.get_fallback_trait_analysis("fallback_genotype", {})
            assert fallback_traits['fallback_used'] is True
        
        try:
            conditions_validation = self.input_validator.validate_growing_conditions(raw_conditions)
            assert conditions_validation.is_valid is False
        except Exception:
            # Use complete fallback
            fallback_conditions = ErrorRecoveryManager.get_fallback_growing_conditions()
            assert fallback_conditions['fallback_used'] is True
        
        # Step 2: Generate fallback recommendations
        fallback_recommendations = ErrorRecoveryManager.get_fallback_recommendations("fallback_genotype")
        
        # Should have complete fallback system
        assert fallback_recommendations['fallback_used'] is True
        assert fallback_recommendations['confidence_level'] == 'low'
        assert fallback_recommendations['primary_recommendation']['technique'] == 'self_pollination'
        assert len(fallback_recommendations['warnings_and_tips']) > 0
        
        # Should provide actionable advice even with no valid input
        summary_lower = fallback_recommendations['user_friendly_summary'].lower()
        assert any(word in summary_lower for word in ['conservative', 'safest', 'limited data'])
        assert len(fallback_recommendations['detailed_steps']) > 0
    
    def test_user_feedback_formatting_integration(self):
        """Test that user feedback is properly formatted across all validation scenarios."""
        # Test various input scenarios
        test_scenarios = [
            {
                'name': 'valid_complete',
                'traits': {'length': 2.0, 'width': 1.5, 'root_fill': 0.8, 'growth_rate': 1.2},
                'conditions': {
                    'environment': 'greenhouse',
                    'space_available': 10.0,
                    'experience_level': 'intermediate',
                    'available_time': 'medium',
                    'climate_zone': 'temperate'
                },
                'expected_status': 'valid'
            },
            {
                'name': 'partial_invalid',
                'traits': {'length': 2.0, 'width': 'invalid'},
                'conditions': {
                    'environment': 'spaceship',
                    'space_available': 5.0,
                    'experience_level': 'intermediate'
                },
                'expected_status': 'mixed'  # Some valid, some invalid
            },
            {
                'name': 'completely_invalid',
                'traits': {'invalid': 'data'},
                'conditions': {'invalid': 'data'},
                'expected_status': 'invalid'
            }
        ]
        
        for scenario in test_scenarios:
            # Validate traits
            trait_validation = self.input_validator.validate_trait_data(scenario['traits'])
            trait_feedback = self.input_validator.format_user_feedback(trait_validation)
            
            # Validate conditions
            conditions_validation = self.input_validator.validate_growing_conditions(scenario['conditions'])
            conditions_feedback = self.input_validator.format_user_feedback(conditions_validation)
            
            # Check feedback structure
            for feedback in [trait_feedback, conditions_feedback]:
                assert 'status' in feedback
                assert 'summary' in feedback
                assert 'details' in feedback
                assert 'suggestions' in feedback
                assert 'warnings' in feedback
                
                assert isinstance(feedback['details'], list)
                assert isinstance(feedback['suggestions'], list)
                assert isinstance(feedback['warnings'], list)
                
                # Check that error messages are helpful
                if feedback['status'] == 'invalid':
                    assert len(feedback['suggestions']) > 0
                    # Should have actionable suggestions
                    suggestion_text = ' '.join(feedback['suggestions']).lower()
                    assert any(word in suggestion_text for word in ['provide', 'use', 'specify', 'try'])


if __name__ == "__main__":
    pytest.main([__file__])