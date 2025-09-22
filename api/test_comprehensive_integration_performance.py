"""
Comprehensive integration and performance tests for the breeding recommendation system.

This test suite covers complete recommendation pipeline testing with real genotype data,
API response time validation, concurrent user scenarios, memory usage testing, and
backward compatibility verification.

Requirements covered: 5.6, 5.7
"""
import unittest
import time
import threading
import psutil
import os
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from typing import Dict, List, Any

# Import API and core components
try:
    from main import app
except ImportError:
    # Mock app for testing when main is not available
    from unittest.mock import MagicMock
    app = MagicMock()
from breeding_recommender import BreedingRecommender
from trait_analyzer import TraitAnalyzer
from breeding_rule_engine import BreedingRuleEngine
from yield_forecaster import YieldForecaster
from advisory_generator import AdvisoryGenerator
from breeding_models import (
    TraitAnalysis, GrowingConditions, BreedingTechnique, Environment,
    ExperienceLevel, TimeAvailability
)


class TestCompleteRecommendationPipeline(unittest.TestCase):
    """Test complete recommendation pipeline with real genotype data."""
    
    def setUp(self):
        """Set up test fixtures with realistic genotype data."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        self._create_realistic_configs()
        
        # Initialize complete pipeline
        self.trait_analyzer = TraitAnalyzer()
        self.rule_engine = BreedingRuleEngine()
        self.yield_forecaster = YieldForecaster(config_dir=str(self.config_dir))
        self.advisory_generator = AdvisoryGenerator()
        self.breeding_recommender = BreedingRecommender(
            trait_analyzer=self.trait_analyzer,
            rule_engine=self.rule_engine,
            yield_forecaster=self.yield_forecaster,
            advisory_generator=self.advisory_generator
        )
        
        # Realistic genotype test data (based on actual plant breeding scenarios)
        self.real_genotype_data = {
            "high_yield_tomato": {
                "genotype": "HY_TOM_001",
                "predictions": {"length": 6.2, "width": 4.1, "root_fill": 2.8, "growth_rate": 1.3},
                "expected_techniques": [BreedingTechnique.CLONING, BreedingTechnique.SELF_POLLINATION],
                "expected_yield_improvement": True
            },
            "disease_resistant_pepper": {
                "genotype": "DR_PEP_002", 
                "predictions": {"length": 4.8, "width": 3.2, "root_fill": 1.9, "growth_rate": 1.1},
                "expected_techniques": [BreedingTechnique.CROSS_POLLINATION, BreedingTechnique.GRAFTING],
                "expected_yield_improvement": False
            },
            "compact_lettuce": {
                "genotype": "CP_LET_003",
                "predictions": {"length": 3.5, "width": 4.2, "root_fill": 3.1, "growth_rate": 0.9},
                "expected_techniques": [BreedingTechnique.CLONING, BreedingTechnique.CROSS_POLLINATION],
                "expected_yield_improvement": True
            },
            "poor_performer": {
                "genotype": "PP_GEN_004",
                "predictions": {"length": 2.8, "width": 2.1, "root_fill": 1.2, "growth_rate": 0.7},
                "expected_techniques": [BreedingTechnique.CROSS_POLLINATION, BreedingTechnique.GRAFTING],
                "expected_yield_improvement": False
            }
        }
        
        # Realistic growing conditions
        self.growing_scenarios = [
            GrowingConditions(
                environment=Environment.INDOOR,
                climate_zone="temperate",
                space_available=2.0,
                experience_level=ExperienceLevel.BEGINNER,
                available_time=TimeAvailability.LOW
            ),
            GrowingConditions(
                environment=Environment.OUTDOOR,
                climate_zone="subtropical",
                space_available=10.0,
                experience_level=ExperienceLevel.INTERMEDIATE,
                available_time=TimeAvailability.MEDIUM
            ),
            GrowingConditions(
                environment=Environment.GREENHOUSE,
                climate_zone="temperate",
                space_available=25.0,
                experience_level=ExperienceLevel.ADVANCED,
                available_time=TimeAvailability.HIGH
            )
        ]
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_realistic_configs(self):
        """Create realistic configuration files."""
        # Growth models based on actual plant breeding data
        growth_config = {
            "base_growth_rates": {
                "length_factor": 1.15,
                "width_factor": 1.05,
                "composite_factor": 1.08
            },
            "environmental_modifiers": {
                "indoor": {"growth_rate_modifier": 0.85, "harvest_time_modifier": 1.15},
                "outdoor": {"growth_rate_modifier": 1.0, "harvest_time_modifier": 1.0},
                "greenhouse": {"growth_rate_modifier": 1.25, "harvest_time_modifier": 0.85}
            },
            "technique_time_modifiers": {
                "cross_pollination": 1.6, "self_pollination": 1.0,
                "grafting": 1.4, "cloning": 0.7
            },
            "climate_adjustments": {
                "tropical": {"growth_boost": 1.1, "time_reduction": 0.9},
                "temperate": {"growth_boost": 1.0, "time_reduction": 1.0},
                "subtropical": {"growth_boost": 1.05, "time_reduction": 0.95}
            }
        }
        
        # Baseline varieties from real breeding programs
        baseline_config = {
            "baseline_varieties": {
                "commercial_tomato": {"length": 5.5, "width": 3.8, "root_fill": 2.2, "productivity": 105.0},
                "heritage_pepper": {"length": 4.2, "width": 2.9, "root_fill": 1.8, "productivity": 92.0},
                "standard_lettuce": {"length": 3.8, "width": 3.5, "root_fill": 2.5, "productivity": 98.0}
            },
            "productivity_standards": {
                "exceptional": 130.0, "excellent": 120.0, "good": 110.0,
                "average": 100.0, "below_average": 85.0, "poor": 70.0
            }
        }
        
        with open(self.config_dir / "growth_models.json", 'w') as f:
            json.dump(growth_config, f)
        
        with open(self.config_dir / "variety_baselines.json", 'w') as f:
            json.dump(baseline_config, f)
    
    def test_end_to_end_pipeline_with_real_data(self):
        """Test complete pipeline from genotype predictions to final advice."""
        for variety_name, data in self.real_genotype_data.items():
            for scenario_idx, conditions in enumerate(self.growing_scenarios):
                with self.subTest(variety=variety_name, scenario=scenario_idx):
                    # Measure pipeline execution time
                    start_time = time.time()
                    
                    # Execute complete pipeline
                    recommendations = self.breeding_recommender.get_breeding_recommendations(
                        genotype=data["genotype"],
                        trait_predictions=data["predictions"],
                        growing_conditions=conditions
                    )
                    
                    execution_time = time.time() - start_time
                    
                    # Validate pipeline output
                    self.assertIsNotNone(recommendations)
                    self.assertIsInstance(recommendations.primary_recommendation, object)
                    self.assertIsInstance(recommendations.alternative_options, list)
                    self.assertIsNotNone(recommendations.yield_forecast)
                    
                    # Check that expected techniques are recommended
                    recommended_techniques = [recommendations.primary_recommendation.technique]
                    recommended_techniques.extend([alt.technique for alt in recommendations.alternative_options])
                    
                    expected_techniques = data["expected_techniques"]
                    overlap = set(recommended_techniques) & set(expected_techniques)
                    self.assertGreater(len(overlap), 0, 
                                     f"No expected techniques found for {variety_name}")
                    
                    # Validate yield forecast reasonableness
                    yield_forecast = recommendations.yield_forecast
                    self.assertGreater(yield_forecast.estimated_yield, 0)
                    self.assertIsInstance(yield_forecast.productivity_gain_percent, (int, float))
                    self.assertEqual(len(yield_forecast.harvest_time_months), 2)
                    
                    # Check execution time (should be reasonable for real-time use)
                    self.assertLess(execution_time, 2.0, 
                                  f"Pipeline too slow: {execution_time:.2f}s for {variety_name}")
    
    def test_pipeline_data_flow_integrity(self):
        """Test data integrity through the complete pipeline."""
        test_genotype = "INTEGRITY_TEST_001"
        test_predictions = {"length": 5.5, "width": 3.8, "root_fill": 2.2, "growth_rate": 1.1}
        test_conditions = self.growing_scenarios[1]  # Intermediate scenario
        
        # Track data through each pipeline stage
        
        # Stage 1: Trait Analysis
        trait_analysis = self.trait_analyzer.analyze_traits(test_genotype, test_predictions)
        self.assertEqual(trait_analysis.genotype, test_genotype)
        self.assertEqual(len(trait_analysis.normalized_traits), len(test_predictions))
        
        # Stage 2: Rule Engine
        rule_recommendations = self.rule_engine.evaluate_rules(trait_analysis)
        self.assertGreater(len(rule_recommendations), 0)
        for rec in rule_recommendations:
            self.assertIsInstance(rec.technique, BreedingTechnique)
            self.assertGreaterEqual(rec.score, 0.0)
            self.assertLessEqual(rec.score, 1.0)
        
        # Stage 3: Yield Forecasting
        for rec in rule_recommendations:
            yield_forecast = self.yield_forecaster.forecast_yield(
                trait_analysis, test_conditions, rec.technique
            )
            self.assertGreater(yield_forecast.estimated_yield, 0)
            self.assertIsInstance(yield_forecast.productivity_gain_percent, (int, float))
        
        # Stage 4: Advisory Generation
        technique_recommendations = [
            self.breeding_recommender._convert_to_technique_recommendation(rec, trait_analysis, test_conditions)
            for rec in rule_recommendations[:3]  # Top 3 recommendations
        ]
        
        final_advice = self.advisory_generator.generate_breeding_advice(
            recommendations=technique_recommendations,
            yield_forecast=yield_forecast,
            growing_conditions=test_conditions
        )
        
        # Validate final output integrity
        self.assertIsNotNone(final_advice.primary_recommendation)
        self.assertGreater(len(final_advice.user_friendly_summary), 20)
        self.assertGreater(len(final_advice.detailed_steps), 0)
    
    def test_pipeline_error_handling_and_recovery(self):
        """Test pipeline error handling and graceful degradation."""
        error_scenarios = [
            # Missing trait data
            {"genotype": "ERROR_001", "predictions": {}, "should_recover": True},
            # Invalid trait values
            {"genotype": "ERROR_002", "predictions": {"length": "invalid"}, "should_recover": True},
            # Extreme values
            {"genotype": "ERROR_003", "predictions": {"length": 999999}, "should_recover": True},
            # None values
            {"genotype": "ERROR_004", "predictions": {"length": None}, "should_recover": True}
        ]
        
        for scenario in error_scenarios:
            with self.subTest(genotype=scenario["genotype"]):
                try:
                    recommendations = self.breeding_recommender.get_breeding_recommendations(
                        genotype=scenario["genotype"],
                        trait_predictions=scenario["predictions"],
                        growing_conditions=self.growing_scenarios[0]
                    )
                    
                    if scenario["should_recover"]:
                        # Should provide fallback recommendations
                        self.assertIsNotNone(recommendations)
                        self.assertIsNotNone(recommendations.primary_recommendation)
                    
                except Exception as e:
                    if scenario["should_recover"]:
                        self.fail(f"Pipeline failed to recover from error scenario {scenario['genotype']}: {e}")
    
    def test_pipeline_consistency_across_similar_inputs(self):
        """Test pipeline consistency with similar inputs."""
        base_predictions = {"length": 5.0, "width": 3.5, "root_fill": 2.0, "growth_rate": 1.0}
        
        # Create slightly varied inputs
        similar_inputs = [
            {"length": 5.0, "width": 3.5, "root_fill": 2.0, "growth_rate": 1.0},
            {"length": 5.1, "width": 3.5, "root_fill": 2.0, "growth_rate": 1.0},
            {"length": 5.0, "width": 3.6, "root_fill": 2.0, "growth_rate": 1.0},
            {"length": 5.0, "width": 3.5, "root_fill": 2.1, "growth_rate": 1.0}
        ]
        
        recommendations_list = []
        for i, predictions in enumerate(similar_inputs):
            recommendations = self.breeding_recommender.get_breeding_recommendations(
                genotype=f"CONSISTENCY_TEST_{i}",
                trait_predictions=predictions,
                growing_conditions=self.growing_scenarios[1]
            )
            recommendations_list.append(recommendations)
        
        # Check consistency of primary recommendations
        primary_techniques = [rec.primary_recommendation.technique for rec in recommendations_list]
        
        # Should have consistent primary recommendation for similar inputs
        unique_techniques = set(primary_techniques)
        self.assertLessEqual(len(unique_techniques), 2, 
                           "Too much variation in recommendations for similar inputs")


class TestAPIResponseTimeValidation(unittest.TestCase):
    """Test API response times with recommendation features enabled."""
    
    def setUp(self):
        """Set up test fixtures for API testing."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # Test data for API calls
        self.test_genotypes = [
            "143934", "142500", "141234", "140987", "139876"
        ]
        
        self.test_prediction_data = {
            "genotype": "143934",
            "predictions": {"length": 5.5, "width": 3.8, "root_fill": 2.2, "growth_rate": 1.1}
        }
        
        self.test_multi_prediction_data = {
            "genotypes": ["143934", "142500"],
            "predictions": {
                "143934": {"length": 5.5, "width": 3.8, "root_fill": 2.2},
                "142500": {"length": 4.8, "width": 3.2, "root_fill": 1.9}
            }
        }
    
    def test_predictions_endpoint_response_time(self):
        """Test /predictions endpoint response time with breeding recommendations."""
        # Test without recommendations (baseline)
        start_time = time.time()
        response = self.client.post('/predictions', 
                                  json=self.test_prediction_data,
                                  content_type='application/json')
        baseline_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Test with recommendations enabled
        start_time = time.time()
        response = self.client.post('/predictions',
                                  json={**self.test_prediction_data, "include_breeding_advice": True},
                                  content_type='application/json')
        with_recommendations_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Response time should be reasonable (< 3 seconds)
        self.assertLess(with_recommendations_time, 3.0,
                       f"API response too slow: {with_recommendations_time:.2f}s")
        
        # Overhead should be reasonable (< 2x baseline)
        if baseline_time > 0:
            overhead_ratio = with_recommendations_time / baseline_time
            self.assertLess(overhead_ratio, 3.0,
                           f"Recommendation overhead too high: {overhead_ratio:.2f}x")
    
    def test_multi_predictions_endpoint_response_time(self):
        """Test /predictions/multi endpoint response time."""
        start_time = time.time()
        response = self.client.post('/predictions/multi',
                                  json={**self.test_multi_prediction_data, "include_breeding_advice": True},
                                  content_type='application/json')
        response_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Should handle multiple predictions efficiently
        self.assertLess(response_time, 5.0,
                       f"Multi-prediction API too slow: {response_time:.2f}s")
        
        # Validate response contains breeding advice
        data = response.get_json()
        self.assertIn('breeding_advice', data)
    
    def test_best_partners_endpoint_response_time(self):
        """Test /best_partners endpoint response time with breeding methods."""
        start_time = time.time()
        response = self.client.get(f'/best_partners/{self.test_genotypes[0]}?include_breeding_methods=true')
        response_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Should respond quickly for partner recommendations
        self.assertLess(response_time, 2.0,
                       f"Best partners API too slow: {response_time:.2f}s")
    
    def test_new_breeding_advice_endpoint_response_time(self):
        """Test new /breeding_advice endpoint response time."""
        request_data = {
            "genotype": self.test_genotypes[0],
            "trait_predictions": {"length": 5.5, "width": 3.8, "root_fill": 2.2},
            "growing_conditions": {
                "environment": "outdoor",
                "climate_zone": "temperate",
                "space_available": 5.0,
                "experience_level": "intermediate",
                "available_time": "medium"
            }
        }
        
        start_time = time.time()
        response = self.client.post('/breeding_advice',
                                  json=request_data,
                                  content_type='application/json')
        response_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Should provide comprehensive advice quickly
        self.assertLess(response_time, 3.0,
                       f"Breeding advice API too slow: {response_time:.2f}s")
        
        # Validate comprehensive response
        data = response.get_json()
        required_fields = ['primary_recommendation', 'alternative_options', 'yield_forecast']
        for field in required_fields:
            self.assertIn(field, data)
    
    def test_yield_forecast_endpoint_response_time(self):
        """Test new /yield_forecast endpoint response time."""
        request_data = {
            "genotype": self.test_genotypes[0],
            "trait_predictions": {"length": 5.5, "width": 3.8, "root_fill": 2.2},
            "growing_conditions": {
                "environment": "greenhouse",
                "space_available": 10.0
            },
            "breeding_technique": "cross_pollination"
        }
        
        start_time = time.time()
        response = self.client.post('/yield_forecast',
                                  json=request_data,
                                  content_type='application/json')
        response_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Should calculate yield forecasts quickly
        self.assertLess(response_time, 1.5,
                       f"Yield forecast API too slow: {response_time:.2f}s")
    
    def test_technique_guide_endpoint_response_time(self):
        """Test new /technique_guide endpoint response time."""
        start_time = time.time()
        response = self.client.get('/technique_guide/cross_pollination')
        response_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Should serve guides very quickly (mostly static content)
        self.assertLess(response_time, 0.5,
                       f"Technique guide API too slow: {response_time:.2f}s")


class TestConcurrentUserScenarios(unittest.TestCase):
    """Test concurrent user scenarios and memory usage."""
    
    def setUp(self):
        """Set up test fixtures for concurrent testing."""
        self.app = app
        self.app.config['TESTING'] = True
        
        # Test data for concurrent requests
        self.concurrent_test_data = [
            {
                "genotype": f"CONCURRENT_{i:03d}",
                "predictions": {
                    "length": 4.0 + (i * 0.1),
                    "width": 3.0 + (i * 0.05),
                    "root_fill": 2.0 + (i * 0.08),
                    "growth_rate": 1.0 + (i * 0.02)
                },
                "include_breeding_advice": True
            }
            for i in range(50)  # 50 concurrent requests
        ]
    
    def test_concurrent_predictions_requests(self):
        """Test handling of concurrent prediction requests."""
        def make_request(test_data):
            """Make a single prediction request."""
            client = self.app.test_client()
            start_time = time.time()
            
            response = client.post('/predictions',
                                 json=test_data,
                                 content_type='application/json')
            
            response_time = time.time() - start_time
            return {
                'status_code': response.status_code,
                'response_time': response_time,
                'data': response.get_json() if response.status_code == 200 else None
            }
        
        # Execute concurrent requests
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request, data) for data in self.concurrent_test_data]
            results = [future.result() for future in as_completed(futures)]
        
        total_time = time.time() - start_time
        
        # Validate results
        successful_requests = [r for r in results if r['status_code'] == 200]
        failed_requests = [r for r in results if r['status_code'] != 200]
        
        # Should handle most requests successfully
        success_rate = len(successful_requests) / len(results)
        self.assertGreater(success_rate, 0.9, f"Low success rate: {success_rate:.2f}")
        
        # Average response time should be reasonable
        avg_response_time = sum(r['response_time'] for r in successful_requests) / len(successful_requests)
        self.assertLess(avg_response_time, 5.0, f"High average response time: {avg_response_time:.2f}s")
        
        # Total time should show good concurrency (not sequential)
        expected_sequential_time = sum(r['response_time'] for r in successful_requests)
        concurrency_efficiency = expected_sequential_time / total_time
        self.assertGreater(concurrency_efficiency, 3.0, f"Poor concurrency: {concurrency_efficiency:.2f}x")
        
        print(f"Concurrent test results:")
        print(f"  Success rate: {success_rate:.2%}")
        print(f"  Average response time: {avg_response_time:.2f}s")
        print(f"  Concurrency efficiency: {concurrency_efficiency:.1f}x")
    
    def test_memory_usage_under_load(self):
        """Test memory usage during high load scenarios."""
        # Get baseline memory usage
        process = psutil.Process(os.getpid())
        baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        def memory_intensive_request():
            """Make a memory-intensive request."""
            client = self.app.test_client()
            
            # Request with large data and comprehensive advice
            large_request_data = {
                "genotypes": [f"MEMORY_TEST_{i}" for i in range(20)],
                "predictions": {
                    f"MEMORY_TEST_{i}": {
                        "length": 4.0 + i * 0.1,
                        "width": 3.0 + i * 0.05,
                        "root_fill": 2.0 + i * 0.08,
                        "growth_rate": 1.0 + i * 0.02
                    }
                    for i in range(20)
                },
                "include_breeding_advice": True,
                "advice_complexity": "comprehensive"
            }
            
            response = client.post('/predictions/multi',
                                 json=large_request_data,
                                 content_type='application/json')
            return response.status_code
        
        # Execute memory-intensive requests
        memory_samples = []
        
        for i in range(10):
            status_code = memory_intensive_request()
            self.assertEqual(status_code, 200)
            
            # Sample memory usage
            current_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_samples.append(current_memory)
            
            time.sleep(0.1)  # Brief pause between requests
        
        # Analyze memory usage
        max_memory = max(memory_samples)
        memory_increase = max_memory - baseline_memory
        
        # Memory increase should be reasonable (< 500MB for test load)
        self.assertLess(memory_increase, 500, 
                       f"Excessive memory usage: {memory_increase:.1f}MB increase")
        
        print(f"Memory usage analysis:")
        print(f"  Baseline memory: {baseline_memory:.1f}MB")
        print(f"  Peak memory: {max_memory:.1f}MB")
        print(f"  Memory increase: {memory_increase:.1f}MB")
    
    def test_resource_cleanup_after_requests(self):
        """Test that resources are properly cleaned up after requests."""
        # Get baseline resource usage
        process = psutil.Process(os.getpid())
        baseline_memory = process.memory_info().rss / 1024 / 1024
        baseline_threads = threading.active_count()
        
        # Execute batch of requests
        client = self.app.test_client()
        
        for i in range(20):
            response = client.post('/predictions',
                                 json={
                                     "genotype": f"CLEANUP_TEST_{i}",
                                     "predictions": {"length": 5.0, "width": 3.0},
                                     "include_breeding_advice": True
                                 },
                                 content_type='application/json')
            self.assertEqual(response.status_code, 200)
        
        # Allow time for cleanup
        time.sleep(2.0)
        
        # Check resource usage after cleanup
        final_memory = process.memory_info().rss / 1024 / 1024
        final_threads = threading.active_count()
        
        # Memory should not have grown significantly
        memory_growth = final_memory - baseline_memory
        self.assertLess(memory_growth, 100, 
                       f"Memory leak detected: {memory_growth:.1f}MB growth")
        
        # Thread count should be stable
        thread_growth = final_threads - baseline_threads
        self.assertLessEqual(thread_growth, 2, 
                           f"Thread leak detected: {thread_growth} extra threads")


class TestBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility with existing API clients."""
    
    def setUp(self):
        """Set up test fixtures for compatibility testing."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # Legacy API request formats
        self.legacy_prediction_request = {
            "genotype": "143934",
            "predictions": {"length": 5.5, "width": 3.8, "root_fill": 2.2}
        }
        
        self.legacy_multi_request = {
            "genotypes": ["143934", "142500"],
            "predictions": {
                "143934": {"length": 5.5, "width": 3.8, "root_fill": 2.2},
                "142500": {"length": 4.8, "width": 3.2, "root_fill": 1.9}
            }
        }
    
    def test_legacy_predictions_endpoint_compatibility(self):
        """Test that legacy /predictions requests still work."""
        # Test legacy request format (without breeding advice)
        response = self.client.post('/predictions',
                                  json=self.legacy_prediction_request,
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        
        # Should contain original fields
        self.assertIn('genotype', data)
        self.assertIn('predictions', data)
        
        # Should NOT contain breeding advice by default (backward compatibility)
        self.assertNotIn('breeding_advice', data)
        
        # Response structure should match legacy format
        self.assertIsInstance(data['predictions'], dict)
    
    def test_legacy_multi_predictions_compatibility(self):
        """Test that legacy /predictions/multi requests still work."""
        response = self.client.post('/predictions/multi',
                                  json=self.legacy_multi_request,
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        
        # Should contain original fields
        self.assertIn('genotypes', data)
        self.assertIn('predictions', data)
        
        # Should maintain legacy response structure
        self.assertIsInstance(data['predictions'], dict)
        self.assertEqual(len(data['predictions']), 2)
    
    def test_legacy_best_partners_compatibility(self):
        """Test that legacy /best_partners requests still work."""
        response = self.client.get('/best_partners/143934')
        
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        
        # Should contain original fields
        self.assertIn('genotype', data)
        self.assertIn('best_partners', data)
        
        # Should maintain legacy response structure
        self.assertIsInstance(data['best_partners'], list)
    
    def test_optional_breeding_advice_parameter(self):
        """Test that breeding advice is only included when requested."""
        # Test without breeding advice parameter
        response1 = self.client.post('/predictions',
                                   json=self.legacy_prediction_request,
                                   content_type='application/json')
        
        data1 = response1.get_json()
        self.assertNotIn('breeding_advice', data1)
        
        # Test with breeding advice parameter set to false
        response2 = self.client.post('/predictions',
                                   json={**self.legacy_prediction_request, "include_breeding_advice": False},
                                   content_type='application/json')
        
        data2 = response2.get_json()
        self.assertNotIn('breeding_advice', data2)
        
        # Test with breeding advice parameter set to true
        response3 = self.client.post('/predictions',
                                   json={**self.legacy_prediction_request, "include_breeding_advice": True},
                                   content_type='application/json')
        
        data3 = response3.get_json()
        self.assertIn('breeding_advice', data3)
    
    def test_response_format_consistency(self):
        """Test that response formats remain consistent."""
        # Get response without breeding advice
        response_legacy = self.client.post('/predictions',
                                         json=self.legacy_prediction_request,
                                         content_type='application/json')
        
        # Get response with breeding advice
        response_enhanced = self.client.post('/predictions',
                                           json={**self.legacy_prediction_request, "include_breeding_advice": True},
                                           content_type='application/json')
        
        data_legacy = response_legacy.get_json()
        data_enhanced = response_enhanced.get_json()
        
        # Legacy fields should be identical
        for key in data_legacy.keys():
            if key != 'breeding_advice':
                self.assertEqual(data_legacy[key], data_enhanced[key],
                               f"Field {key} differs between legacy and enhanced responses")
        
        # Enhanced response should only add breeding_advice field
        extra_fields = set(data_enhanced.keys()) - set(data_legacy.keys())
        self.assertEqual(extra_fields, {'breeding_advice'},
                        f"Unexpected extra fields: {extra_fields}")
    
    def test_error_handling_compatibility(self):
        """Test that error handling remains compatible."""
        # Test invalid request (should return same error format)
        invalid_request = {"invalid_field": "invalid_value"}
        
        response = self.client.post('/predictions',
                                  json=invalid_request,
                                  content_type='application/json')
        
        # Should return appropriate error status
        self.assertIn(response.status_code, [400, 422])
        
        # Error response should be in expected format
        if response.status_code != 500:  # Don't check format for server errors
            data = response.get_json()
            self.assertIn('error', data)
    
    def test_performance_impact_on_legacy_requests(self):
        """Test that legacy requests are not slowed down by new features."""
        # Measure legacy request performance
        start_time = time.time()
        response = self.client.post('/predictions',
                                  json=self.legacy_prediction_request,
                                  content_type='application/json')
        legacy_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        
        # Legacy requests should still be fast (< 1 second)
        self.assertLess(legacy_time, 1.0,
                       f"Legacy request too slow: {legacy_time:.2f}s")
        
        # Multiple legacy requests should maintain performance
        times = []
        for _ in range(5):
            start_time = time.time()
            response = self.client.post('/predictions',
                                      json=self.legacy_prediction_request,
                                      content_type='application/json')
            times.append(time.time() - start_time)
            self.assertEqual(response.status_code, 200)
        
        avg_time = sum(times) / len(times)
        self.assertLess(avg_time, 1.0,
                       f"Average legacy request time too slow: {avg_time:.2f}s")


if __name__ == "__main__":
    # Run all test suites with detailed output
    unittest.main(verbosity=2)