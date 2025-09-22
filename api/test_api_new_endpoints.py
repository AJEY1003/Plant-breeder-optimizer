"""
Tests for new dedicated breeding recommendation endpoints.

Tests the /breeding_advice, /yield_forecast, and /technique_guide endpoints
with various input scenarios and error conditions.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

from main import app


client = TestClient(app)


class TestBreedingAdviceEndpoint:
    """Test the /breeding_advice endpoint for comprehensive recommendations."""
    
    def test_breeding_advice_basic_request(self):
        """Test basic breeding advice request with minimal parameters."""
        request_data = {
            "environment": "outdoor",
            "climate_zone": "temperate",
            "space_available": 10.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        }
        
        response = client.post("/breeding_advice?genotype=143934", json=request_data)
        
        # Should either succeed or indicate system unavailable
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "genotype" in data
            assert "growing_conditions" in data
            assert "breeding_advice" in data
            assert data["genotype"] == "143934"
    
    def test_breeding_advice_all_environments(self):
        """Test breeding advice with different environment types."""
        environments = ["indoor", "outdoor", "greenhouse"]
        
        for env in environments:
            request_data = {
                "environment": env,
                "climate_zone": "temperate",
                "space_available": 5.0,
                "experience_level": "beginner",
                "available_time": "low"
            }
            
            response = client.post("/breeding_advice?genotype=143934", json=request_data)
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert data["growing_conditions"]["environment"] == env
    
    def test_breeding_advice_experience_levels(self):
        """Test breeding advice with different experience levels."""
        experience_levels = ["beginner", "intermediate", "advanced"]
        
        for level in experience_levels:
            request_data = {
                "environment": "outdoor",
                "climate_zone": "temperate",
                "space_available": 10.0,
                "experience_level": level,
                "available_time": "medium"
            }
            
            response = client.post("/breeding_advice?genotype=143934", json=request_data)
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert data["growing_conditions"]["experience_level"] == level
    
    def test_breeding_advice_invalid_genotype(self):
        """Test breeding advice with invalid genotype."""
        request_data = {
            "environment": "outdoor",
            "climate_zone": "temperate",
            "space_available": 10.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        }
        
        response = client.post("/breeding_advice?genotype=INVALID_GENOTYPE", json=request_data)
        # Should handle gracefully - either 404 or 503 if system unavailable
        assert response.status_code in [404, 503]
    
    def test_breeding_advice_invalid_parameters(self):
        """Test breeding advice with invalid parameter values."""
        # Invalid environment
        request_data = {
            "environment": "invalid_env",
            "climate_zone": "temperate",
            "space_available": 10.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        }
        
        response = client.post("/breeding_advice?genotype=143934", json=request_data)
        assert response.status_code in [422, 503]  # Validation error or system unavailable
        
        # Invalid experience level
        request_data["environment"] = "outdoor"
        request_data["experience_level"] = "invalid_level"
        
        response = client.post("/breeding_advice?genotype=143934", json=request_data)
        assert response.status_code in [422, 503]
    
    def test_breeding_advice_edge_case_values(self):
        """Test breeding advice with edge case parameter values."""
        # Very small space
        request_data = {
            "environment": "indoor",
            "climate_zone": "arctic",
            "space_available": 0.1,
            "experience_level": "beginner",
            "available_time": "low"
        }
        
        response = client.post("/breeding_advice?genotype=143934", json=request_data)
        assert response.status_code in [200, 503]
        
        # Very large space
        request_data["space_available"] = 1000.0
        response = client.post("/breeding_advice?genotype=143934", json=request_data)
        assert response.status_code in [200, 503]


class TestYieldForecastEndpoint:
    """Test the /yield_forecast endpoint for productivity predictions."""
    
    def test_yield_forecast_basic_request(self):
        """Test basic yield forecast request."""
        response = client.get("/yield_forecast?genotype=143934")
        
        # Should either succeed or indicate system unavailable
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "genotype" in data
            assert "growing_conditions" in data
            assert "yield_forecast" in data
            assert "trait_analysis" in data
            assert data["genotype"] == "143934"
    
    def test_yield_forecast_with_all_parameters(self):
        """Test yield forecast with all optional parameters."""
        response = client.get(
            "/yield_forecast?genotype=143934&environment=greenhouse"
            "&climate_zone=tropical&space_available=25.5&baseline_variety=142500"
        )
        
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert data["growing_conditions"]["environment"] == "greenhouse"
            assert data["growing_conditions"]["climate_zone"] == "tropical"
            assert data["growing_conditions"]["space_available"] == 25.5
            
            # Should include baseline comparison
            if "baseline_comparison" in data and data["baseline_comparison"]:
                baseline = data["baseline_comparison"]
                assert "baseline_variety" in baseline or "error" in baseline
    
    def test_yield_forecast_different_environments(self):
        """Test yield forecast with different growing environments."""
        environments = ["indoor", "outdoor", "greenhouse"]
        
        for env in environments:
            response = client.get(f"/yield_forecast?genotype=143934&environment={env}")
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert data["growing_conditions"]["environment"] == env
    
    def test_yield_forecast_baseline_comparison(self):
        """Test yield forecast with baseline variety comparison."""
        response = client.get(
            "/yield_forecast?genotype=143934&baseline_variety=142500"
        )
        
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            if "baseline_comparison" in data and data["baseline_comparison"]:
                baseline = data["baseline_comparison"]
                # Should have comparison data or error message
                assert isinstance(baseline, dict)
    
    def test_yield_forecast_invalid_genotype(self):
        """Test yield forecast with invalid genotype."""
        response = client.get("/yield_forecast?genotype=INVALID_GENOTYPE")
        assert response.status_code in [404, 503]
    
    def test_yield_forecast_invalid_baseline(self):
        """Test yield forecast with invalid baseline variety."""
        response = client.get(
            "/yield_forecast?genotype=143934&baseline_variety=INVALID_BASELINE"
        )
        
        # Should handle gracefully - either succeed with error in baseline_comparison or fail
        assert response.status_code in [200, 404, 503]
        
        if response.status_code == 200:
            data = response.json()
            if "baseline_comparison" in data and data["baseline_comparison"]:
                # Should indicate error in baseline comparison
                assert "error" in data["baseline_comparison"]


class TestTechniqueGuideEndpoint:
    """Test the /technique_guide endpoint for step-by-step instructions."""
    
    def test_technique_guide_all_techniques(self):
        """Test technique guide for all supported breeding techniques."""
        techniques = ["cross_pollination", "self_pollination", "grafting", "cloning"]
        
        for technique in techniques:
            response = client.get(f"/technique_guide?technique={technique}")
            
            # Should either succeed or indicate system unavailable
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert "technique" in data
                assert "guidance" in data
                assert data["technique"] == technique
                
                guidance = data["guidance"]
                assert "overview" in guidance
                assert "steps" in guidance
                assert "required_resources" in guidance
                assert "success_tips" in guidance
                assert isinstance(guidance["steps"], list)
                assert len(guidance["steps"]) > 0
    
    def test_technique_guide_with_genotype(self):
        """Test technique guide with specific genotype for customized advice."""
        response = client.get(
            "/technique_guide?technique=cross_pollination&genotype=143934"
        )
        
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert data["genotype"] == "143934"
            # May or may not have genotype-specific advice depending on system availability
    
    def test_technique_guide_experience_levels(self):
        """Test technique guide with different experience levels."""
        experience_levels = ["beginner", "intermediate", "advanced"]
        
        for level in experience_levels:
            response = client.get(
                f"/technique_guide?technique=cloning&experience_level={level}"
            )
            
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert data["experience_level"] == level
    
    def test_technique_guide_different_environments(self):
        """Test technique guide with different growing environments."""
        environments = ["indoor", "outdoor", "greenhouse"]
        
        for env in environments:
            response = client.get(
                f"/technique_guide?technique=grafting&environment={env}"
            )
            
            assert response.status_code in [200, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert data["environment"] == env
    
    def test_technique_guide_invalid_technique(self):
        """Test technique guide with invalid breeding technique."""
        response = client.get("/technique_guide?technique=invalid_technique")
        assert response.status_code == 400
        
        data = response.json()
        assert "Invalid technique" in data["detail"]
    
    def test_technique_guide_invalid_genotype(self):
        """Test technique guide with invalid genotype (should still work)."""
        response = client.get(
            "/technique_guide?technique=cross_pollination&genotype=INVALID_GENOTYPE"
        )
        
        # Should still provide general guidance even with invalid genotype
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert data["genotype"] == "INVALID_GENOTYPE"
            # Should have general guidance even without genotype-specific advice
            assert "guidance" in data
    
    def test_technique_guide_comprehensive_content(self):
        """Test that technique guide provides comprehensive content."""
        response = client.get("/technique_guide?technique=cross_pollination")
        
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            guidance = data["guidance"]
            
            # Check for comprehensive content
            assert len(guidance["steps"]) >= 5  # Should have multiple steps
            assert len(guidance["required_resources"]) >= 3  # Should list resources
            assert len(guidance["success_tips"]) >= 3  # Should provide tips
            assert "difficulty_level" in guidance
            assert "estimated_time" in guidance


class TestNewEndpointsIntegration:
    """Test integration aspects of the new endpoints."""
    
    def test_endpoints_available_in_root_info(self):
        """Test that new endpoints are listed in root endpoint info."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "endpoints" in data
        endpoints = data["endpoints"]
        
        # New endpoints should be listed
        assert "breeding_advice" in endpoints
        assert "yield_forecast" in endpoints
        assert "technique_guide" in endpoints
    
    def test_endpoints_in_artifacts_status(self):
        """Test that breeding system status is reported in artifacts."""
        response = client.get("/artifacts")
        assert response.status_code == 200
        
        data = response.json()
        # Should report breeding system status
        assert "breeding_system_loaded" in data
        assert isinstance(data["breeding_system_loaded"], bool)
    
    def test_endpoints_error_consistency(self):
        """Test that all endpoints handle system unavailability consistently."""
        endpoints_to_test = [
            ("/breeding_advice?genotype=143934", "POST", {"environment": "outdoor"}),
            ("/yield_forecast?genotype=143934", "GET", None),
            ("/technique_guide?technique=cloning", "GET", None)
        ]
        
        for endpoint, method, json_data in endpoints_to_test:
            if method == "POST":
                response = client.post(endpoint, json=json_data)
            else:
                response = client.get(endpoint)
            
            # All should handle system unavailability with 503 or succeed with 200
            assert response.status_code in [200, 503, 400, 404, 422]
    
    def test_endpoints_response_format_consistency(self):
        """Test that all endpoints return consistent response formats."""
        # Test successful responses have consistent structure
        response = client.get("/technique_guide?technique=cloning")
        
        if response.status_code == 200:
            data = response.json()
            # Should be a dictionary with expected top-level keys
            assert isinstance(data, dict)
            assert "technique" in data
        
        # Test error responses have consistent structure
        response = client.get("/technique_guide?technique=invalid")
        assert response.status_code == 400
        
        data = response.json()
        assert "detail" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])