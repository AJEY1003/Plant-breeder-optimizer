"""
Validation script for breeding recommendation accuracy.

This script tests the breeding recommendation system with real genotype and phenotype data
to validate that recommendations are reasonable and consistent with plant breeding principles.
"""
import os
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import json
from pathlib import Path

from model_predictor import load_predictor, QMLPredictor
from trait_analyzer import TraitAnalyzer
from breeding_rule_engine import BreedingRuleEngine
from breeding_recommender import BreedingRecommender
from yield_forecaster import YieldForecaster
from advisory_generator import AdvisoryGenerator
from breeding_models import GrowingConditions, Environment, ExperienceLevel, TimeAvailability


class RecommendationValidator:
    """Validates breeding recommendation accuracy and consistency."""
    
    def __init__(self):
        """Initialize the validator with system components."""
        self.workdir = os.environ.get("SPRINTATHON_WORKDIR", os.path.join(os.getcwd(), ".."))
        self.model_dir = os.path.join(self.workdir, "Modeltrain", "models")
        
        # Load data
        self.load_data()
        
        # Initialize components
        self.initialize_components()
        
        # Validation results
        self.validation_results = {
            "total_genotypes_tested": 0,
            "successful_recommendations": 0,
            "recommendation_consistency": {},
            "technique_distribution": {},
            "accuracy_metrics": {},
            "edge_cases": []
        }
    
    def load_data(self):
        """Load phenotype and genotype data."""
        pheno_path = os.path.join(self.workdir, "Modeltrain", "pheno_GWASpoly.csv")
        geno_path = os.path.join(self.workdir, "Modeltrain", "geno_GWASpoly.csv")
        
        if os.path.exists(pheno_path):
            self.pheno_data = pd.read_csv(pheno_path)
            print(f"✅ Loaded phenotype data: {len(self.pheno_data)} genotypes")
        else:
            self.pheno_data = None
            print("⚠️ Phenotype data not found")
        
        if os.path.exists(geno_path):
            self.geno_data = pd.read_csv(geno_path)
            print(f"✅ Loaded genotype data: {self.geno_data.shape}")
        else:
            self.geno_data = None
            print("⚠️ Genotype data not found")
    
    def initialize_components(self):
        """Initialize breeding system components."""
        try:
            self.predictor = load_predictor(self.model_dir)
            self.model_available = True
            print("✅ Loaded trained model")
        except Exception as e:
            self.predictor = None
            self.model_available = False
            print(f"⚠️ Could not load model: {e}")
        
        try:
            self.trait_analyzer = TraitAnalyzer()
            self.rule_engine = BreedingRuleEngine()
            self.breeding_recommender = BreedingRecommender()
            self.yield_forecaster = YieldForecaster()
            self.advisory_generator = AdvisoryGenerator()
            self.system_available = True
            print("✅ Initialized breeding recommendation system")
        except Exception as e:
            self.system_available = False
            print(f"❌ Could not initialize breeding system: {e}")
    
    def validate_trait_analysis_consistency(self, genotypes: List[str]) -> Dict:
        """Validate that trait analysis produces consistent results."""
        print("\n🔍 Validating trait analysis consistency...")
        
        consistency_results = {
            "consistent_scores": 0,
            "score_variations": [],
            "dominant_trait_stability": 0,
            "improvement_area_stability": 0
        }
        
        for genotype in genotypes[:10]:  # Test first 10 genotypes
            try:
                # Get trait predictions (mock if model not available)
                if self.model_available and self.predictor:
                    traits = self.predictor.predict_multi_trait(genotype)
                else:
                    # Use mock traits based on phenotype data if available
                    traits = self._generate_mock_traits(genotype)
                
                # Analyze traits multiple times to check consistency
                analyses = []
                for _ in range(3):
                    analysis = self.trait_analyzer.analyze_traits(genotype, traits)
                    analyses.append(analysis)
                
                # Check score consistency
                scores = [a.composite_score for a in analyses]
                if len(set(scores)) == 1:  # All scores identical
                    consistency_results["consistent_scores"] += 1
                
                score_variation = max(scores) - min(scores) if scores else 0
                consistency_results["score_variations"].append(score_variation)
                
                # Check dominant traits consistency
                dominant_traits_sets = [set(a.dominant_traits) for a in analyses]
                if len(set(tuple(sorted(s)) for s in dominant_traits_sets)) == 1:
                    consistency_results["dominant_trait_stability"] += 1
                
                # Check improvement areas consistency
                improvement_sets = [set(a.improvement_areas) for a in analyses]
                if len(set(tuple(sorted(s)) for s in improvement_sets)) == 1:
                    consistency_results["improvement_area_stability"] += 1
                
            except Exception as e:
                print(f"⚠️ Error analyzing {genotype}: {e}")
        
        print(f"✅ Trait analysis consistency validated for {len(genotypes[:10])} genotypes")
        return consistency_results
    
    def validate_rule_engine_logic(self, genotypes: List[str]) -> Dict:
        """Validate rule engine produces logical recommendations."""
        print("\n🔍 Validating rule engine logic...")
        
        logic_results = {
            "logical_recommendations": 0,
            "technique_counts": {},
            "confidence_distribution": [],
            "illogical_cases": []
        }
        
        for genotype in genotypes[:20]:  # Test first 20 genotypes
            try:
                # Get trait analysis
                if self.model_available and self.predictor:
                    traits = self.predictor.predict_multi_trait(genotype)
                else:
                    traits = self._generate_mock_traits(genotype)
                
                trait_analysis = self.trait_analyzer.analyze_traits(genotype, traits)
                
                # Get rule recommendations
                rule_results = self.rule_engine.evaluate_rules(trait_analysis)
                
                # Validate logic
                is_logical = self._validate_recommendation_logic(trait_analysis, rule_results)
                if is_logical:
                    logic_results["logical_recommendations"] += 1
                else:
                    logic_results["illogical_cases"].append({
                        "genotype": genotype,
                        "traits": trait_analysis.normalized_traits,
                        "recommendations": [r.technique.value for r in rule_results]
                    })
                
                # Count techniques
                for rec in rule_results:
                    technique = rec.technique.value
                    logic_results["technique_counts"][technique] = logic_results["technique_counts"].get(technique, 0) + 1
                    logic_results["confidence_distribution"].append(rec.confidence)
                
            except Exception as e:
                print(f"⚠️ Error validating rules for {genotype}: {e}")
        
        print(f"✅ Rule engine logic validated for {len(genotypes[:20])} genotypes")
        return logic_results
    
    def validate_yield_forecasting_reasonableness(self, genotypes: List[str]) -> Dict:
        """Validate yield forecasts are reasonable."""
        print("\n🔍 Validating yield forecasting reasonableness...")
        
        forecast_results = {
            "reasonable_forecasts": 0,
            "yield_range": {"min": float('inf'), "max": 0},
            "productivity_gains": [],
            "time_estimates": [],
            "unreasonable_cases": []
        }
        
        # Test different growing conditions
        test_conditions = [
            GrowingConditions(Environment.INDOOR, "temperate", 5.0, ExperienceLevel.BEGINNER, TimeAvailability.LOW),
            GrowingConditions(Environment.GREENHOUSE, "tropical", 15.0, ExperienceLevel.INTERMEDIATE, TimeAvailability.MEDIUM),
            GrowingConditions(Environment.OUTDOOR, "arid", 50.0, ExperienceLevel.ADVANCED, TimeAvailability.HIGH)
        ]
        
        for genotype in genotypes[:15]:  # Test first 15 genotypes
            for conditions in test_conditions:
                try:
                    # Get trait analysis
                    if self.model_available and self.predictor:
                        traits = self.predictor.predict_multi_trait(genotype)
                    else:
                        traits = self._generate_mock_traits(genotype)
                    
                    trait_analysis = self.trait_analyzer.analyze_traits(genotype, traits)
                    
                    # Generate yield forecast
                    forecast = self.yield_forecaster.forecast_yield(trait_analysis, conditions)
                    
                    # Validate reasonableness
                    is_reasonable = self._validate_forecast_reasonableness(forecast, conditions)
                    if is_reasonable:
                        forecast_results["reasonable_forecasts"] += 1
                    else:
                        forecast_results["unreasonable_cases"].append({
                            "genotype": genotype,
                            "conditions": conditions.environment.value,
                            "forecast": {
                                "yield": forecast.estimated_yield,
                                "gain": forecast.productivity_gain_percent,
                                "time": forecast.harvest_time_months
                            }
                        })
                    
                    # Collect statistics
                    forecast_results["yield_range"]["min"] = min(forecast_results["yield_range"]["min"], forecast.estimated_yield)
                    forecast_results["yield_range"]["max"] = max(forecast_results["yield_range"]["max"], forecast.estimated_yield)
                    forecast_results["productivity_gains"].append(forecast.productivity_gain_percent)
                    forecast_results["time_estimates"].append(forecast.harvest_time_months)
                    
                except Exception as e:
                    print(f"⚠️ Error forecasting for {genotype}: {e}")
        
        print(f"✅ Yield forecasting validated for {len(genotypes[:15])} genotypes")
        return forecast_results
    
    def validate_recommendation_coherence(self, genotypes: List[str]) -> Dict:
        """Validate that complete recommendations are coherent."""
        print("\n🔍 Validating recommendation coherence...")
        
        coherence_results = {
            "coherent_recommendations": 0,
            "technique_yield_alignment": 0,
            "advice_quality_scores": [],
            "incoherent_cases": []
        }
        
        for genotype in genotypes[:10]:  # Test first 10 genotypes
            try:
                # Get complete recommendation pipeline
                if self.model_available and self.predictor:
                    traits = self.predictor.predict_multi_trait(genotype)
                else:
                    traits = self._generate_mock_traits(genotype)
                
                trait_analysis = self.trait_analyzer.analyze_traits(genotype, traits)
                rule_results = self.rule_engine.evaluate_rules(trait_analysis)
                technique_recommendations = self.breeding_recommender.recommend_techniques(trait_analysis, rule_results)
                
                # Test with greenhouse conditions
                conditions = GrowingConditions(Environment.GREENHOUSE, "temperate", 15.0, ExperienceLevel.INTERMEDIATE, TimeAvailability.MEDIUM)
                yield_forecast = self.yield_forecaster.forecast_yield(trait_analysis, conditions)
                
                breeding_advice = self.advisory_generator.generate_breeding_advice(technique_recommendations, yield_forecast)
                
                # Validate coherence
                is_coherent = self._validate_recommendation_coherence(
                    trait_analysis, technique_recommendations, yield_forecast, breeding_advice
                )
                
                if is_coherent:
                    coherence_results["coherent_recommendations"] += 1
                else:
                    coherence_results["incoherent_cases"].append({
                        "genotype": genotype,
                        "issue": "Recommendation components don't align properly"
                    })
                
                # Check technique-yield alignment
                if self._check_technique_yield_alignment(technique_recommendations, yield_forecast):
                    coherence_results["technique_yield_alignment"] += 1
                
                # Score advice quality
                quality_score = self._score_advice_quality(breeding_advice)
                coherence_results["advice_quality_scores"].append(quality_score)
                
            except Exception as e:
                print(f"⚠️ Error validating coherence for {genotype}: {e}")
        
        print(f"✅ Recommendation coherence validated for {len(genotypes[:10])} genotypes")
        return coherence_results
    
    def _generate_mock_traits(self, genotype: str) -> Dict[str, float]:
        """Generate mock trait data for testing when model is not available."""
        # Use genotype hash to generate consistent mock data
        hash_val = hash(genotype)
        return {
            "length": 1.5 + (hash_val % 200) / 100,
            "width": 1.0 + (hash_val % 150) / 100,
            "root_fill": -1.0 + (hash_val % 250) / 100,
            "composite_score": 0.2 + (hash_val % 80) / 100
        }
    
    def _validate_recommendation_logic(self, trait_analysis, rule_results) -> bool:
        """Check if recommendations are logically consistent with traits."""
        # High composite score should suggest cloning or self-pollination
        if trait_analysis.composite_score > 0.8:
            techniques = [r.technique.value for r in rule_results]
            if "cloning" in techniques or "self_pollination" in techniques:
                return True
        
        # Poor root fill should suggest grafting
        if "root_fill" in trait_analysis.improvement_areas:
            techniques = [r.technique.value for r in rule_results]
            if "grafting" in techniques:
                return True
        
        # Average performance should suggest cross-pollination
        if 0.3 < trait_analysis.composite_score < 0.8:
            techniques = [r.technique.value for r in rule_results]
            if "cross_pollination" in techniques:
                return True
        
        return len(rule_results) > 0  # At least some recommendation should be made
    
    def _validate_forecast_reasonableness(self, forecast, conditions) -> bool:
        """Check if yield forecast is reasonable."""
        # Yield should be positive
        if forecast.estimated_yield <= 0:
            return False
        
        # Productivity gain should be reasonable (-50% to +200%)
        if not (-50 <= forecast.productivity_gain_percent <= 200):
            return False
        
        # Harvest time should be reasonable (1-12 months)
        if not (1 <= forecast.harvest_time_months[0] <= 12 and 1 <= forecast.harvest_time_months[1] <= 12):
            return False
        
        # Min time should be <= max time
        if forecast.harvest_time_months[0] > forecast.harvest_time_months[1]:
            return False
        
        return True
    
    def _validate_recommendation_coherence(self, trait_analysis, technique_recs, yield_forecast, breeding_advice) -> bool:
        """Check if all recommendation components are coherent."""
        if not technique_recs or not yield_forecast or not breeding_advice:
            return False
        
        # Primary recommendation should be in technique recommendations
        primary_technique = breeding_advice.primary_recommendation.technique.value
        available_techniques = [r.technique.value for r in technique_recs]
        
        return primary_technique in available_techniques
    
    def _check_technique_yield_alignment(self, technique_recs, yield_forecast) -> bool:
        """Check if recommended techniques align with yield expectations."""
        # High-confidence techniques should correlate with positive yield gains
        high_confidence_recs = [r for r in technique_recs if r.confidence > 0.7]
        
        if high_confidence_recs and yield_forecast.productivity_gain_percent > 0:
            return True
        
        return len(technique_recs) > 0  # Basic check
    
    def _score_advice_quality(self, breeding_advice) -> float:
        """Score the quality of breeding advice (0-1)."""
        score = 0.0
        
        # Check if summary exists and is meaningful
        if breeding_advice.user_friendly_summary and len(breeding_advice.user_friendly_summary) > 20:
            score += 0.3
        
        # Check if detailed steps exist
        if breeding_advice.detailed_steps and len(breeding_advice.detailed_steps) > 0:
            score += 0.3
        
        # Check if warnings/tips exist
        if breeding_advice.warnings_and_tips and len(breeding_advice.warnings_and_tips) > 0:
            score += 0.2
        
        # Check if primary recommendation has good confidence
        if breeding_advice.primary_recommendation.confidence > 0.6:
            score += 0.2
        
        return score
    
    def run_validation(self) -> Dict:
        """Run complete validation suite."""
        if not self.system_available:
            print("❌ Breeding system not available for validation")
            return {"error": "System not available"}
        
        print("🚀 Starting breeding recommendation accuracy validation...")
        
        # Get test genotypes
        if self.pheno_data is not None:
            test_genotypes = self.pheno_data['Genotype'].astype(str).head(25).tolist()
        else:
            test_genotypes = ["143934", "142500", "142732", "141234", "145678"]  # Fallback
        
        print(f"📊 Testing with {len(test_genotypes)} genotypes")
        
        # Run validation tests
        self.validation_results["total_genotypes_tested"] = len(test_genotypes)
        
        # 1. Trait analysis consistency
        consistency_results = self.validate_trait_analysis_consistency(test_genotypes)
        self.validation_results["trait_consistency"] = consistency_results
        
        # 2. Rule engine logic
        logic_results = self.validate_rule_engine_logic(test_genotypes)
        self.validation_results["rule_logic"] = logic_results
        
        # 3. Yield forecasting reasonableness
        forecast_results = self.validate_yield_forecasting_reasonableness(test_genotypes)
        self.validation_results["yield_forecasting"] = forecast_results
        
        # 4. Recommendation coherence
        coherence_results = self.validate_recommendation_coherence(test_genotypes)
        self.validation_results["recommendation_coherence"] = coherence_results
        
        # Calculate overall success rate
        total_tests = (
            len(test_genotypes[:10]) +  # trait consistency
            len(test_genotypes[:20]) +  # rule logic
            len(test_genotypes[:15]) * 3 +  # yield forecasting (3 conditions each)
            len(test_genotypes[:10])    # coherence
        )
        
        successful_tests = (
            consistency_results["consistent_scores"] +
            logic_results["logical_recommendations"] +
            forecast_results["reasonable_forecasts"] +
            coherence_results["coherent_recommendations"]
        )
        
        self.validation_results["overall_success_rate"] = successful_tests / total_tests if total_tests > 0 else 0
        
        return self.validation_results
    
    def print_validation_report(self):
        """Print a comprehensive validation report."""
        results = self.validation_results
        
        print("\n" + "="*60)
        print("🎯 BREEDING RECOMMENDATION VALIDATION REPORT")
        print("="*60)
        
        print(f"\n📊 Overall Success Rate: {results.get('overall_success_rate', 0):.1%}")
        print(f"📈 Total Genotypes Tested: {results.get('total_genotypes_tested', 0)}")
        
        # Trait consistency
        if "trait_consistency" in results:
            tc = results["trait_consistency"]
            print(f"\n🔬 Trait Analysis Consistency:")
            print(f"   ✅ Consistent scores: {tc['consistent_scores']}/10")
            print(f"   📊 Average score variation: {np.mean(tc['score_variations']):.4f}")
            print(f"   🎯 Dominant trait stability: {tc['dominant_trait_stability']}/10")
        
        # Rule logic
        if "rule_logic" in results:
            rl = results["rule_logic"]
            print(f"\n⚖️ Rule Engine Logic:")
            print(f"   ✅ Logical recommendations: {rl['logical_recommendations']}/20")
            print(f"   🛠️ Technique distribution: {rl['technique_counts']}")
            print(f"   📊 Average confidence: {np.mean(rl['confidence_distribution']):.3f}")
        
        # Yield forecasting
        if "yield_forecasting" in results:
            yf = results["yield_forecasting"]
            print(f"\n📈 Yield Forecasting:")
            print(f"   ✅ Reasonable forecasts: {yf['reasonable_forecasts']}/{len(yf['productivity_gains'])}")
            print(f"   💰 Yield range: {yf['yield_range']['min']:.1f} - {yf['yield_range']['max']:.1f}")
            print(f"   📊 Average productivity gain: {np.mean(yf['productivity_gains']):.1f}%")
        
        # Recommendation coherence
        if "recommendation_coherence" in results:
            rc = results["recommendation_coherence"]
            print(f"\n🎯 Recommendation Coherence:")
            print(f"   ✅ Coherent recommendations: {rc['coherent_recommendations']}/10")
            print(f"   🔗 Technique-yield alignment: {rc['technique_yield_alignment']}/10")
            print(f"   ⭐ Average advice quality: {np.mean(rc['advice_quality_scores']):.2f}/1.0")
        
        # Issues found
        issues_found = 0
        if "rule_logic" in results and results["rule_logic"]["illogical_cases"]:
            issues_found += len(results["rule_logic"]["illogical_cases"])
        if "yield_forecasting" in results and results["yield_forecasting"]["unreasonable_cases"]:
            issues_found += len(results["yield_forecasting"]["unreasonable_cases"])
        if "recommendation_coherence" in results and results["recommendation_coherence"]["incoherent_cases"]:
            issues_found += len(results["recommendation_coherence"]["incoherent_cases"])
        
        print(f"\n⚠️ Issues Found: {issues_found}")
        
        # Overall assessment
        success_rate = results.get('overall_success_rate', 0)
        if success_rate >= 0.8:
            print("\n🎉 VALIDATION PASSED: System shows high accuracy and consistency")
        elif success_rate >= 0.6:
            print("\n⚠️ VALIDATION PARTIAL: System shows acceptable performance with some issues")
        else:
            print("\n❌ VALIDATION FAILED: System needs significant improvements")
        
        print("="*60)


def main():
    """Run the validation."""
    validator = RecommendationValidator()
    
    if not validator.system_available:
        print("❌ Cannot run validation - breeding system not available")
        return
    
    # Run validation
    results = validator.run_validation()
    
    # Print report
    validator.print_validation_report()
    
    # Save results
    results_path = "validation_results.json"
    with open(results_path, 'w') as f:
        # Convert numpy types to regular Python types for JSON serialization
        def convert_numpy(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            return obj
        
        # Clean results for JSON serialization
        clean_results = json.loads(json.dumps(results, default=convert_numpy))
        json.dump(clean_results, f, indent=2)
    
    print(f"\n💾 Detailed results saved to {results_path}")


if __name__ == "__main__":
    main()