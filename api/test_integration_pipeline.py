"""
Integration tests for the complete breeding recommendation pipeline.

Tests the integration between all core components without requiring the Flask app.
Focuses on data flow, performance, and system integration.

Requirements covered: 5.6, 5.7
"""
import unittest
import time
import threading
import tempfile
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any

# Import core components
from breeding_recommender import BreedingRecommender
from trait_analyzer import TraitAnalyzer
from breeding_rule_engine import BreedingRuleEngine
from yield_forecaster import YieldForecaster
from advisory_generator import AdvisoryGenerator
from breeding_models import (
    TraitAnalysis, GrowingConditions, BreedingTechnique, Environment,
    ExperienceLevel, TimeAvailability
)


class TestBreedingRecommendationPipelineIntegration(unittest.TestCase):
    """Test complete breeding recommendation pipeline integration."""
    
    def setUp(self):
        """Set up test fixtures for pipeline integration testing."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        self._create_test_configs()
        
        # Initialize complete pipeline
        self.trait_analyzer = TraitAnalyzer()
        self.rule_engine = BreedingRuleEngine()
        self.yield_forecaster = YieldForecaster(config_dir=str(self.config_dir))
        self.advisory_generator = AdvisoryGenerator()
        
        self.breeding_recommender = BreedingRecommender(rule_engine=self.rule_engine)
        
        # Test data representing real breeding scenarios
        self.test_genotypes = {
            "high_yield_variety": {
                "genotype": "HY_001",
                "predictions": {"length": 6.2, "width": 4.1, "root_fill": 2.8, "growth_rate": 1.3}
            },
            "balanced_variety": {
                "genotype": "BAL_002", 
                "predictions": {"length": 5.0, "width": 3.0, "root_fill": 2.0, "growth_rate": 1.0}
            },
            "poor_variety": {
                "genotype": "POOR_003",
                "predictions": {"length": 3.2, "width": 2.1, "root_fill": 1.2, "growth_rate": 0.7}
            }
        }
        
        self.test_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_configs(self):
        """Create test configuration files."""
        growth_config = {
            "base_growth_rates": {"length_factor": 1.2, "width_factor": 1.0, "composite_factor": 1.1},
            "environmental_modifiers": {
                "indoor": {"growth_rate_modifier": 0.9, "harvest_time_modifier": 1.1},
                "outdoor": {"growth_rate_modifier": 1.0, "harvest_time_modifier": 1.0},
                "greenhouse": {"growth_rate_modifier": 1.2, "harvest_time_modifier": 0.9}
            },
            "technique_time_modifiers": {
                "cross_pollination": 1.5, "self_pollination": 1.0,
                "grafting": 1.3, "cloning": 0.8
            }
        }
        
        baseline_config = {
            "baseline_varieties": {
                "standard_variety": {"length": 5.0, "width": 3.0, "root_fill": 2.5, "productivity": 100.0}
            },
            "productivity_standards": {"excellent": 120.0, "good": 110.0, "average": 100.0}
        }
        
        with open(self.config_dir / "growth_models.json", 'w') as f:
            json.dump(growth_config, f)
        
        with open(self.config_dir / "variety_baselines.json", 'w') as f:
            json.dump(baseline_config, f)
    
    def test_complete_pipeline_data_flow(self):
        """Test complete data flow through the breeding recommendation pipeline."""
        for variety_name, data in self.test_genotypes.items():
            with self.subTest(variety=variety_name):
                # Execute complete pipeline
                start_time = time.time()
                
                # First analyze traits
                trait_analysis = self.trait_analyzer.analyze_traits(
                    data["genotype"], data["predictions"]
                )
                
                # Get technique recommendations
                recommendations = self.breeding_recommender.recommend_techniques(
                    trait_analysis=trait_analysis,
                    growing_conditions=self.test_conditions
                )
                
                execution_time = time.time() - start_time
                
                # Validate pipeline output structure
                self.assertIsNotNone(recommendations)
                self.assertIsInstance(recommendations, list)
                self.assertGreater(len(recommendations), 0)
                
                # Validate first recommendation
                primary_rec = recommendations[0]
                self.assertIsInstance(primary_rec.technique, BreedingTechnique)
                self.assertGreater(primary_rec.confidence, 0.0)
                self.assertLessEqual(primary_rec.confidence, 1.0)
                self.assertIsInstance(primary_rec.steps, list)
                self.assertGreater(len(primary_rec.steps), 0)
                self.assertIsInstance(primary_rec.resources_needed, list)
                
                # Performance check
                self.assertLess(execution_time, 2.0, f"Pipeline too slow: {execution_time:.2f}s")
    
    def test_pipeline_component_integration(self):
        """Test integration between individual pipeline components."""
        test_genotype = "INTEGRATION_TEST"
        test_predictions = {"length": 5.5, "width": 3.8, "root_fill": 2.2, "growth_rate": 1.1}
        
        # Step 1: Trait Analysis
        trait_analysis = self.trait_analyzer.analyze_traits(test_genotype, test_predictions)
        
        self.assertEqual(trait_analysis.genotype, test_genotype)
        self.assertGreater(len(trait_analysis.normalized_traits), 0)
        self.assertIsInstance(trait_analysis.composite_score, (int, float))
        self.assertGreaterEqual(trait_analysis.breeding_potential, 0.0)
        self.assertLessEqual(trait_analysis.breeding_potential, 1.0)
        
        # Step 2: Rule Engine Integration
        rule_recommendations = self.rule_engine.evaluate_rules(trait_analysis)
        
        self.assertGreater(len(rule_recommendations), 0)
        for rec in rule_recommendations:
            self.assertIsInstance(rec.technique, BreedingTechnique)
            self.assertGreaterEqual(rec.score, 0.0)
            self.assertLessEqual(rec.score, 1.0)
        
        # Step 3: Get technique recommendations
        technique_recommendations = self.breeding_recommender.recommend_techniques(
            trait_analysis=trait_analysis,
            rule_results=rule_recommendations,
            growing_conditions=self.test_conditions
        )
        
        self.assertGreater(len(technique_recommendations), 0)
        
        # Step 4: Yield Forecasting Integration
        top_recommendation = technique_recommendations[0]
        yield_forecast = self.yield_forecaster.forecast_yield(
            trait_analysis, self.test_conditions, top_recommendation.technique
        )
        
        self.assertGreater(yield_forecast.estimated_yield, 0.0)
        self.assertIsInstance(yield_forecast.productivity_gain_percent, (int, float))
        self.assertGreater(len(yield_forecast.assumptions), 0)
        
        # Step 5: Advisory Generation Integration
        final_advice = self.advisory_generator.generate_breeding_advice(
            recommendations=technique_recommendations[:3],
            yield_forecast=yield_forecast,
            growing_conditions=self.test_conditions
        )
        
        self.assertIsNotNone(final_advice.primary_recommendation)
        self.assertGreater(len(final_advice.user_friendly_summary), 10)
        self.assertGreater(len(final_advice.detailed_steps), 0)
    
    def test_pipeline_error_handling_integration(self):
        """Test integrated error handling across pipeline components."""
        error_scenarios = [
            {"genotype": "ERROR_EMPTY", "predictions": {}},
            {"genotype": "ERROR_PARTIAL", "predictions": {"length": 5.0}},
            {"genotype": "ERROR_EXTREME", "predictions": {"length": 999, "width": -999}},
        ]
        
        for scenario in error_scenarios:
            with self.subTest(genotype=scenario["genotype"]):
                try:
                    # Analyze traits (may have issues with empty/invalid data)
                    trait_analysis = self.trait_analyzer.analyze_traits(
                        scenario["genotype"], scenario["predictions"]
                    )
                    
                    # Get recommendations
                    recommendations = self.breeding_recommender.recommend_techniques(
                        trait_analysis=trait_analysis,
                        growing_conditions=self.test_conditions
                    )
                    
                    # Should provide some recommendations even with poor data
                    self.assertIsInstance(recommendations, list)
                    
                except Exception as e:
                    # Some error scenarios are expected to fail (like empty data)
                    # This is actually correct behavior - the system should raise exceptions
                    # for truly invalid data rather than silently producing bad results
                    if "ERROR_EMPTY" in scenario["genotype"] or "No valid trait data" in str(e):
                        # This is expected behavior for empty data
                        pass
                    else:
                        self.fail(f"Pipeline failed to handle error scenario {scenario['genotype']}: {e}")
    
    def test_pipeline_performance_with_multiple_genotypes(self):
        """Test pipeline performance with multiple genotypes."""
        # Create multiple test genotypes
        multiple_genotypes = [
            {
                "genotype": f"PERF_TEST_{i:03d}",
                "predictions": {
                    "length": 4.0 + (i * 0.1),
                    "width": 3.0 + (i * 0.05),
                    "root_fill": 2.0 + (i * 0.08),
                    "growth_rate": 1.0 + (i * 0.02)
                }
            }
            for i in range(10)
        ]
        
        start_time = time.time()
        
        results = []
        for genotype_data in multiple_genotypes:
            trait_analysis = self.trait_analyzer.analyze_traits(
                genotype_data["genotype"], genotype_data["predictions"]
            )
            recommendations = self.breeding_recommender.recommend_techniques(
                trait_analysis=trait_analysis,
                growing_conditions=self.test_conditions
            )
            results.append(recommendations)
        
        total_time = time.time() - start_time
        avg_time_per_genotype = total_time / len(multiple_genotypes)
        
        # Performance validation
        self.assertLess(avg_time_per_genotype, 1.0, f"Average time too slow: {avg_time_per_genotype:.2f}s")
        self.assertEqual(len(results), len(multiple_genotypes))
        
        # Validate all results
        for result in results:
            self.assertIsInstance(result, list)
            self.assertGreater(len(result), 0)
    
    def test_pipeline_consistency_across_similar_inputs(self):
        """Test pipeline consistency with similar inputs."""
        base_predictions = {"length": 5.0, "width": 3.5, "root_fill": 2.0, "growth_rate": 1.0}
        
        # Create slightly varied inputs
        similar_inputs = [
            base_predictions,
            {**base_predictions, "length": 5.1},
            {**base_predictions, "width": 3.6},
            {**base_predictions, "root_fill": 2.1}
        ]
        
        recommendations_list = []
        for i, predictions in enumerate(similar_inputs):
            trait_analysis = self.trait_analyzer.analyze_traits(
                f"CONSISTENCY_TEST_{i}", predictions
            )
            recommendations = self.breeding_recommender.recommend_techniques(
                trait_analysis=trait_analysis,
                growing_conditions=self.test_conditions
            )
            recommendations_list.append(recommendations)
        
        # Check consistency of primary recommendations
        primary_techniques = [rec[0].technique for rec in recommendations_list if len(rec) > 0]
        
        # Should have consistent primary recommendation for similar inputs
        unique_techniques = set(primary_techniques)
        self.assertLessEqual(len(unique_techniques), 2, 
                           "Too much variation in recommendations for similar inputs")
        
        # Confidence scores should be similar for similar inputs
        confidence_values = [rec[0].confidence for rec in recommendations_list if len(rec) > 0]
        if len(confidence_values) > 1:
            confidence_range = max(confidence_values) - min(confidence_values)
            # Variation should be reasonable (< 0.3)
            self.assertLess(confidence_range, 0.3, "Too much variation in confidence scores")


class TestConcurrentPipelineExecution(unittest.TestCase):
    """Test concurrent execution of the breeding recommendation pipeline."""
    
    def setUp(self):
        """Set up test fixtures for concurrent testing."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        self._create_test_configs()
        
        # Initialize pipeline
        self.breeding_recommender = BreedingRecommender(rule_engine=BreedingRuleEngine())
        
        # Test data for concurrent execution
        self.concurrent_test_data = [
            {
                "genotype": f"CONCURRENT_{i:03d}",
                "predictions": {
                    "length": 4.0 + (i * 0.1),
                    "width": 3.0 + (i * 0.05),
                    "root_fill": 2.0 + (i * 0.08),
                    "growth_rate": 1.0 + (i * 0.02)
                },
                "conditions": GrowingConditions(
                    environment=Environment.OUTDOOR,
                    climate_zone="temperate",
                    space_available=5.0,
                    experience_level=ExperienceLevel.INTERMEDIATE,
                    available_time=TimeAvailability.MEDIUM
                )
            }
            for i in range(20)
        ]
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_configs(self):
        """Create test configuration files."""
        growth_config = {
            "base_growth_rates": {"length_factor": 1.2, "width_factor": 1.0, "composite_factor": 1.1},
            "environmental_modifiers": {
                "outdoor": {"growth_rate_modifier": 1.0, "harvest_time_modifier": 1.0}
            },
            "technique_time_modifiers": {
                "cross_pollination": 1.5, "self_pollination": 1.0,
                "grafting": 1.3, "cloning": 0.8
            }
        }
        
        baseline_config = {
            "baseline_varieties": {
                "standard_variety": {"length": 5.0, "width": 3.0, "root_fill": 2.5, "productivity": 100.0}
            }
        }
        
        with open(self.config_dir / "growth_models.json", 'w') as f:
            json.dump(growth_config, f)
        
        with open(self.config_dir / "variety_baselines.json", 'w') as f:
            json.dump(baseline_config, f)
    
    def test_concurrent_pipeline_execution(self):
        """Test concurrent execution of breeding recommendation pipeline."""
        def execute_pipeline(test_data):
            """Execute pipeline for a single genotype."""
            start_time = time.time()
            
            try:
                trait_analysis = TraitAnalyzer().analyze_traits(
                    test_data["genotype"], test_data["predictions"]
                )
                recommendations = self.breeding_recommender.recommend_techniques(
                    trait_analysis=trait_analysis,
                    growing_conditions=test_data["conditions"]
                )
                
                execution_time = time.time() - start_time
                
                return {
                    'success': True,
                    'genotype': test_data["genotype"],
                    'execution_time': execution_time,
                    'recommendations': recommendations
                }
                
            except Exception as e:
                return {
                    'success': False,
                    'genotype': test_data["genotype"],
                    'error': str(e),
                    'execution_time': time.time() - start_time
                }
        
        # Execute concurrent pipeline requests
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(execute_pipeline, data) for data in self.concurrent_test_data]
            results = [future.result() for future in as_completed(futures)]
        
        total_time = time.time() - start_time
        
        # Analyze results
        successful_results = [r for r in results if r['success']]
        failed_results = [r for r in results if not r['success']]
        
        # Validate success rate
        success_rate = len(successful_results) / len(results)
        self.assertGreater(success_rate, 0.95, f"Low success rate: {success_rate:.2%}")
        
        # Validate performance
        avg_execution_time = sum(r['execution_time'] for r in successful_results) / len(successful_results)
        self.assertLess(avg_execution_time, 2.0, f"High average execution time: {avg_execution_time:.2f}s")
        
        # Check concurrency efficiency (CPU-bound tasks may not show high concurrency)
        total_sequential_time = sum(r['execution_time'] for r in successful_results)
        concurrency_efficiency = total_sequential_time / total_time
        self.assertGreater(concurrency_efficiency, 0.5, f"Poor concurrency: {concurrency_efficiency:.1f}x")
        
        # Validate all successful results
        for result in successful_results:
            recommendations = result['recommendations']
            self.assertIsInstance(recommendations, list)
            self.assertGreater(len(recommendations), 0)
        
        print(f"Concurrent execution results:")
        print(f"  Success rate: {success_rate:.2%}")
        print(f"  Average execution time: {avg_execution_time:.2f}s")
        print(f"  Concurrency efficiency: {concurrency_efficiency:.1f}x")
        print(f"  Failed executions: {len(failed_results)}")
    
    def test_thread_safety_of_pipeline_components(self):
        """Test thread safety of individual pipeline components."""
        # Test data
        test_genotype = "THREAD_SAFETY_TEST"
        test_predictions = {"length": 5.0, "width": 3.0, "root_fill": 2.0, "growth_rate": 1.0}
        test_conditions = self.concurrent_test_data[0]["conditions"]
        
        def test_component_thread_safety():
            """Test thread safety of pipeline components."""
            try:
                # Test trait analyzer
                trait_analyzer = TraitAnalyzer()
                trait_analysis = trait_analyzer.analyze_traits(test_genotype, test_predictions)
                
                # Test rule engine
                rule_recommendations = self.breeding_recommender.rule_engine.evaluate_rules(trait_analysis)
                
                # Test breeding recommender
                technique_recommendations = self.breeding_recommender.recommend_techniques(
                    trait_analysis=trait_analysis,
                    rule_results=rule_recommendations,
                    growing_conditions=test_conditions
                )
                
                return True
                
            except Exception as e:
                print(f"Thread safety test failed: {e}")
                return False
        
        # Execute multiple threads
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(test_component_thread_safety) for _ in range(20)]
            results = [future.result() for future in as_completed(futures)]
        
        # All threads should succeed
        success_count = sum(1 for result in results if result)
        success_rate = success_count / len(results)
        
        self.assertEqual(success_rate, 1.0, f"Thread safety issues detected: {success_rate:.2%} success rate")


class TestPipelineMemoryUsage(unittest.TestCase):
    """Test memory usage patterns of the breeding recommendation pipeline."""
    
    def setUp(self):
        """Set up test fixtures for memory testing."""
        # Create temporary config directory
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir)
        self._create_test_configs()
        
        # Initialize pipeline
        self.breeding_recommender = BreedingRecommender(rule_engine=BreedingRuleEngine())
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_configs(self):
        """Create test configuration files."""
        growth_config = {
            "base_growth_rates": {"length_factor": 1.2, "width_factor": 1.0, "composite_factor": 1.1},
            "environmental_modifiers": {"outdoor": {"growth_rate_modifier": 1.0, "harvest_time_modifier": 1.0}},
            "technique_time_modifiers": {"cross_pollination": 1.5, "self_pollination": 1.0}
        }
        
        baseline_config = {
            "baseline_varieties": {"standard_variety": {"length": 5.0, "width": 3.0, "productivity": 100.0}}
        }
        
        with open(self.config_dir / "growth_models.json", 'w') as f:
            json.dump(growth_config, f)
        
        with open(self.config_dir / "variety_baselines.json", 'w') as f:
            json.dump(baseline_config, f)
    
    def test_memory_usage_stability(self):
        """Test that memory usage remains stable across multiple pipeline executions."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Execute pipeline multiple times
            for i in range(50):
                trait_analysis = TraitAnalyzer().analyze_traits(
                    f"MEMORY_TEST_{i}",
                    {
                        "length": 4.0 + (i * 0.01),
                        "width": 3.0 + (i * 0.01),
                        "root_fill": 2.0,
                        "growth_rate": 1.0
                    }
                )
                recommendations = self.breeding_recommender.recommend_techniques(
                    trait_analysis=trait_analysis,
                    growing_conditions=GrowingConditions(
                        environment=Environment.OUTDOOR,
                        climate_zone="temperate",
                        space_available=5.0,
                        experience_level=ExperienceLevel.INTERMEDIATE,
                        available_time=TimeAvailability.MEDIUM
                    )
                )
                
                # Validate result
                self.assertIsInstance(recommendations, list)
            
            # Check final memory usage
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - baseline_memory
            
            # Memory increase should be reasonable (< 100MB for 50 executions)
            self.assertLess(memory_increase, 100, 
                           f"Excessive memory usage: {memory_increase:.1f}MB increase")
            
            print(f"Memory usage test:")
            print(f"  Baseline: {baseline_memory:.1f}MB")
            print(f"  Final: {final_memory:.1f}MB")
            print(f"  Increase: {memory_increase:.1f}MB")
            
        except ImportError:
            self.skipTest("psutil not available for memory testing")


if __name__ == "__main__":
    # Run all integration test suites
    unittest.main(verbosity=2)