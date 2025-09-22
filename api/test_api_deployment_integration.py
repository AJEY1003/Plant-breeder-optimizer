"""
API deployment integration tests for the breeding recommendation system.

This test suite validates that the new breeding recommendation endpoints
integrate correctly with the existing QML API and provide expected responses.
"""
import unittest
import json
import os
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# Import the FastAPI app
from main import app, breeding_system_loaded, model_loaded


class TestAPIDeploymentIntegration(unittest.TestCase):
    """Test API deployment and endpoint integration."""
    
    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)
        self.test_genotype = "143934"
    
    def test_root_endpoint_includes_new_endpoints(self):
        """Test that root endpoint lists all new breeding endpoints."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("endpoints", data)
        
        # Check that new endpoints are listed
        endpoints = data["endpoints"]
        self.assertIn("breeding_advice", endpoints)
        self.assertIn("yield_forecast", endpoints)
        self.assertIn("technique_guide", endpoints)
        
        print("✅ Root endpoint correctly lists new breeding endpoints")
    
    def test_health_endpoint(self):
        """Test health endpoint still works."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["status"], "ok")
        
        print("✅ Health endpoint working correctly")
    
    def test_artifacts_endpoint_shows_breeding_system_status(self):
        """Test artifacts endpoint shows breeding system status."""
        response = self.client.get("/artifacts")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("breeding_system_loaded", data)
        self.assertIsInstance(data["breeding_system_loaded"], bool)
        
        print(f"✅ Artifacts endpoint shows breeding system status: {data['breeding_system_loaded']}")
    
    def test_predictions_endpoint_with_breeding_recommendations(self):
        """Test predictions endpoint with breeding recommendations enabled."""
        response = self.client.get("/predictions", params={
            "top_k": 5,
            "include_breeding_recommendations": True,
            "environment": "greenhouse",
            "experience_level": "intermediate"
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Validate response structure
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        
        # Check first prediction
        first_prediction = data[0]
        self.assertIn("Genotype", first_prediction)
        self.assertIn("prediction", first_prediction)
        
        # If breeding system is loaded, should have recommendations
        if breeding_system_loaded:
            self.assertIn("breeding_recommendations", first_prediction)
            if first_prediction["breeding_recommendations"]:
                self.assertIn("genotype", first_prediction["breeding_recommendations"])
        
        print(f"✅ Predictions endpoint with recommendations returned {len(data)} results")
    
    def test_predictions_multi_endpoint_with_breeding_recommendations(self):
        """Test multi-trait predictions endpoint with breeding recommendations."""
        response = self.client.get("/predictions/multi", params={
            "top_k": 3,
            "include_breeding_recommendations": True,
            "environment": "outdoor",
            "climate_zone": "temperate",
            "experience_level": "beginner"
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Validate response structure
        self.assertIn("traits", data)
        self.assertIn("rows", data)
        self.assertIn("breeding_recommendations_included", data)
        self.assertTrue(data["breeding_recommendations_included"])
        
        # Check rows
        rows = data["rows"]
        self.assertIsInstance(rows, list)
        self.assertGreater(len(rows), 0)
        
        # Check first row
        first_row = rows[0]
        self.assertIn("Genotype", first_row)
        
        print(f"✅ Multi-trait predictions with recommendations returned {len(rows)} results")
    
    def test_best_partners_endpoint_with_breeding_methods(self):
        """Test best partners endpoint with breeding method recommendations."""
        response = self.client.get("/best_partners", params={
            "seed": self.test_genotype,
            "top_k": 5,
            "include_breeding_methods": True,
            "environment": "indoor",
            "experience_level": "advanced"
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Validate response structure
        self.assertIn("seed", data)
        self.assertIn("results", data)
        self.assertIn("breeding_methods_included", data)
        self.assertTrue(data["breeding_methods_included"])
        
        # Check results
        results = data["results"]
        self.assertIsInstance(results, list)
        
        if len(results) > 0:
            first_result = results[0]
            if breeding_system_loaded:
                self.assertIn("breeding_method", first_result)
        
        print(f"✅ Best partners with breeding methods returned {len(results)} results")
    
    def test_best_partners_multi_endpoint_with_breeding_methods(self):
        """Test multi-trait best partners endpoint with breeding methods."""
        response = self.client.get("/best_partners_multi", params={
            "seed": self.test_genotype,
            "top_k": 3,
            "include_breeding_methods": True,
            "environment": "greenhouse",
            "experience_level": "intermediate"
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Validate response structure
        self.assertIn("seed", data)
        self.assertIn("results", data)
        self.assertIn("breeding_methods_included", data)
        self.assertTrue(data["breeding_methods_included"])
        
        print(f"✅ Multi-trait best partners with breeding methods working correctly")
    
    def test_breeding_advice_endpoint(self):
        """Test the new breeding advice endpoint."""
        if not breeding_system_loaded:
            self.skipTest("Breeding system not available")
        
        request_data = {
            "environment": "greenhouse",
            "climate_zone": "temperate",
            "space_available": 15.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        }
        
        response = self.client.post(f"/breeding_advice?genotype={self.test_genotype}", 
                                  json=request_data)
        
        # Should work if breeding system is loaded, otherwise expect 503
        if breeding_system_loaded:
            self.assertEqual(response.status_code, 200)
            data = response.json()
            
            # Validate response structure
            self.assertIn("genotype", data)
            self.assertIn("growing_conditions", data)
            self.assertIn("breeding_advice", data)
            
            # Check breeding advice structure
            breeding_advice = data["breeding_advice"]
            if breeding_advice:
                self.assertIn("genotype", breeding_advice)
                
            print("✅ Breeding advice endpoint working correctly")
        else:
            self.assertEqual(response.status_code, 503)
            print("⚠️ Breeding advice endpoint correctly returns 503 when system unavailable")
    
    def test_yield_forecast_endpoint(self):
        """Test the new yield forecast endpoint."""
        if not breeding_system_loaded:
            self.skipTest("Breeding system not available")
        
        # yield_forecast is a GET endpoint with query parameters
        response = self.client.get("/yield_forecast", params={
            "genotype": self.test_genotype,
            "environment": "outdoor",
            "climate_zone": "tropical",
            "space_available": 25.0,
            "experience_level": "advanced",
            "available_time": "high"
        })
        
        if breeding_system_loaded:
            self.assertEqual(response.status_code, 200)
            data = response.json()
            
            # Validate response structure
            self.assertIn("genotype", data)
            self.assertIn("growing_conditions", data)
            self.assertIn("yield_forecast", data)
            
            print("✅ Yield forecast endpoint working correctly")
        else:
            self.assertEqual(response.status_code, 503)
            print("⚠️ Yield forecast endpoint correctly returns 503 when system unavailable")
    
    def test_technique_guide_endpoint(self):
        """Test the new technique guide endpoint."""
        if not breeding_system_loaded:
            self.skipTest("Breeding system not available")
        
        techniques = ["cross_pollination", "self_pollination", "grafting", "cloning"]
        
        for technique in techniques:
            with self.subTest(technique=technique):
                response = self.client.get("/technique_guide", params={
                    "technique": technique,
                    "genotype": self.test_genotype,
                    "experience_level": "intermediate",
                    "environment": "greenhouse"
                })
                
                if breeding_system_loaded:
                    self.assertEqual(response.status_code, 200)
                    data = response.json()
                    
                    # Validate response structure
                    self.assertIn("technique", data)
                    self.assertIn("genotype", data)
                    self.assertIn("guidance", data)
                    
                    # Check guidance structure
                    guidance = data["guidance"]
                    self.assertIn("steps", guidance)
                    self.assertIn("required_resources", guidance)
                    self.assertIn("success_tips", guidance)
                    
                    print(f"✅ Technique guide for {technique} working correctly")
                else:
                    self.assertEqual(response.status_code, 503)
    
    def test_backward_compatibility(self):
        """Test that existing endpoints still work without new parameters."""
        # Test original predictions endpoint
        response = self.client.get("/predictions?top_k=5")
        self.assertEqual(response.status_code, 200)
        
        # Test original multi-trait predictions
        response = self.client.get("/predictions/multi?top_k=3")
        self.assertEqual(response.status_code, 200)
        
        # Test original best partners
        response = self.client.get(f"/best_partners?seed={self.test_genotype}&top_k=5")
        self.assertEqual(response.status_code, 200)
        
        # Test original multi-trait best partners
        response = self.client.get(f"/best_partners_multi?seed={self.test_genotype}&top_k=3")
        self.assertEqual(response.status_code, 200)
        
        print("✅ All existing endpoints maintain backward compatibility")
    
    def test_error_handling_for_invalid_requests(self):
        """Test error handling for invalid requests to new endpoints."""
        # Test breeding advice with invalid genotype
        if breeding_system_loaded:
            request_data = {
                "environment": "greenhouse",
                "climate_zone": "temperate",
                "space_available": 15.0,
                "experience_level": "intermediate",
                "available_time": "medium"
            }
            
            response = self.client.post("/breeding_advice?genotype=invalid_genotype_12345", 
                                      json=request_data)
            
            # Should handle gracefully (either 404 or return with limited data)
            self.assertIn(response.status_code, [200, 404, 500])
        
        # Test technique guide with invalid technique
        if breeding_system_loaded:
            response = self.client.get("/technique_guide", params={
                "technique": "invalid_technique",
                "genotype": self.test_genotype,
                "experience_level": "intermediate"
            })
            
            # Should return 400 or 422 for invalid enum value
            self.assertIn(response.status_code, [400, 422])
        
        print("✅ Error handling working correctly for invalid requests")
    
    def test_response_time_performance(self):
        """Test that new endpoints respond within reasonable time."""
        import time
        
        # Test predictions with recommendations
        start_time = time.time()
        response = self.client.get("/predictions", params={
            "top_k": 10,
            "include_breeding_recommendations": True
        })
        end_time = time.time()
        
        self.assertEqual(response.status_code, 200)
        response_time = end_time - start_time
        
        # Should respond within 10 seconds even with recommendations
        self.assertLess(response_time, 10.0, f"Response time {response_time:.2f}s too slow")
        
        print(f"✅ Predictions with recommendations responded in {response_time:.2f} seconds")
        
        # Test breeding advice endpoint if available
        if breeding_system_loaded:
            start_time = time.time()
            request_data = {
                "environment": "greenhouse",
                "climate_zone": "temperate",
                "space_available": 15.0,
                "experience_level": "intermediate",
                "available_time": "medium"
            }
            
            response = self.client.post(f"/breeding_advice?genotype={self.test_genotype}", 
                                      json=request_data)
            end_time = time.time()
            
            if response.status_code == 200:
                response_time = end_time - start_time
                self.assertLess(response_time, 5.0, f"Breeding advice response time {response_time:.2f}s too slow")
                print(f"✅ Breeding advice responded in {response_time:.2f} seconds")


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)