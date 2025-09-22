"""
User Acceptance Testing for Breeding Recommendations System.

This script simulates user acceptance testing with the target audience (home growers)
to validate recommendation usefulness, clarity, and completeness.
"""
import json
import os
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
import pandas as pd
from pathlib import Path

from model_predictor import load_predictor, QMLPredictor
from trait_analyzer import TraitAnalyzer
from breeding_rule_engine import BreedingRuleEngine
from breeding_recommender import BreedingRecommender
from yield_forecaster import YieldForecaster
from advisory_generator import AdvisoryGenerator
from breeding_models import GrowingConditions, Environment, ExperienceLevel, TimeAvailability


@dataclass
class UserProfile:
    """Represents a target user profile for testing."""
    name: str
    experience_level: ExperienceLevel
    environment: Environment
    space_available: float
    available_time: TimeAvailability
    climate_zone: str
    primary_goals: List[str]
    technical_comfort: str  # "low", "medium", "high"


@dataclass
class TestScenario:
    """Represents a specific testing scenario."""
    scenario_name: str
    user_profile: UserProfile
    test_genotype: str
    expected_outcomes: List[str]
    success_criteria: Dict[str, Any]


@dataclass
class UserFeedback:
    """Represents user feedback on recommendations."""
    clarity_score: float  # 1-5 scale
    usefulness_score: float  # 1-5 scale
    completeness_score: float  # 1-5 scale
    actionability_score: float  # 1-5 scale
    confidence_score: float  # 1-5 scale
    comments: List[str]
    would_follow_advice: bool
    missing_information: List[str]


class UserAcceptanceTester:
    """Conducts user acceptance testing for breeding recommendations."""
    
    def __init__(self):
        """Initialize the user acceptance tester."""
        self.workdir = os.environ.get("SPRINTATHON_WORKDIR", os.path.join(os.getcwd(), ".."))
        self.model_dir = os.path.join(self.workdir, "Modeltrain", "models")
        
        # Initialize system components
        self.initialize_system()
        
        # Define user profiles representing target audience
        self.user_profiles = self.create_user_profiles()
        
        # Define test scenarios
        self.test_scenarios = self.create_test_scenarios()
        
        # Results storage
        self.test_results = {
            "total_scenarios": 0,
            "passed_scenarios": 0,
            "user_feedback": [],
            "clarity_metrics": {},
            "usefulness_metrics": {},
            "completeness_metrics": {},
            "recommendations_by_profile": {},
            "issues_found": []
        }
    
    def initialize_system(self):
        """Initialize the breeding recommendation system."""
        try:
            self.predictor = load_predictor(self.model_dir)
            self.model_available = True
            print("✅ Loaded trained model for UAT")
        except Exception as e:
            self.predictor = None
            self.model_available = False
            print(f"⚠️ Model not available for UAT: {e}")
        
        try:
            self.trait_analyzer = TraitAnalyzer()
            self.rule_engine = BreedingRuleEngine()
            self.breeding_recommender = BreedingRecommender()
            self.yield_forecaster = YieldForecaster()
            self.advisory_generator = AdvisoryGenerator()
            self.system_available = True
            print("✅ Initialized breeding system for UAT")
        except Exception as e:
            self.system_available = False
            print(f"❌ Could not initialize system for UAT: {e}")
    
    def create_user_profiles(self) -> List[UserProfile]:
        """Create representative user profiles for testing."""
        return [
            UserProfile(
                name="Beginner Home Gardener",
                experience_level=ExperienceLevel.BEGINNER,
                environment=Environment.INDOOR,
                space_available=2.0,
                available_time=TimeAvailability.LOW,
                climate_zone="temperate",
                primary_goals=["Learn plant breeding", "Grow better vegetables"],
                technical_comfort="low"
            ),
            UserProfile(
                name="Intermediate Rooftop Grower",
                experience_level=ExperienceLevel.INTERMEDIATE,
                environment=Environment.OUTDOOR,
                space_available=10.0,
                available_time=TimeAvailability.MEDIUM,
                climate_zone="urban temperate",
                primary_goals=["Increase yield", "Develop disease resistance"],
                technical_comfort="medium"
            ),
            UserProfile(
                name="Advanced Greenhouse Enthusiast",
                experience_level=ExperienceLevel.ADVANCED,
                environment=Environment.GREENHOUSE,
                space_available=25.0,
                available_time=TimeAvailability.HIGH,
                climate_zone="controlled environment",
                primary_goals=["Optimize traits", "Develop new varieties"],
                technical_comfort="high"
            ),
            UserProfile(
                name="Small-Scale Urban Farmer",
                experience_level=ExperienceLevel.INTERMEDIATE,
                environment=Environment.OUTDOOR,
                space_available=50.0,
                available_time=TimeAvailability.MEDIUM,
                climate_zone="subtropical",
                primary_goals=["Commercial viability", "Sustainable production"],
                technical_comfort="medium"
            ),
            UserProfile(
                name="Hobbyist Container Gardener",
                experience_level=ExperienceLevel.BEGINNER,
                environment=Environment.INDOOR,
                space_available=1.0,
                available_time=TimeAvailability.LOW,
                climate_zone="apartment",
                primary_goals=["Fresh food", "Learning experience"],
                technical_comfort="low"
            )
        ]
    
    def create_test_scenarios(self) -> List[TestScenario]:
        """Create test scenarios combining user profiles with genotypes."""
        # Get test genotypes
        pheno_path = os.path.join(self.workdir, "Modeltrain", "pheno_GWASpoly.csv")
        if os.path.exists(pheno_path):
            pheno_data = pd.read_csv(pheno_path)
            test_genotypes = pheno_data['Genotype'].astype(str).head(10).tolist()
        else:
            test_genotypes = ["143934", "142500", "142732", "141234", "145678"]
        
        scenarios = []
        for i, profile in enumerate(self.user_profiles):
            genotype = test_genotypes[i % len(test_genotypes)]
            
            scenario = TestScenario(
                scenario_name=f"{profile.name} - Genotype {genotype}",
                user_profile=profile,
                test_genotype=genotype,
                expected_outcomes=[
                    "Clear breeding technique recommendation",
                    "Understandable yield forecast",
                    "Step-by-step guidance",
                    "Resource requirements list",
                    "Time expectations"
                ],
                success_criteria={
                    "min_clarity_score": 3.5,
                    "min_usefulness_score": 3.5,
                    "min_completeness_score": 3.0,
                    "min_actionability_score": 3.5,
                    "must_follow_advice": True
                }
            )
            scenarios.append(scenario)
        
        return scenarios
    
    def test_recommendation_clarity(self, recommendation: Dict[str, Any], user_profile: UserProfile) -> float:
        """Test how clear and understandable the recommendation is for the user."""
        clarity_score = 5.0  # Start with perfect score
        
        # Check if technical jargon is appropriate for user's comfort level
        user_friendly_summary = recommendation.get("user_friendly_advice", "")
        if user_profile.technical_comfort == "low":
            # Penalize for technical terms that beginners might not understand
            technical_terms = ["z-score", "composite_score", "normalized", "phenotype", "genotype"]
            for term in technical_terms:
                if term.lower() in user_friendly_summary.lower():
                    clarity_score -= 0.3
        
        # Check if summary exists and is meaningful
        if not user_friendly_summary or len(user_friendly_summary) < 20:
            clarity_score -= 1.0
        
        # Check if recommendations exist
        recommendations = recommendation.get("recommendations", [])
        if not recommendations:
            clarity_score -= 2.0
        else:
            # Check if reasoning is provided
            for rec in recommendations:
                if not rec.get("reasoning") or len(rec.get("reasoning", "")) < 10:
                    clarity_score -= 0.5
        
        # Check yield forecast clarity
        yield_forecast = recommendation.get("yield_forecast")
        if yield_forecast:
            if yield_forecast.get("estimated_yield") is None:
                clarity_score -= 0.5
            if yield_forecast.get("harvest_time_months") is None:
                clarity_score -= 0.5
        else:
            clarity_score -= 1.0
        
        return max(1.0, min(5.0, clarity_score))
    
    def test_recommendation_usefulness(self, recommendation: Dict[str, Any], user_profile: UserProfile) -> float:
        """Test how useful the recommendation is for the user's goals."""
        usefulness_score = 5.0  # Start with perfect score
        
        recommendations = recommendation.get("recommendations", [])
        if not recommendations:
            return 1.0
        
        # Check if recommendations align with user's experience level
        primary_rec = recommendations[0] if recommendations else {}
        technique = primary_rec.get("technique", "")
        
        # Beginners should get simpler techniques
        if user_profile.experience_level == ExperienceLevel.BEGINNER:
            if technique in ["grafting"]:  # Complex techniques
                usefulness_score -= 1.0
            elif technique in ["cloning", "self_pollination"]:  # Simpler techniques
                usefulness_score += 0.5
        
        # Advanced users should get sophisticated recommendations
        elif user_profile.experience_level == ExperienceLevel.ADVANCED:
            if technique in ["cross_pollination", "grafting"]:  # Complex techniques
                usefulness_score += 0.5
        
        # Check if space requirements are considered
        if user_profile.space_available < 5.0:  # Small space
            # Should recommend space-efficient techniques
            if technique in ["cloning", "self_pollination"]:
                usefulness_score += 0.3
        
        # Check if time constraints are considered
        if user_profile.available_time == TimeAvailability.LOW:
            # Should recommend low-maintenance techniques
            if technique in ["cloning", "self_pollination"]:
                usefulness_score += 0.3
        
        # Check confidence levels
        confidence = primary_rec.get("confidence", 0)
        if confidence < 0.5:
            usefulness_score -= 1.0
        elif confidence > 0.8:
            usefulness_score += 0.3
        
        return max(1.0, min(5.0, usefulness_score))
    
    def test_recommendation_completeness(self, recommendation: Dict[str, Any], user_profile: UserProfile) -> float:
        """Test how complete the recommendation is."""
        completeness_score = 5.0  # Start with perfect score
        
        # Check for essential components
        required_components = [
            ("recommendations", "Breeding technique recommendations"),
            ("yield_forecast", "Yield forecast information"),
            ("user_friendly_advice", "User-friendly summary")
        ]
        
        for component, description in required_components:
            if not recommendation.get(component):
                completeness_score -= 1.0
        
        # Check recommendation details
        recommendations = recommendation.get("recommendations", [])
        if recommendations:
            primary_rec = recommendations[0]
            
            # Check for detailed information
            if not primary_rec.get("reasoning"):
                completeness_score -= 0.5
            if not primary_rec.get("success_rate"):
                completeness_score -= 0.3
            if not primary_rec.get("time_to_results"):
                completeness_score -= 0.3
        
        # Check yield forecast details
        yield_forecast = recommendation.get("yield_forecast")
        if yield_forecast:
            if yield_forecast.get("productivity_gain_percent") is None:
                completeness_score -= 0.3
            if yield_forecast.get("harvest_time_months") is None:
                completeness_score -= 0.3
        
        return max(1.0, min(5.0, completeness_score))
    
    def test_recommendation_actionability(self, recommendation: Dict[str, Any], user_profile: UserProfile) -> float:
        """Test how actionable the recommendation is."""
        actionability_score = 5.0  # Start with perfect score
        
        user_friendly_advice = recommendation.get("user_friendly_advice", "")
        
        # Check if specific actions are mentioned
        action_indicators = ["cross", "plant", "collect", "apply", "monitor", "harvest"]
        action_count = sum(1 for indicator in action_indicators if indicator.lower() in user_friendly_advice.lower())
        
        if action_count == 0:
            actionability_score -= 2.0
        elif action_count < 3:
            actionability_score -= 1.0
        
        # Check if timing information is provided
        timing_indicators = ["month", "week", "day", "time", "when", "after"]
        timing_count = sum(1 for indicator in timing_indicators if indicator.lower() in user_friendly_advice.lower())
        
        if timing_count == 0:
            actionability_score -= 1.0
        
        # Check if resource information is implied
        resource_indicators = ["need", "require", "use", "tool", "material", "equipment"]
        resource_count = sum(1 for indicator in resource_indicators if indicator.lower() in user_friendly_advice.lower())
        
        if resource_count == 0:
            actionability_score -= 0.5
        
        return max(1.0, min(5.0, actionability_score))
    
    def simulate_user_feedback(self, recommendation: Dict[str, Any], user_profile: UserProfile) -> UserFeedback:
        """Simulate user feedback based on recommendation quality."""
        clarity_score = self.test_recommendation_clarity(recommendation, user_profile)
        usefulness_score = self.test_recommendation_usefulness(recommendation, user_profile)
        completeness_score = self.test_recommendation_completeness(recommendation, user_profile)
        actionability_score = self.test_recommendation_actionability(recommendation, user_profile)
        
        # Confidence score is average of other scores
        confidence_score = (clarity_score + usefulness_score + completeness_score + actionability_score) / 4
        
        # Would follow advice if scores are generally good
        would_follow = (clarity_score >= 3.0 and usefulness_score >= 3.0 and 
                       completeness_score >= 2.5 and actionability_score >= 3.0)
        
        # Generate comments based on scores
        comments = []
        if clarity_score < 3.0:
            comments.append("The recommendation was hard to understand")
        if usefulness_score < 3.0:
            comments.append("The advice doesn't seem relevant to my situation")
        if completeness_score < 3.0:
            comments.append("I feel like important information is missing")
        if actionability_score < 3.0:
            comments.append("I'm not sure what specific steps to take")
        
        if all(score >= 4.0 for score in [clarity_score, usefulness_score, completeness_score, actionability_score]):
            comments.append("Excellent recommendation - very helpful!")
        
        # Identify missing information based on user profile
        missing_information = []
        if user_profile.technical_comfort == "low" and clarity_score < 4.0:
            missing_information.append("Simpler explanations of technical terms")
        if user_profile.space_available < 5.0 and "space" not in recommendation.get("user_friendly_advice", "").lower():
            missing_information.append("Space-specific guidance")
        if user_profile.available_time == TimeAvailability.LOW and "time" not in recommendation.get("user_friendly_advice", "").lower():
            missing_information.append("Time requirement details")
        
        return UserFeedback(
            clarity_score=clarity_score,
            usefulness_score=usefulness_score,
            completeness_score=completeness_score,
            actionability_score=actionability_score,
            confidence_score=confidence_score,
            comments=comments,
            would_follow_advice=would_follow,
            missing_information=missing_information
        )
    
    def run_scenario_test(self, scenario: TestScenario) -> Tuple[bool, UserFeedback, Dict[str, Any]]:
        """Run a single test scenario."""
        if not self.system_available:
            return False, None, {"error": "System not available"}
        
        try:
            # Get trait predictions
            if self.model_available and self.predictor:
                traits = self.predictor.predict_multi_trait(scenario.test_genotype)
            else:
                # Use mock traits for testing
                traits = self._generate_mock_traits(scenario.test_genotype)
            
            # Create growing conditions from user profile
            growing_conditions = GrowingConditions(
                environment=scenario.user_profile.environment,
                climate_zone=scenario.user_profile.climate_zone,
                space_available=scenario.user_profile.space_available,
                experience_level=scenario.user_profile.experience_level,
                available_time=scenario.user_profile.available_time
            )
            
            # Generate complete recommendation
            trait_analysis = self.trait_analyzer.analyze_traits(scenario.test_genotype, traits)
            rule_results = self.rule_engine.evaluate_rules(trait_analysis)
            technique_recommendations = self.breeding_recommender.recommend_techniques(trait_analysis, rule_results)
            yield_forecast = self.yield_forecaster.forecast_yield(trait_analysis, growing_conditions)
            breeding_advice = self.advisory_generator.generate_breeding_advice(technique_recommendations, yield_forecast)
            
            # Format recommendation for user testing
            recommendation = {
                "genotype": scenario.test_genotype,
                "trait_analysis": {
                    "composite_score": trait_analysis.composite_score,
                    "breeding_potential": trait_analysis.breeding_potential,
                    "dominant_traits": trait_analysis.dominant_traits,
                    "improvement_areas": trait_analysis.improvement_areas
                },
                "recommendations": [
                    {
                        "technique": rec.technique.value,
                        "confidence": rec.confidence,
                        "reasoning": rec.reasoning,
                        "success_rate": rec.success_rate,
                        "time_to_results": rec.time_to_results
                    } for rec in technique_recommendations
                ],
                "yield_forecast": {
                    "estimated_yield": yield_forecast.estimated_yield,
                    "productivity_gain_percent": yield_forecast.productivity_gain_percent,
                    "harvest_time_months": yield_forecast.harvest_time_months
                },
                "user_friendly_advice": breeding_advice.user_friendly_summary
            }
            
            # Simulate user feedback
            user_feedback = self.simulate_user_feedback(recommendation, scenario.user_profile)
            
            # Check if scenario passes success criteria
            success_criteria = scenario.success_criteria
            passes = (
                user_feedback.clarity_score >= success_criteria.get("min_clarity_score", 3.5) and
                user_feedback.usefulness_score >= success_criteria.get("min_usefulness_score", 3.5) and
                user_feedback.completeness_score >= success_criteria.get("min_completeness_score", 3.0) and
                user_feedback.actionability_score >= success_criteria.get("min_actionability_score", 3.5) and
                (not success_criteria.get("must_follow_advice", False) or user_feedback.would_follow_advice)
            )
            
            return passes, user_feedback, recommendation
            
        except Exception as e:
            return False, None, {"error": str(e)}
    
    def _generate_mock_traits(self, genotype: str) -> Dict[str, float]:
        """Generate mock trait data for testing."""
        hash_val = hash(genotype)
        return {
            "length": 1.5 + (hash_val % 200) / 100,
            "width": 1.0 + (hash_val % 150) / 100,
            "root_fill": -1.0 + (hash_val % 250) / 100,
            "composite_score": 0.2 + (hash_val % 80) / 100
        }
    
    def run_user_acceptance_testing(self) -> Dict[str, Any]:
        """Run complete user acceptance testing suite."""
        if not self.system_available:
            return {"error": "System not available for UAT"}
        
        print("🎯 Starting User Acceptance Testing for Breeding Recommendations")
        print(f"📊 Testing {len(self.test_scenarios)} scenarios with {len(self.user_profiles)} user profiles")
        
        self.test_results["total_scenarios"] = len(self.test_scenarios)
        
        for i, scenario in enumerate(self.test_scenarios):
            print(f"\n🧪 Testing Scenario {i+1}: {scenario.scenario_name}")
            
            passes, feedback, recommendation = self.run_scenario_test(scenario)
            
            if passes:
                self.test_results["passed_scenarios"] += 1
                print(f"   ✅ PASSED")
            else:
                print(f"   ❌ FAILED")
                if feedback:
                    print(f"      Issues: {', '.join(feedback.comments)}")
            
            if feedback:
                self.test_results["user_feedback"].append({
                    "scenario": scenario.scenario_name,
                    "user_profile": scenario.user_profile.name,
                    "feedback": feedback,
                    "recommendation": recommendation
                })
                
                # Track metrics by user profile
                profile_name = scenario.user_profile.name
                if profile_name not in self.test_results["recommendations_by_profile"]:
                    self.test_results["recommendations_by_profile"][profile_name] = []
                
                self.test_results["recommendations_by_profile"][profile_name].append({
                    "clarity": feedback.clarity_score,
                    "usefulness": feedback.usefulness_score,
                    "completeness": feedback.completeness_score,
                    "actionability": feedback.actionability_score,
                    "would_follow": feedback.would_follow_advice
                })
        
        # Calculate aggregate metrics
        self._calculate_aggregate_metrics()
        
        return self.test_results
    
    def _calculate_aggregate_metrics(self):
        """Calculate aggregate metrics from all feedback."""
        all_feedback = [result["feedback"] for result in self.test_results["user_feedback"]]
        
        if not all_feedback:
            return
        
        # Overall metrics
        self.test_results["clarity_metrics"] = {
            "average": sum(f.clarity_score for f in all_feedback) / len(all_feedback),
            "min": min(f.clarity_score for f in all_feedback),
            "max": max(f.clarity_score for f in all_feedback)
        }
        
        self.test_results["usefulness_metrics"] = {
            "average": sum(f.usefulness_score for f in all_feedback) / len(all_feedback),
            "min": min(f.usefulness_score for f in all_feedback),
            "max": max(f.usefulness_score for f in all_feedback)
        }
        
        self.test_results["completeness_metrics"] = {
            "average": sum(f.completeness_score for f in all_feedback) / len(all_feedback),
            "min": min(f.completeness_score for f in all_feedback),
            "max": max(f.completeness_score for f in all_feedback)
        }
        
        # Actionability and follow rate
        self.test_results["actionability_average"] = sum(f.actionability_score for f in all_feedback) / len(all_feedback)
        self.test_results["would_follow_rate"] = sum(1 for f in all_feedback if f.would_follow_advice) / len(all_feedback)
        
        # Common issues
        all_comments = []
        all_missing = []
        for f in all_feedback:
            all_comments.extend(f.comments)
            all_missing.extend(f.missing_information)
        
        # Count common issues
        comment_counts = {}
        for comment in all_comments:
            comment_counts[comment] = comment_counts.get(comment, 0) + 1
        
        missing_counts = {}
        for missing in all_missing:
            missing_counts[missing] = missing_counts.get(missing, 0) + 1
        
        self.test_results["common_issues"] = sorted(comment_counts.items(), key=lambda x: x[1], reverse=True)
        self.test_results["common_missing_info"] = sorted(missing_counts.items(), key=lambda x: x[1], reverse=True)
    
    def print_uat_report(self):
        """Print comprehensive UAT report."""
        results = self.test_results
        
        print("\n" + "="*70)
        print("🎯 USER ACCEPTANCE TESTING REPORT")
        print("="*70)
        
        # Overall results
        total = results["total_scenarios"]
        passed = results["passed_scenarios"]
        success_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"\n📊 Overall Results:")
        print(f"   ✅ Scenarios Passed: {passed}/{total} ({success_rate:.1f}%)")
        print(f"   👥 User Profiles Tested: {len(self.user_profiles)}")
        
        # Quality metrics
        if "clarity_metrics" in results:
            print(f"\n📝 Clarity Metrics:")
            print(f"   Average: {results['clarity_metrics']['average']:.2f}/5.0")
            print(f"   Range: {results['clarity_metrics']['min']:.1f} - {results['clarity_metrics']['max']:.1f}")
        
        if "usefulness_metrics" in results:
            print(f"\n💡 Usefulness Metrics:")
            print(f"   Average: {results['usefulness_metrics']['average']:.2f}/5.0")
            print(f"   Range: {results['usefulness_metrics']['min']:.1f} - {results['usefulness_metrics']['max']:.1f}")
        
        if "completeness_metrics" in results:
            print(f"\n📋 Completeness Metrics:")
            print(f"   Average: {results['completeness_metrics']['average']:.2f}/5.0")
            print(f"   Range: {results['completeness_metrics']['min']:.1f} - {results['completeness_metrics']['max']:.1f}")
        
        print(f"\n🎯 Actionability Average: {results.get('actionability_average', 0):.2f}/5.0")
        print(f"👍 Would Follow Advice: {results.get('would_follow_rate', 0)*100:.1f}%")
        
        # User profile breakdown
        print(f"\n👥 Results by User Profile:")
        for profile_name, profile_results in results.get("recommendations_by_profile", {}).items():
            if profile_results:
                avg_clarity = sum(r["clarity"] for r in profile_results) / len(profile_results)
                avg_usefulness = sum(r["usefulness"] for r in profile_results) / len(profile_results)
                follow_rate = sum(1 for r in profile_results if r["would_follow"]) / len(profile_results)
                
                print(f"   {profile_name}:")
                print(f"     Clarity: {avg_clarity:.2f}, Usefulness: {avg_usefulness:.2f}, Follow Rate: {follow_rate*100:.0f}%")
        
        # Common issues
        if "common_issues" in results and results["common_issues"]:
            print(f"\n⚠️ Most Common Issues:")
            for issue, count in results["common_issues"][:3]:
                print(f"   • {issue} ({count} times)")
        
        if "common_missing_info" in results and results["common_missing_info"]:
            print(f"\n📝 Most Requested Missing Information:")
            for missing, count in results["common_missing_info"][:3]:
                print(f"   • {missing} ({count} times)")
        
        # Overall assessment
        if success_rate >= 80 and results.get("would_follow_rate", 0) >= 0.8:
            print(f"\n🎉 UAT PASSED: System meets user acceptance criteria")
        elif success_rate >= 60 and results.get("would_follow_rate", 0) >= 0.6:
            print(f"\n⚠️ UAT PARTIAL: System shows promise but needs improvements")
        else:
            print(f"\n❌ UAT FAILED: System needs significant user experience improvements")
        
        print("="*70)


def main():
    """Run user acceptance testing."""
    tester = UserAcceptanceTester()
    
    if not tester.system_available:
        print("❌ Cannot run UAT - breeding system not available")
        return
    
    # Run UAT
    results = tester.run_user_acceptance_testing()
    
    # Print report
    tester.print_uat_report()
    
    # Save detailed results
    results_path = "uat_results.json"
    
    # Convert dataclasses to dictionaries for JSON serialization
    def convert_dataclass(obj):
        if hasattr(obj, '__dict__'):
            return obj.__dict__
        return obj
    
    # Clean results for JSON serialization
    clean_results = {}
    for key, value in results.items():
        if key == "user_feedback":
            clean_results[key] = []
            for feedback_item in value:
                clean_item = {
                    "scenario": feedback_item["scenario"],
                    "user_profile": feedback_item["user_profile"],
                    "feedback": convert_dataclass(feedback_item["feedback"]),
                    "recommendation": feedback_item["recommendation"]
                }
                clean_results[key].append(clean_item)
        else:
            clean_results[key] = value
    
    with open(results_path, 'w') as f:
        json.dump(clean_results, f, indent=2, default=str)
    
    print(f"\n💾 Detailed UAT results saved to {results_path}")


if __name__ == "__main__":
    main()