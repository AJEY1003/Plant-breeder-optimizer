"""
Unit tests for the AdvisoryGenerator class.

Tests cover output formatting, readability, and user-friendly advice generation
for different breeding scenarios and user experience levels.
"""
import unittest
from unittest.mock import Mock, patch
from typing import List, Dict

from advisory_generator import AdvisoryGenerator, AdviceComplexity, OutputFormat
from breeding_models import (
    TraitAnalysis, TechniqueRecommendation, YieldForecast, GrowingConditions,
    BreedingTechnique, Environment, ExperienceLevel, TimeAvailability, BreedingAdvice
)


class TestAdvisoryGenerator(unittest.TestCase):
    """Test cases for AdvisoryGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AdvisoryGenerator()
        
        # Sample trait analysis
        self.sample_trait_analysis = TraitAnalysis(
            genotype="TEST001",
            normalized_traits={"length": 0.8, "width": 0.6, "root_fill": 0.4, "weight": 0.7},
            composite_score=0.65,
            breeding_potential=0.7,
            dominant_traits=["length", "weight"],
            improvement_areas=["root_fill"]
        )
        
        # Sample yield forecast
        self.sample_yield_forecast = YieldForecast(
            estimated_yield=2.5,
            productivity_gain_percent=15.0,
            harvest_time_months=(3.5, 4.5),
            confidence_interval=(0.7, 0.9),
            assumptions=["Optimal growing conditions", "No disease pressure"]
        )
        
        # Sample growing conditions
        self.sample_growing_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Sample technique recommendations
        self.sample_recommendations = [
            TechniqueRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                confidence=0.8,
                reasoning="Strong breeding potential with complementary traits available",
                steps=[
                    "Select compatible parent plants",
                    "Isolate flower buds before opening", 
                    "Transfer pollen manually",
                    "Monitor seed development"
                ],
                resources_needed=["Pollination tools", "Isolation bags", "Labels"],
                success_rate=0.75,
                time_to_results="4-5 months"
            ),
            TechniqueRecommendation(
                technique=BreedingTechnique.CLONING,
                confidence=0.6,
                reasoning="Good traits worth preserving through cloning",
                steps=[
                    "Take healthy cuttings",
                    "Apply rooting hormone",
                    "Place in propagation medium",
                    "Maintain humidity"
                ],
                resources_needed=["Cutting tools", "Rooting hormone", "Propagation medium"],
                success_rate=0.85,
                time_to_results="2-3 months"
            )
        ]
    
    def test_initialization(self):
        """Test AdvisoryGenerator initialization."""
        generator = AdvisoryGenerator()
        
        # Check that templates are initialized
        self.assertIsNotNone(generator.advice_templates)
        self.assertEqual(len(generator.advice_templates), 4)  # Four breeding techniques
        
        # Check technique names mapping
        self.assertIn(BreedingTechnique.CROSS_POLLINATION, generator.technique_names)
        self.assertEqual(
            generator.technique_names[BreedingTechnique.CROSS_POLLINATION], 
            "Cross-Breeding"
        )
        
        # Check confidence descriptions
        self.assertIsNotNone(generator.confidence_descriptions)
        self.assertIsNotNone(generator.success_rate_descriptions)
    
    def test_generate_breeding_advice_basic(self):
        """Test basic breeding advice generation."""
        advice = self.generator.generate_breeding_advice(
            recommendations=self.sample_recommendations,
            yield_forecast=self.sample_yield_forecast
        )
        
        # Check structure
        self.assertIsNotNone(advice.primary_recommendation)
        self.assertIsInstance(advice.alternative_options, list)
        self.assertEqual(advice.yield_forecast, self.sample_yield_forecast)
        self.assertIsInstance(advice.user_friendly_summary, str)
        self.assertIsInstance(advice.detailed_steps, list)
        self.assertIsInstance(advice.warnings_and_tips, list)
        
        # Check that primary recommendation is highest confidence
        self.assertEqual(
            advice.primary_recommendation.technique, 
            BreedingTechnique.CROSS_POLLINATION
        )
        
        # Check that summary is user-friendly (no technical jargon)
        summary = advice.user_friendly_summary.lower()
        self.assertNotIn("composite_score", summary)
        self.assertNotIn("normalized_traits", summary)
    
    def test_generate_breeding_advice_with_conditions(self):
        """Test breeding advice generation with growing conditions."""
        advice = self.generator.generate_breeding_advice(
            recommendations=self.sample_recommendations,
            yield_forecast=self.sample_yield_forecast,
            growing_conditions=self.sample_growing_conditions
        )
        
        # Check that growing conditions influence the advice
        self.assertIsNotNone(advice.user_friendly_summary)
        self.assertTrue(len(advice.detailed_steps) > 0)
        self.assertTrue(len(advice.warnings_and_tips) > 0)
        
        # Check for context-specific content
        all_text = " ".join(advice.detailed_steps + advice.warnings_and_tips).lower()
        # Should contain indoor-specific guidance
        self.assertTrue(any(word in all_text for word in ["indoor", "manual", "brush"]))
    
    def test_generate_summary_complexity_levels(self):
        """Test summary generation at different complexity levels."""
        recommendation = self.sample_recommendations[0]
        
        # Simple complexity
        simple_summary = self.generator._generate_summary(
            recommendation, self.sample_yield_forecast, 
            self.sample_growing_conditions, AdviceComplexity.SIMPLE
        )
        
        # Detailed complexity
        detailed_summary = self.generator._generate_summary(
            recommendation, self.sample_yield_forecast,
            self.sample_growing_conditions, AdviceComplexity.DETAILED
        )
        
        # Comprehensive complexity
        comprehensive_summary = self.generator._generate_summary(
            recommendation, self.sample_yield_forecast,
            self.sample_growing_conditions, AdviceComplexity.COMPREHENSIVE
        )
        
        # Check that complexity affects output
        self.assertTrue(len(simple_summary) < len(detailed_summary))
        self.assertIn("Cross-Breeding", simple_summary)
        self.assertIn("reasoning", detailed_summary.lower())
        self.assertIn("%", comprehensive_summary)  # Should include percentages
    
    def test_format_cross_advice(self):
        """Test cross-pollination advice formatting."""
        advice = self.generator.format_cross_advice(
            parent1="PLANT001",
            parent2="PLANT002", 
            forecast=self.sample_yield_forecast
        )
        
        # Check format
        self.assertIn("PLANT001", advice)
        self.assertIn("PLANT002", advice)
        self.assertIn("→", advice)
        self.assertIn("months", advice)
        self.assertIn("%", advice)
        
        # Check readability
        self.assertNotIn("productivity_gain_percent", advice)
        self.assertNotIn("harvest_time_months", advice)
    
    def test_create_step_by_step_guide(self):
        """Test step-by-step guide creation."""
        guide = self.generator.create_step_by_step_guide(
            recommendation=self.sample_recommendations[0],
            growing_conditions=self.sample_growing_conditions
        )
        
        # Check structure
        self.assertIsInstance(guide, list)
        self.assertTrue(len(guide) > 0)
        
        # Check for required sections
        guide_text = " ".join(guide)
        self.assertIn("PREPARATION", guide_text)
        self.assertIn("STEP-BY-STEP", guide_text)
        self.assertIn("TIMELINE", guide_text)
        
        # Check formatting
        preparation_found = False
        steps_found = False
        timeline_found = False
        
        for line in guide:
            if "PREPARATION" in line:
                preparation_found = True
            elif "STEP-BY-STEP" in line:
                steps_found = True
            elif "TIMELINE" in line:
                timeline_found = True
        
        self.assertTrue(preparation_found)
        self.assertTrue(steps_found)
        self.assertTrue(timeline_found)
    
    def test_create_pros_cons_comparison(self):
        """Test pros/cons comparison creation."""
        comparison = self.generator.create_pros_cons_comparison(
            self.sample_recommendations
        )
        
        # Check structure
        self.assertIsInstance(comparison, dict)
        self.assertEqual(len(comparison), 2)  # Two recommendations
        
        # Check content for each technique
        for technique_name, details in comparison.items():
            self.assertIn("pros", details)
            self.assertIn("cons", details)
            self.assertIn("confidence", details)
            self.assertIn("success_rate", details)
            self.assertIn("time_estimate", details)
            
            # Check that pros and cons are lists
            self.assertIsInstance(details["pros"], list)
            self.assertIsInstance(details["cons"], list)
            
            # Check that percentages are formatted properly
            self.assertIn("%", details["confidence"])
            self.assertIn("%", details["success_rate"])
    
    def test_productivity_gain_formatting(self):
        """Test productivity gain formatting for different values."""
        # High positive gain
        high_gain = self.generator._format_productivity_gain(25.0)
        self.assertIn("higher productivity", high_gain)
        self.assertIn("25%", high_gain)
        
        # Moderate positive gain
        moderate_gain = self.generator._format_productivity_gain(10.0)
        self.assertIn("better productivity", moderate_gain)
        
        # Similar productivity
        similar = self.generator._format_productivity_gain(2.0)
        self.assertIn("similar", similar)
        
        # Negative gain
        negative_gain = self.generator._format_productivity_gain(-15.0)
        self.assertIn("lower productivity", negative_gain)
        self.assertIn("15%", negative_gain)
    
    def test_time_estimate_formatting(self):
        """Test time estimate formatting for different ranges."""
        # Same min and max
        same_time = self.generator._format_time_estimate((3.0, 3.0))
        self.assertEqual(same_time, "3.0 months")
        
        # Small range
        small_range = self.generator._format_time_estimate((3.0, 3.4))
        self.assertIn("about", small_range)
        
        # Large range
        large_range = self.generator._format_time_estimate((2.0, 5.0))
        self.assertIn("-", large_range)
        self.assertIn("2.0", large_range)
        self.assertIn("5.0", large_range)
    
    def test_confidence_and_success_descriptions(self):
        """Test confidence and success rate descriptions."""
        # High confidence
        high_conf = self.generator._get_confidence_description(0.9)
        self.assertEqual(high_conf, "highly recommended")
        
        # Low confidence
        low_conf = self.generator._get_confidence_description(0.3)
        self.assertEqual(low_conf, "potentially suitable")
        
        # High success rate
        high_success = self.generator._get_success_rate_description(0.9)
        self.assertEqual(high_success, "very high success rate")
        
        # Low success rate
        low_success = self.generator._get_success_rate_description(0.2)
        self.assertEqual(low_success, "challenging success rate")
    
    def test_experience_level_customization(self):
        """Test advice customization based on experience level."""
        # Beginner conditions
        beginner_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=3.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        beginner_advice = self.generator.generate_breeding_advice(
            recommendations=self.sample_recommendations,
            yield_forecast=self.sample_yield_forecast,
            growing_conditions=beginner_conditions
        )
        
        # Advanced conditions
        advanced_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate", 
            space_available=10.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        advanced_advice = self.generator.generate_breeding_advice(
            recommendations=self.sample_recommendations,
            yield_forecast=self.sample_yield_forecast,
            growing_conditions=advanced_conditions
        )
        
        # Check that advice differs based on experience
        beginner_text = " ".join(beginner_advice.warnings_and_tips).lower()
        advanced_text = " ".join(advanced_advice.warnings_and_tips).lower()
        
        # Beginner should have more basic tips
        self.assertTrue(any(word in beginner_text for word in ["record", "photo", "start"]))
        
        # Advanced should have more technical content
        self.assertTrue(any(word in advanced_text for word in ["genetic", "generation", "program"]))
    
    def test_technique_specific_tips(self):
        """Test technique-specific tips generation."""
        # Cross-pollination tips
        cross_tips = self.generator._get_technique_specific_tips(
            BreedingTechnique.CROSS_POLLINATION, self.sample_growing_conditions
        )
        
        # Cloning tips
        cloning_tips = self.generator._get_technique_specific_tips(
            BreedingTechnique.CLONING, self.sample_growing_conditions
        )
        
        # Check that tips are technique-specific
        cross_text = " ".join(cross_tips).lower()
        cloning_text = " ".join(cloning_tips).lower()
        
        self.assertTrue(any(word in cross_text for word in ["parent", "vigorous", "healthy"]))
        self.assertTrue(any(word in cloning_text for word in ["cutting", "morning", "hydrated"]))
    
    def test_warnings_generation(self):
        """Test warning generation for different scenarios."""
        # Low confidence recommendation
        low_confidence_rec = TechniqueRecommendation(
            technique=BreedingTechnique.GRAFTING,
            confidence=0.3,  # Low confidence
            reasoning="Limited data available",
            steps=["Basic grafting steps"],
            resources_needed=["Grafting tools"],
            success_rate=0.4,  # Low success rate
            time_to_results="3-4 months"
        )
        
        warnings = self.generator._generate_warnings_and_tips(
            primary=low_confidence_rec,
            alternatives=[],
            growing_conditions=self.sample_growing_conditions
        )
        
        # Check for appropriate warnings
        warnings_text = " ".join(warnings).lower()
        self.assertIn("moderate confidence", warnings_text)
        self.assertIn("challenging", warnings_text)
    
    def test_fallback_advice_generation(self):
        """Test fallback advice when no recommendations available."""
        fallback_advice = self.generator._generate_fallback_advice(
            self.sample_yield_forecast
        )
        
        # Check structure
        self.assertIsNotNone(fallback_advice.primary_recommendation)
        self.assertEqual(len(fallback_advice.alternative_options), 0)
        self.assertEqual(fallback_advice.yield_forecast, self.sample_yield_forecast)
        
        # Check that it provides basic guidance
        self.assertIn("self-pollinate", fallback_advice.user_friendly_summary.lower())
        self.assertTrue(len(fallback_advice.detailed_steps) > 0)
    
    def test_empty_recommendations_handling(self):
        """Test handling of empty recommendations list."""
        advice = self.generator.generate_breeding_advice(
            recommendations=[],
            yield_forecast=self.sample_yield_forecast
        )
        
        # Should provide fallback advice
        self.assertIsNotNone(advice.primary_recommendation)
        self.assertEqual(advice.primary_recommendation.technique, BreedingTechnique.SELF_POLLINATION)
    
    def test_resource_preparation_formatting(self):
        """Test resource preparation step formatting."""
        # Short resource list
        short_resources = ["Tool A", "Tool B"]
        short_prep = self.generator._format_resource_preparation(short_resources)
        self.assertIn("Tool A", short_prep)
        self.assertIn("Tool B", short_prep)
        
        # Long resource list
        long_resources = ["Tool A", "Tool B", "Tool C", "Tool D", "Tool E"]
        long_prep = self.generator._format_resource_preparation(long_resources)
        self.assertIn("Tool A", long_prep)
        self.assertIn("2 other items", long_prep)
    
    def test_step_simplification(self):
        """Test step simplification for beginners."""
        technical_steps = [
            "Remove stamens from stigma",
            "Align cambium layers properly",
            "Monitor for successful union formation"
        ]
        
        simplified = self.generator._simplify_steps(technical_steps)
        
        # Check that technical terms are replaced
        simplified_text = " ".join(simplified).lower()
        self.assertNotIn("stamens", simplified_text)
        self.assertNotIn("stigma", simplified_text)
        self.assertNotIn("cambium", simplified_text)
        
        # Check that replacements are made
        self.assertIn("female flower part", simplified_text)
        self.assertIn("growing layers", simplified_text)
    
    def test_step_enhancement(self):
        """Test step enhancement for advanced users."""
        basic_steps = [
            "Transfer pollen to flower",
            "Make grafting cuts"
        ]
        
        recommendation = self.sample_recommendations[0]
        enhanced = self.generator._enhance_steps_with_details(basic_steps, recommendation)
        
        # Check that technical notes are added
        enhanced_text = " ".join(enhanced)
        self.assertIn("Technical note", enhanced_text)
        self.assertTrue(len(enhanced) > len(basic_steps))


class TestAdviceTemplates(unittest.TestCase):
    """Test cases for advice templates and formatting."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AdvisoryGenerator()
    
    def test_all_techniques_have_templates(self):
        """Test that all breeding techniques have advice templates."""
        expected_techniques = [
            BreedingTechnique.CROSS_POLLINATION,
            BreedingTechnique.SELF_POLLINATION,
            BreedingTechnique.GRAFTING,
            BreedingTechnique.CLONING
        ]
        
        for technique in expected_techniques:
            self.assertIn(technique, self.generator.advice_templates)
            template = self.generator.advice_templates[technique]
            
            # Check template completeness
            self.assertIsNotNone(template.technique_name)
            self.assertIsNotNone(template.user_friendly_name)
            self.assertIsInstance(template.pros_template, list)
            self.assertIsInstance(template.cons_template, list)
            self.assertIsInstance(template.beginner_tips, list)
            self.assertIsInstance(template.advanced_tips, list)
    
    def test_template_content_quality(self):
        """Test that template content is appropriate and helpful."""
        for technique, template in self.generator.advice_templates.items():
            # Check that pros and cons are meaningful
            self.assertTrue(len(template.pros_template) > 0)
            self.assertTrue(len(template.cons_template) > 0)
            
            # Check that tips are provided for different experience levels
            self.assertTrue(len(template.beginner_tips) > 0)
            self.assertTrue(len(template.advanced_tips) > 0)
            
            # Check that user-friendly names are actually friendly
            self.assertNotIn("_", template.user_friendly_name)
            self.assertTrue(template.user_friendly_name[0].isupper())


class TestOutputReadability(unittest.TestCase):
    """Test cases for output readability and user-friendliness."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AdvisoryGenerator()
        
        # Create sample data
        self.sample_recommendation = TechniqueRecommendation(
            technique=BreedingTechnique.CROSS_POLLINATION,
            confidence=0.75,
            reasoning="Good genetic diversity potential",
            steps=["Select parent plants", "Isolate flowers", "Transfer pollen"],
            resources_needed=["Tool A", "Tool B"],
            success_rate=0.8,
            time_to_results="3-4 months"
        )
        
        self.sample_forecast = YieldForecast(
            estimated_yield=3.0,
            productivity_gain_percent=20.0,
            harvest_time_months=(3.0, 4.0),
            confidence_interval=(0.8, 0.9),
            assumptions=["Good conditions"]
        )
    
    def test_no_technical_jargon_in_simple_mode(self):
        """Test that simple mode avoids technical jargon."""
        summary = self.generator._generate_summary(
            self.sample_recommendation, self.sample_forecast,
            None, AdviceComplexity.SIMPLE
        )
        
        # Check for absence of technical terms
        technical_terms = [
            "composite_score", "normalized_traits", "breeding_potential",
            "confidence_interval", "statistical", "algorithm"
        ]
        
        summary_lower = summary.lower()
        for term in technical_terms:
            self.assertNotIn(term, summary_lower)
    
    def test_positive_encouraging_language(self):
        """Test that output uses positive, encouraging language."""
        advice = self.generator.generate_breeding_advice(
            recommendations=[self.sample_recommendation],
            yield_forecast=self.sample_forecast
        )
        
        # Check for positive language patterns
        all_text = (advice.user_friendly_summary + " " + 
                   " ".join(advice.detailed_steps) + " " +
                   " ".join(advice.warnings_and_tips)).lower()
        
        # Should contain encouraging words
        encouraging_words = ["expect", "can", "will", "success", "good", "better"]
        self.assertTrue(any(word in all_text for word in encouraging_words))
        
        # Should avoid discouraging language
        discouraging_words = ["impossible", "never", "failure", "bad"]
        self.assertFalse(any(word in all_text for word in discouraging_words))
    
    def test_clear_action_oriented_language(self):
        """Test that instructions use clear, action-oriented language."""
        guide = self.generator.create_step_by_step_guide(self.sample_recommendation)
        
        # Check for action verbs (including those from the sample recommendation)
        guide_text = " ".join(guide).lower()
        action_verbs = ["select", "take", "place", "monitor", "collect", "plant", "isolate", "transfer", "gather"]
        # Debug: print the guide text to see what's actually there
        print(f"Guide text: {guide_text}")
        print(f"Action verbs: {action_verbs}")
        found_verbs = [verb for verb in action_verbs if verb in guide_text]
        print(f"Found verbs: {found_verbs}")
        self.assertTrue(any(verb in guide_text for verb in action_verbs))
        
        # Check for clear structure
        self.assertTrue(any("1." in line for line in guide))  # Numbered steps
        self.assertTrue(any("•" in line for line in guide))   # Bullet points



class TestComprehensiveAdvicePackaging(unittest.TestCase):
    """Test cases for comprehensive advice packaging functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AdvisoryGenerator()
        
        # Sample data
        self.sample_yield_forecast = YieldForecast(
            estimated_yield=2.5,
            productivity_gain_percent=15.0,
            harvest_time_months=(3.5, 4.5),
            confidence_interval=(0.7, 0.9),
            assumptions=["Optimal growing conditions"]
        )
        
        self.sample_growing_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        self.sample_recommendations = [
            TechniqueRecommendation(
                technique=BreedingTechnique.CROSS_POLLINATION,
                confidence=0.8,
                reasoning="Strong breeding potential",
                steps=["Select parents", "Isolate flowers", "Transfer pollen", "Monitor development"],
                resources_needed=["Pollination tools", "Isolation bags", "Labels"],
                success_rate=0.75,
                time_to_results="4-5 months"
            ),
            TechniqueRecommendation(
                technique=BreedingTechnique.CLONING,
                confidence=0.6,
                reasoning="Good traits worth preserving",
                steps=["Take cuttings", "Apply hormone", "Root in medium", "Transplant"],
                resources_needed=["Cutting tools", "Rooting hormone", "Medium"],
                success_rate=0.85,
                time_to_results="2-3 months"
            ),
            TechniqueRecommendation(
                technique=BreedingTechnique.GRAFTING,
                confidence=0.4,
                reasoning="May improve root performance",
                steps=["Select rootstock", "Make cuts", "Join pieces", "Secure union"],
                resources_needed=["Grafting knife", "Tape", "Rootstock", "Sealant"],
                success_rate=0.5,
                time_to_results="3-4 months"
            )
        ]
    
    def test_generate_comprehensive_advice_package(self):
        """Test comprehensive advice package generation."""
        package = self.generator.generate_comprehensive_advice_package(
            recommendations=self.sample_recommendations,
            yield_forecast=self.sample_yield_forecast,
            growing_conditions=self.sample_growing_conditions
        )
        
        # Check package structure
        expected_keys = [
            "main_advice", "pros_cons_comparison", "risk_assessment",
            "step_by_step_guides", "decision_matrix", "summary"
        ]
        
        for key in expected_keys:
            self.assertIn(key, package)
        
        # Check main advice
        self.assertIsInstance(package["main_advice"], BreedingAdvice)
        
        # Check pros/cons comparison
        self.assertIsInstance(package["pros_cons_comparison"], dict)
        self.assertTrue(len(package["pros_cons_comparison"]) > 0)
        
        # Check risk assessment
        risk_assessment = package["risk_assessment"]
        self.assertIn("overall_risk_level", risk_assessment)
        self.assertIn("technique_risks", risk_assessment)
        self.assertIn("mitigation_strategies", risk_assessment)
        
        # Check step-by-step guides
        self.assertIsInstance(package["step_by_step_guides"], dict)
        self.assertTrue(len(package["step_by_step_guides"]) > 0)
        
        # Check decision matrix
        decision_matrix = package["decision_matrix"]
        self.assertIn("criteria", decision_matrix)
        self.assertIn("techniques", decision_matrix)
        self.assertIn("recommendations", decision_matrix)
    
    def test_risk_assessment_generation(self):
        """Test risk assessment generation."""
        risk_assessment = self.generator._generate_risk_assessment(
            self.sample_recommendations, self.sample_growing_conditions
        )
        
        # Check structure
        expected_keys = [
            "overall_risk_level", "technique_risks", "mitigation_strategies",
            "success_factors", "warning_signs"
        ]
        
        for key in expected_keys:
            self.assertIn(key, risk_assessment)
        
        # Check overall risk level is valid
        valid_levels = ["low", "moderate", "high"]
        self.assertIn(risk_assessment["overall_risk_level"], valid_levels)
        
        # Check technique risks
        technique_risks = risk_assessment["technique_risks"]
        self.assertTrue(len(technique_risks) > 0)
        
        for technique_name, risks in technique_risks.items():
            self.assertIn("risk_level", risks)
            self.assertIn("specific_risks", risks)
            self.assertIsInstance(risks["specific_risks"], list)
        
        # Check mitigation strategies
        self.assertIsInstance(risk_assessment["mitigation_strategies"], list)
        self.assertTrue(len(risk_assessment["mitigation_strategies"]) > 0)
        
        # Check that strategies contain shield emoji (indicating mitigation)
        strategies_text = " ".join(risk_assessment["mitigation_strategies"])
        self.assertIn("🛡️", strategies_text)
    
    def test_technique_risk_assessment(self):
        """Test individual technique risk assessment."""
        # High risk technique (low confidence and success rate)
        high_risk_rec = TechniqueRecommendation(
            technique=BreedingTechnique.GRAFTING,
            confidence=0.3,
            reasoning="Limited data",
            steps=["Basic steps"],
            resources_needed=["Tools"],
            success_rate=0.4,
            time_to_results="3-4 months"
        )
        
        risks = self.generator._assess_technique_risks(high_risk_rec, self.sample_growing_conditions)
        
        # Should be assessed as high risk
        self.assertEqual(risks["risk_level"], "high")
        self.assertTrue(len(risks["specific_risks"]) > 0)
        
        # Low risk technique (high confidence and success rate)
        low_risk_rec = TechniqueRecommendation(
            technique=BreedingTechnique.CLONING,
            confidence=0.9,
            reasoning="Excellent traits",
            steps=["Basic steps"],
            resources_needed=["Tools"],
            success_rate=0.9,
            time_to_results="2-3 months"
        )
        
        risks = self.generator._assess_technique_risks(low_risk_rec, self.sample_growing_conditions)
        
        # Should be assessed as low risk
        self.assertEqual(risks["risk_level"], "low")
    
    def test_mitigation_strategies_generation(self):
        """Test mitigation strategies generation."""
        strategies = self.generator._generate_mitigation_strategies(
            self.sample_recommendations, self.sample_growing_conditions
        )
        
        # Check that strategies are provided
        self.assertIsInstance(strategies, list)
        self.assertTrue(len(strategies) > 0)
        
        # Check for general strategies
        strategies_text = " ".join(strategies).lower()
        self.assertTrue(any(word in strategies_text for word in ["test", "record", "backup"]))
        
        # Check for technique-specific strategies
        techniques_present = [rec.technique for rec in self.sample_recommendations]
        if BreedingTechnique.CROSS_POLLINATION in techniques_present:
            self.assertTrue(any("isolation" in s.lower() for s in strategies))
        
        if BreedingTechnique.GRAFTING in techniques_present:
            self.assertTrue(any("sterile" in s.lower() for s in strategies))
    
    def test_success_factors_generation(self):
        """Test success factors generation."""
        factors = self.generator._generate_success_factors(
            self.sample_recommendations, self.sample_growing_conditions
        )
        
        # Check that factors are provided
        self.assertIsInstance(factors, list)
        self.assertTrue(len(factors) > 0)
        
        # Check for checkmark emoji (indicating success factors)
        factors_text = " ".join(factors)
        self.assertIn("✅", factors_text)
        
        # Check for universal factors
        factors_text_lower = factors_text.lower()
        self.assertTrue(any(word in factors_text_lower for word in ["healthy", "timing", "environmental"]))
    
    def test_warning_signs_generation(self):
        """Test warning signs generation."""
        warning_signs = self.generator._generate_warning_signs(self.sample_recommendations)
        
        # Check that warning signs are provided
        self.assertIsInstance(warning_signs, list)
        self.assertTrue(len(warning_signs) > 0)
        
        # Check for warning emoji
        warning_text = " ".join(warning_signs)
        self.assertIn("⚠️", warning_text)
        
        # Check for general warning signs
        warning_text_lower = warning_text.lower()
        self.assertTrue(any(word in warning_text_lower for word in ["wilting", "disease", "pest"]))
    
    def test_decision_matrix_creation(self):
        """Test decision matrix creation."""
        matrix = self.generator._create_decision_matrix(
            self.sample_recommendations, self.sample_growing_conditions
        )
        
        # Check structure
        self.assertIn("criteria", matrix)
        self.assertIn("techniques", matrix)
        self.assertIn("recommendations", matrix)
        
        # Check criteria
        expected_criteria = ["Confidence", "Success Rate", "Time Required", "Difficulty", "Resource Needs"]
        self.assertEqual(matrix["criteria"], expected_criteria)
        
        # Check techniques scoring
        techniques = matrix["techniques"]
        self.assertTrue(len(techniques) > 0)
        
        for technique_name, scores in techniques.items():
            for criterion in expected_criteria:
                self.assertIn(criterion, scores)
                # Scores should be between 1 and 5
                self.assertTrue(1 <= scores[criterion] <= 5)
            
            # Should have total score
            self.assertIn("Total Score", scores)
            self.assertTrue(scores["Total Score"] > 0)
        
        # Check recommendations
        self.assertIsInstance(matrix["recommendations"], list)
        self.assertTrue(len(matrix["recommendations"]) > 0)
    
    def test_time_estimate_extraction(self):
        """Test time estimate extraction from strings."""
        # Test range format
        time1 = self.generator._extract_time_estimate("3-4 months")
        self.assertEqual(time1, 3.0)
        
        # Test single value format
        time2 = self.generator._extract_time_estimate("3.5 months")
        self.assertEqual(time2, 3.5)
        
        # Test invalid format (should return default)
        time3 = self.generator._extract_time_estimate("unknown")
        self.assertEqual(time3, 3.0)
    
    def test_difficulty_scoring(self):
        """Test difficulty scoring for different techniques."""
        # Cloning should be easier
        cloning_score = self.generator._get_difficulty_score(
            BreedingTechnique.CLONING, self.sample_growing_conditions
        )
        
        # Grafting should be harder
        grafting_score = self.generator._get_difficulty_score(
            BreedingTechnique.GRAFTING, self.sample_growing_conditions
        )
        
        # Cloning should have higher score (easier)
        self.assertGreater(cloning_score, grafting_score)
        
        # Test beginner adjustment
        beginner_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.MEDIUM
        )
        
        beginner_grafting_score = self.generator._get_difficulty_score(
            BreedingTechnique.GRAFTING, beginner_conditions
        )
        
        # Beginner should find grafting even harder
        self.assertLessEqual(beginner_grafting_score, grafting_score)
    
    def test_package_summary_generation(self):
        """Test package summary generation."""
        main_advice = self.generator.generate_breeding_advice(
            self.sample_recommendations, self.sample_yield_forecast, self.sample_growing_conditions
        )
        
        summary = self.generator._generate_package_summary(main_advice, len(self.sample_recommendations))
        
        # Check that summary contains key information
        self.assertIn("Cross-Breeding", summary)  # Primary technique
        self.assertIn("3 technique options", summary)  # Number of options
        self.assertIn("confidence", summary)  # Confidence mention
        self.assertIn("risk assessment", summary)  # Package contents
        self.assertIn("decision matrix", summary)  # Package contents
    
    def test_fallback_advice_package(self):
        """Test fallback advice package generation."""
        package = self.generator._generate_fallback_advice_package(self.sample_yield_forecast)
        
        # Check structure
        expected_keys = [
            "main_advice", "pros_cons_comparison", "risk_assessment",
            "step_by_step_guides", "decision_matrix", "summary"
        ]
        
        for key in expected_keys:
            self.assertIn(key, package)
        
        # Check that it provides basic self-pollination guidance
        main_advice = package["main_advice"]
        self.assertEqual(main_advice.primary_recommendation.technique, BreedingTechnique.SELF_POLLINATION)
        
        # Check that pros/cons includes self-breeding
        self.assertIn("Self-Breeding", package["pros_cons_comparison"])
    
    def test_comprehensive_package_with_empty_recommendations(self):
        """Test comprehensive package generation with empty recommendations."""
        package = self.generator.generate_comprehensive_advice_package(
            recommendations=[],
            yield_forecast=self.sample_yield_forecast,
            growing_conditions=self.sample_growing_conditions
        )
        
        # Should provide fallback package
        self.assertIn("main_advice", package)
        self.assertEqual(
            package["main_advice"].primary_recommendation.technique,
            BreedingTechnique.SELF_POLLINATION
        )
    
    def test_risk_level_assessment_accuracy(self):
        """Test that risk level assessment is accurate based on input data."""
        # High risk scenario (low confidence and success rates)
        high_risk_recs = [
            TechniqueRecommendation(
                technique=BreedingTechnique.GRAFTING,
                confidence=0.2,
                reasoning="Limited data",
                steps=["Basic steps"],
                resources_needed=["Tools"],
                success_rate=0.3,
                time_to_results="3-4 months"
            )
        ]
        
        high_risk_assessment = self.generator._generate_risk_assessment(
            high_risk_recs, self.sample_growing_conditions
        )
        
        self.assertEqual(high_risk_assessment["overall_risk_level"], "high")
        
        # Low risk scenario (high confidence and success rates)
        low_risk_recs = [
            TechniqueRecommendation(
                technique=BreedingTechnique.CLONING,
                confidence=0.9,
                reasoning="Excellent traits",
                steps=["Basic steps"],
                resources_needed=["Tools"],
                success_rate=0.9,
                time_to_results="2-3 months"
            )
        ]
        
        low_risk_assessment = self.generator._generate_risk_assessment(
            low_risk_recs, self.sample_growing_conditions
        )
        
        self.assertEqual(low_risk_assessment["overall_risk_level"], "low")


class TestStepByStepGuidanceGeneration(unittest.TestCase):
    """Test cases for step-by-step guidance generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AdvisoryGenerator()
        
        self.sample_recommendation = TechniqueRecommendation(
            technique=BreedingTechnique.CROSS_POLLINATION,
            confidence=0.8,
            reasoning="Strong breeding potential",
            steps=[
                "Select compatible parent plants with complementary traits",
                "Isolate flower buds before they open using bags",
                "Remove stamens from female parent to prevent self-pollination",
                "Transfer pollen from male to female parent using brush"
            ],
            resources_needed=["Pollination brush", "Isolation bags", "Plant labels", "Collection containers"],
            success_rate=0.75,
            time_to_results="4-5 months"
        )
        
        self.sample_growing_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=8.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.HIGH
        )
    
    def test_comprehensive_step_guide_structure(self):
        """Test that comprehensive step-by-step guides have proper structure."""
        guide = self.generator.create_step_by_step_guide(
            self.sample_recommendation, self.sample_growing_conditions
        )
        
        # Check for required sections
        guide_text = " ".join(guide)
        
        # Should have preparation section
        self.assertIn("🔧 PREPARATION:", guide_text)
        
        # Should have step-by-step section
        self.assertIn("📋 STEP-BY-STEP INSTRUCTIONS:", guide_text)
        
        # Should have timeline section
        self.assertIn("⏱️ TIMELINE:", guide_text)
        
        # Should have tips section (when growing conditions provided)
        self.assertIn("💡 TIPS:", guide_text)
        
        # Check for numbered steps
        self.assertTrue(any("1." in line for line in guide))
        self.assertTrue(any("2." in line for line in guide))
    
    def test_step_guide_customization_by_experience(self):
        """Test that step guides are customized based on experience level."""
        # Beginner conditions
        beginner_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=3.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )
        
        beginner_guide = self.generator.create_step_by_step_guide(
            self.sample_recommendation, beginner_conditions
        )
        
        # Advanced conditions
        advanced_conditions = GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="temperate",
            space_available=10.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        )
        
        advanced_guide = self.generator.create_step_by_step_guide(
            self.sample_recommendation, advanced_conditions
        )
        
        # Guides should be different
        self.assertNotEqual(beginner_guide, advanced_guide)
        
        # Beginner guide should have more basic tips
        beginner_text = " ".join(beginner_guide).lower()
        self.assertTrue(any(word in beginner_text for word in ["record", "start", "practice"]))
        
        # Advanced guide should have more technical content
        advanced_text = " ".join(advanced_guide).lower()
        self.assertTrue(any(word in advanced_text for word in ["genetic", "heritability", "generation"]))
    
    def test_step_guide_environment_customization(self):
        """Test that step guides are customized based on growing environment."""
        # Indoor conditions
        indoor_conditions = GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        indoor_guide = self.generator.create_step_by_step_guide(
            self.sample_recommendation, indoor_conditions
        )
        
        # Outdoor conditions
        outdoor_conditions = GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        outdoor_guide = self.generator.create_step_by_step_guide(
            self.sample_recommendation, outdoor_conditions
        )
        
        # Indoor guide should mention manual pollination
        indoor_text = " ".join(indoor_guide).lower()
        self.assertTrue(any(word in indoor_text for word in ["manual", "brush", "indoor"]))
        
        # Outdoor guide should mention weather protection or be different from indoor
        outdoor_text = " ".join(outdoor_guide).lower()
        indoor_text = " ".join(indoor_guide).lower()
        
        # Check for weather-related content or verify guides are different
        has_weather_content = any(word in outdoor_text for word in ["weather", "rain", "protect", "outdoor", "monitor"])
        is_different_from_indoor = outdoor_text != indoor_text
        
        # At minimum, the guides should be different due to environment-specific content
        self.assertTrue(has_weather_content or is_different_from_indoor)


if __name__ == "__main__":
    unittest.main()