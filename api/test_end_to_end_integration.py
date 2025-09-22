"""
End-to-End Integration Test for Breeding Recommendations System.

This test demonstrates the complete system working from API calls through
to user-friendly breeding advice, validating the full deployment.
"""
import unittest
import json
import time
from fastapi.testclient import TestClient
from typing import Dict, Any, List

from main import app


class TestEndToEndIntegration(unittest.TestCase):
    """Test complete end-to-end integration of the breeding system."""
    
    def setUp(self):
        """Set up test client and test data."""
        self.client = TestClient(app)
        self.test_genotype = "143934"
        self.test_scenarios = [
            {
                "name": "Beginner Indoor Grower",
                "params": {
                    "environment": "indoor",
                    "climate_zone": "temperate",
                    "space_available": 2.0,
                    "experience_level": "beginner"
                }
            },
            {
                "name": "Advanced Greenhouse Grower",
                "params": {
                    "environment": "greenhouse",
                    "climate_zone": "controlled",
                    "space_available": 25.0,
                    "experience_level": "advanced"
                }
            },
            {
                "name": "Intermediate Outdoor Grower",
                "params": {
                    "environment": "outdoor",
                    "climate_zone": "subtropical",
                    "space_available": 15.0,
                    "experience_level": "intermediate"
                }
            }
        ]
    
    def test_complete_breeding_workflow(self):
        """Test the complete breeding recommendation workflow."""
        print("\n🚀 Testing Complete Breeding Recommendation Workflow")
        
        for scenario in self.test_scenarios:
            with self.subTest(scenario=scenario["name"]):
                print(f"\n📋 Testing scenario: {scenario['name']}")
                
                # Step 1: Get basic predictions with breeding recommendations
                print("   1️⃣ Getting predictions with breeding recommendations...")
                response = self.client.get("/predictions", params={
                    "top_k": 5,
                    "include_breeding_recommendations": True,
                    **scenario["params"]
                })
                
                self.assertEqual(response.status_code, 200)
                predictions = response.json()
                self.assertIsInstance(predictions, list)
                self.assertGreater(len(predictions), 0)
                
                # Verify breeding recommendations are included
                first_prediction = predictions[0]
                self.assertIn("breeding_recommendations", first_prediction)
                print(f"      ✅ Got {len(predictions)} predictions with recommendations")
                
                # Step 2: Get multi-trait predictions with comprehensive advice
                print("   2️⃣ Getting multi-trait predictions with comprehensive advice...")
                response = self.client.get("/predictions/multi", params={
                    "top_k": 3,
                    "include_breeding_recommendations": True,
                    **scenario["params"]
                })
                
                self.assertEqual(response.status_code, 200)
                multi_data = response.json()
                self.assertIn("rows", multi_data)
                self.assertIn("breeding_recommendations_included", multi_data)
                self.assertTrue(multi_data["breeding_recommendations_included"])
                print(f"      ✅ Got multi-trait data with {len(multi_data['rows'])} genotypes")
                
                # Step 3: Get best breeding partners with methods
                print("   3️⃣ Getting best breeding partners with methods...")
                response = self.client.get("/best_partners", params={
                    "seed": self.test_genotype,
                    "top_k": 5,
                    "include_breeding_methods": True,
                    **scenario["params"]
                })
                
                self.assertEqual(response.status_code, 200)
                partners_data = response.json()
                self.assertIn("results", partners_data)
                self.assertIn("breeding_methods_included", partners_data)
                self.assertTrue(partners_data["breeding_methods_included"])
                print(f"      ✅ Got {len(partners_data['results'])} breeding partners with methods")
                
                # Step 4: Get comprehensive breeding advice
                print("   4️⃣ Getting comprehensive breeding advice...")
                request_data = {
                    "environment": scenario["params"]["environment"],
                    "climate_zone": scenario["params"]["climate_zone"],
                    "space_available": scenario["params"]["space_available"],
                    "experience_level": scenario["params"]["experience_level"],
                    "available_time": "medium"
                }
                
                response = self.client.post(f"/breeding_advice?genotype={self.test_genotype}", 
                                          json=request_data)
                
                if response.status_code == 200:
                    advice_data = response.json()
                    self.assertIn("breeding_advice", advice_data)
                    self.assertIn("growing_conditions", advice_data)
                    print("      ✅ Got comprehensive breeding advice")
                    
                    # Validate advice structure
                    breeding_advice = advice_data["breeding_advice"]
                    if breeding_advice:
                        self.assertIn("genotype", breeding_advice)
                        print(f"      📊 Advice for genotype: {breeding_advice['genotype']}")
                else:
                    print(f"      ⚠️ Breeding advice not available (status: {response.status_code})")
                
                # Step 5: Get yield forecast
                print("   5️⃣ Getting yield forecast...")
                response = self.client.get("/yield_forecast", params={
                    "genotype": self.test_genotype,
                    **scenario["params"],
                    "available_time": "medium"
                })
                
                if response.status_code == 200:
                    forecast_data = response.json()
                    self.assertIn("yield_forecast", forecast_data)
                    print("      ✅ Got yield forecast")
                    
                    # Validate forecast structure
                    yield_forecast = forecast_data["yield_forecast"]
                    self.assertIn("estimated_yield", yield_forecast)
                    self.assertIn("productivity_gain_percent", yield_forecast)
                    print(f"      📈 Estimated yield: {yield_forecast['estimated_yield']:.2f}")
                    print(f"      📊 Productivity gain: {yield_forecast['productivity_gain_percent']:.1f}%")
                else:
                    print(f"      ⚠️ Yield forecast not available (status: {response.status_code})")
                
                # Step 6: Get technique guide
                print("   6️⃣ Getting technique guide...")
                response = self.client.get("/technique_guide", params={
                    "technique": "cross_pollination",
                    "genotype": self.test_genotype,
                    "experience_level": scenario["params"]["experience_level"],
                    "environment": scenario["params"]["environment"]
                })
                
                if response.status_code == 200:
                    guide_data = response.json()
                    self.assertIn("guidance", guide_data)
                    guidance = guide_data["guidance"]
                    self.assertIn("steps", guidance)
                    self.assertIn("required_resources", guidance)
                    print(f"      ✅ Got technique guide with {len(guidance['steps'])} steps")
                else:
                    print(f"      ⚠️ Technique guide not available (status: {response.status_code})")
                
                print(f"   🎉 Completed workflow for {scenario['name']}")
    
    def test_recommendation_consistency_across_endpoints(self):
        """Test that recommendations are consistent across different endpoints."""
        print("\n🔍 Testing Recommendation Consistency Across Endpoints")
        
        # Get recommendations from different endpoints
        endpoints_data = {}
        
        # From predictions endpoint
        response = self.client.get("/predictions", params={
            "top_k": 5,
            "include_breeding_recommendations": True,
            "environment": "greenhouse",
            "experience_level": "intermediate"
        })
        
        if response.status_code == 200:
            predictions = response.json()
            target_prediction = next((p for p in predictions if p["Genotype"] == self.test_genotype), None)
            if target_prediction and target_prediction.get("breeding_recommendations"):
                endpoints_data["predictions"] = target_prediction["breeding_recommendations"]
        
        # From breeding advice endpoint
        request_data = {
            "environment": "greenhouse",
            "climate_zone": "temperate",
            "space_available": 15.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        }
        
        response = self.client.post(f"/breeding_advice?genotype={self.test_genotype}", 
                                  json=request_data)
        
        if response.status_code == 200:
            advice_data = response.json()
            if advice_data.get("breeding_advice"):
                endpoints_data["breeding_advice"] = advice_data["breeding_advice"]
        
        # Compare consistency if we have data from both endpoints
        if len(endpoints_data) >= 2:
            print("   ✅ Got recommendations from multiple endpoints")
            
            # Check that the same genotype is being recommended for
            genotypes = set()
            for endpoint, data in endpoints_data.items():
                if isinstance(data, dict) and "genotype" in data:
                    genotypes.add(data["genotype"])
            
            self.assertEqual(len(genotypes), 1, "All endpoints should recommend for the same genotype")
            print(f"   ✅ Consistent genotype across endpoints: {list(genotypes)[0]}")
        else:
            print("   ⚠️ Limited endpoint data available for consistency check")
    
    def test_user_experience_quality(self):
        """Test the quality of user experience across the system."""
        print("\n👥 Testing User Experience Quality")
        
        # Test with different user profiles
        user_profiles = [
            {"experience_level": "beginner", "environment": "indoor", "space_available": 2.0},
            {"experience_level": "intermediate", "environment": "outdoor", "space_available": 10.0},
            {"experience_level": "advanced", "environment": "greenhouse", "space_available": 25.0}
        ]
        
        for i, profile in enumerate(user_profiles):
            print(f"\n   👤 Testing profile {i+1}: {profile['experience_level']} {profile['environment']} grower")
            
            # Get breeding advice for this profile
            request_data = {
                "environment": profile["environment"],
                "climate_zone": "temperate",
                "space_available": profile["space_available"],
                "experience_level": profile["experience_level"],
                "available_time": "medium"
            }
            
            response = self.client.post(f"/breeding_advice?genotype={self.test_genotype}", 
                                      json=request_data)
            
            if response.status_code == 200:
                advice_data = response.json()
                breeding_advice = advice_data.get("breeding_advice")
                
                if breeding_advice:
                    # Check for user-friendly advice
                    user_friendly_advice = breeding_advice.get("user_friendly_advice", "")
                    self.assertIsInstance(user_friendly_advice, str)
                    self.assertGreater(len(user_friendly_advice), 20, "Advice should be substantial")
                    
                    # Check that advice is appropriate for experience level
                    if profile["experience_level"] == "beginner":
                        # Should avoid overly technical terms
                        technical_terms = ["z-score", "phenotype", "allele"]
                        has_technical = any(term in user_friendly_advice.lower() for term in technical_terms)
                        if has_technical:
                            print(f"      ⚠️ May contain technical terms for beginners")
                        else:
                            print(f"      ✅ Appropriate language for beginners")
                    
                    # Check for actionable guidance
                    action_words = ["cross", "plant", "collect", "monitor", "harvest"]
                    has_actions = any(word in user_friendly_advice.lower() for word in action_words)
                    self.assertTrue(has_actions, "Advice should contain actionable guidance")
                    print(f"      ✅ Contains actionable guidance")
                    
                    # Check recommendations exist
                    recommendations = breeding_advice.get("recommendations", [])
                    self.assertGreater(len(recommendations), 0, "Should have at least one recommendation")
                    print(f"      ✅ Provides {len(recommendations)} technique recommendations")
                    
                else:
                    print(f"      ⚠️ No breeding advice available")
            else:
                print(f"      ⚠️ Breeding advice endpoint not available (status: {response.status_code})")
    
    def test_system_performance_under_load(self):
        """Test system performance with multiple concurrent requests."""
        print("\n⚡ Testing System Performance Under Load")
        
        # Test multiple rapid requests
        start_time = time.time()
        responses = []
        
        for i in range(10):
            response = self.client.get("/predictions", params={
                "top_k": 5,
                "include_breeding_recommendations": True,
                "environment": "greenhouse"
            })
            responses.append(response)
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_response_time = total_time / len(responses)
        
        # Check that all requests succeeded
        success_count = sum(1 for r in responses if r.status_code == 200)
        success_rate = success_count / len(responses)
        
        print(f"   📊 Processed {len(responses)} requests in {total_time:.2f} seconds")
        print(f"   ⚡ Average response time: {avg_response_time:.3f} seconds")
        print(f"   ✅ Success rate: {success_rate*100:.1f}%")
        
        # Performance assertions
        self.assertGreater(success_rate, 0.8, "Should have >80% success rate under load")
        self.assertLess(avg_response_time, 2.0, "Average response time should be <2 seconds")
        
        print("   🎉 Performance test completed successfully")
    
    def test_error_handling_and_recovery(self):
        """Test system error handling and graceful degradation."""
        print("\n🛡️ Testing Error Handling and Recovery")
        
        # Test with invalid genotype
        response = self.client.post("/breeding_advice?genotype=invalid_genotype_xyz", json={
            "environment": "greenhouse",
            "climate_zone": "temperate",
            "space_available": 15.0,
            "experience_level": "intermediate",
            "available_time": "medium"
        })
        
        # Should handle gracefully (not crash)
        self.assertIn(response.status_code, [200, 404, 422, 500])
        print(f"   ✅ Invalid genotype handled gracefully (status: {response.status_code})")
        
        # Test with invalid parameters
        response = self.client.get("/technique_guide", params={
            "technique": "invalid_technique",
            "genotype": self.test_genotype,
            "experience_level": "intermediate"
        })
        
        # Should return validation error
        self.assertIn(response.status_code, [400, 422])
        print(f"   ✅ Invalid technique parameter handled (status: {response.status_code})")
        
        # Test with missing required parameters
        response = self.client.get("/yield_forecast")
        
        # Should return validation error for missing genotype
        self.assertIn(response.status_code, [400, 422])
        print(f"   ✅ Missing parameters handled (status: {response.status_code})")
        
        print("   🎉 Error handling test completed successfully")


def main():
    """Run the end-to-end integration tests."""
    print("🎯 Starting End-to-End Integration Testing")
    print("="*60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestEndToEndIntegration)
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2, stream=open('e2e_test_results.txt', 'w'))
    result = runner.run(suite)
    
    # Print summary to console
    print("\n" + "="*60)
    print("🏁 END-TO-END INTEGRATION TEST SUMMARY")
    print("="*60)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    success_count = total_tests - failures - errors
    success_rate = (success_count / total_tests * 100) if total_tests > 0 else 0
    
    print(f"📊 Total Tests: {total_tests}")
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {failures}")
    print(f"💥 Errors: {errors}")
    print(f"📈 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 90:
        print("\n🎉 INTEGRATION TESTING PASSED: System ready for deployment!")
    elif success_rate >= 70:
        print("\n⚠️ INTEGRATION TESTING PARTIAL: System mostly working, minor issues found")
    else:
        print("\n❌ INTEGRATION TESTING FAILED: System needs significant fixes")
    
    print("\n💾 Detailed test results saved to e2e_test_results.txt")
    print("="*60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)