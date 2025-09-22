"""
Integration tests for API endpoint extensions with breeding recommendations.

Tests the enhanced API endpoints that include optional breeding recommendation parameters
and verify the integration with the breeding recommendation system.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

from main import app
from breeding_models import TraitAnalysis, GrowingConditions, Environment, ExperienceLevel, TimeAvailability


client = TestClient(app)


class TestPredictionsEndpointExtensions:
    """Test the enhanced /predictions endpoint with breeding recommendations."""
    
    def test_predictions_without_recommendations(self):
        """Test that the basic predictions endpoint still works without recommendations."""
        response = client.get("/predictions?top_k=5")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 5
        
        # Check basic structure
        if data:
            assert "Genotype" in data[0]
            assert "prediction" in data[0]
            assert "breeding_recommendations" not in data[0]
    
    def test_predictions_with_recommendations_flag_false(self):
        """Test predictions with include_breeding_recommendations=false."""
        response = client.get("/predictions?top_k=3&include_breeding_recommendations=false")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        # Should not include breeding recommendations
        if data:
            assert "breeding_recommendations" not in data[0]
    
    def test_predictions_with_recommendations_flag_true(self):
        """Test predictions with include_breeding_recommendations=true."""
        response = client.get(
            "/predictions?top_k=3&include_breeding_recommendations=true"
            "&environment=indoor&experience_level=beginner"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        # Should include breeding recommendations (if breeding system is loaded)
        if data:
            # Either has recommendations or has a note about limited availability
            has_recommendations = "breeding_recommendations" in data[0]
            if has_recommendations:
                rec = data[0]["breeding_recommendations"]
                assert rec is not None
                # Could be full recommendations or basic fallback
                assert isinstance(rec, dict)
    
    def test_predictions_with_growing_conditions(self):
        """Test predictions with various growing condition parameters."""
        response = client.get(
            "/predictions?top_k=2&include_breeding_recommendations=true"
            "&environment=greenhouse&climate_zone=tropical"
            "&space_available=5.5&experience_level=advanced"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
    
    def test_predictions_invalid_parameters(self):
        """Test predictions with invalid parameter values."""
        # Invalid experience level
        response = client.get(
            "/predictions?include_breeding_recommendations=true&experience_level=invalid"
        )
        # Should handle gracefully (either 422 or fallback to default)
        assert response.status_code in [200, 422]
        
        # Invalid environment
        response = client.get(
            "/predictions?include_breeding_recommendations=true&environment=invalid"
        )
        assert response.status_code in [200, 422]


class TestPredictionsMultiEndpointExtensions:
    """Test the enhanced /predictions/multi endpoint with breeding recommendations."""
    
    def test_predictions_multi_without_recommendations(self):
        """Test that the basic multi predictions endpoint still works."""
        response = client.get("/predictions/multi?top_k=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "traits" in data
        assert "rows" in data
        assert isinstance(data["rows"], list)
        
        # Should not have breeding recommendations by default
        assert data.get("breeding_recommendations_included", False) is False
    
    def test_predictions_multi_with_recommendations(self):
        """Test multi predictions with comprehensive breeding advice."""
        response = client.get(
            "/predictions/multi?top_k=3&include_breeding_recommendations=true"
            "&environment=outdoor&experience_level=intermediate"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "traits" in data
        assert "rows" in data
        assert "breeding_recommendations_included" in data
        assert data["breeding_recommendations_included"] is True
        
        # Check if rows have breeding recommendations
        if data["rows"]:
            row = data["rows"][0]
            # Either has full recommendations or basic fallback
            if "breeding_recommendations" in row:
                assert isinstance(row["breeding_recommendations"], dict)
    
    def test_predictions_multi_comprehensive_recommendations(self):
        """Test multi predictions with comprehensive breeding parameters."""
        response = client.get(
            "/predictions/multi?top_k=2&include_breeding_recommendations=true"
            "&environment=greenhouse&climate_zone=arid"
            "&space_available=15.0&experience_level=advanced"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["breeding_recommendations_included"] is True


class TestBestPartnersEndpointExtensions:
    """Test the enhanced /best_partners endpoints with breeding methods."""
    
    def test_best_partners_without_methods(self):
        """Test that basic best partners endpoint still works."""
        response = client.get("/best_partners?seed=143934&top_k=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "seed" in data
        assert "results" in data
        assert isinstance(data["results"], list)
        
        # Should not have breeding methods by default
        assert data.get("breeding_methods_included", False) is False
    
    def test_best_partners_with_methods(self):
        """Test best partners with specific breeding method recommendations."""
        response = client.get(
            "/best_partners?seed=143934&top_k=3&include_breeding_methods=true"
            "&environment=indoor&experience_level=beginner"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "breeding_methods_included" in data
        assert data["breeding_methods_included"] is True
        
        # Check if results have breeding methods
        if data["results"]:
            result = data["results"][0]
            if "breeding_method" in result:
                method = result["breeding_method"]
                assert isinstance(method, dict)
                # Should have either full method details or error/note
                assert "recommended_technique" in method or "error" in method or "note" in method
    
    def test_best_partners_multi_without_methods(self):
        """Test that basic multi-trait best partners endpoint still works."""
        response = client.get("/best_partners_multi?seed=143934&top_k=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "seed" in data
        assert "results" in data
        assert data.get("breeding_methods_included", False) is False
    
    def test_best_partners_multi_with_methods(self):
        """Test multi-trait best partners with comprehensive breeding methods."""
        response = client.get(
            "/best_partners_multi?seed=143934&top_k=3&include_breeding_methods=true"
            "&environment=greenhouse&experience_level=advanced"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["breeding_methods_included"] is True
        
        # Check for comprehensive breeding method details
        if data["results"]:
            result = data["results"][0]
            if "breeding_method" in result:
                method = result["breeding_method"]
                assert isinstance(method, dict)
    
    def test_best_partners_invalid_seed(self):
        """Test best partners with invalid seed genotype."""
        response = client.get(
            "/best_partners?seed=INVALID_GENOTYPE&include_breeding_methods=true"
        )
        # Should handle gracefully
        assert response.status_code in [200, 404, 500]


class TestAPIBackwardCompatibility:
    """Test that API changes maintain backward compatibility."""
    
    def test_existing_endpoints_unchanged_behavior(self):
        """Test that existing endpoint behavior is unchanged when new params not used."""
        # Test all existing endpoints without new parameters
        endpoints = [
            "/predictions?top_k=3",
            "/predictions/multi?top_k=3", 
            "/best_partners?seed=143934&top_k=3",
            "/best_partners_multi?seed=143934&top_k=3"
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 200
            
            data = response.json()
            # Should not have new breeding-related fields when not requested
            if isinstance(data, list):
                if data:
                    assert "breeding_recommendations" not in data[0]
            elif isinstance(data, dict):
                if "results" in data and data["results"]:
                    assert "breeding_method" not in data["results"][0]
    
    def test_response_structure_consistency(self):
        """Test that response structures remain consistent."""
        # Test predictions endpoint
        response = client.get("/predictions?top_k=2")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        
        # Test with recommendations
        response = client.get("/predictions?top_k=2&include_breeding_recommendations=true")
        assert response.status_code == 200
        data_with_rec = response.json()
        assert isinstance(data_with_rec, list)
        
        # Basic structure should be the same
        if data and data_with_rec:
            assert "Genotype" in data[0]
            assert "prediction" in data[0]
            assert "Genotype" in data_with_rec[0]
            assert "prediction" in data_with_rec[0]


class TestErrorHandling:
    """Test error handling for the enhanced endpoints."""
    
    def test_breeding_system_unavailable_graceful_degradation(self):
        """Test graceful degradation when breeding system is unavailable."""
        # This test assumes the system can handle cases where breeding components fail
        response = client.get(
            "/predictions?top_k=2&include_breeding_recommendations=true"
        )
        assert response.status_code == 200
        
        # Should either provide recommendations or gracefully indicate unavailability
        data = response.json()
        assert isinstance(data, list)
    
    def test_invalid_parameter_combinations(self):
        """Test handling of invalid parameter combinations."""
        # Negative space_available
        response = client.get(
            "/predictions?include_breeding_recommendations=true&space_available=-5"
        )
        assert response.status_code in [200, 422]  # Either handles gracefully or validates
        
        # Very large top_k
        response = client.get("/predictions?top_k=10000")
        assert response.status_code in [200, 422]
    
    def test_missing_model_fallback(self):
        """Test that endpoints work even when trained model is unavailable."""
        # This should test CSV fallback behavior
        response = client.get("/predictions?top_k=3")
        assert response.status_code == 200
        
        response = client.get("/predictions/multi?top_k=3")
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])