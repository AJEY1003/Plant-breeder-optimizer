"""
Demonstration script showing how the breeding recommendation system integrates
with the existing QML API.
"""
import os
import sys
from pathlib import Path

# Add the api directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(__file__))

from breeding_config import load_all_configs
from breeding_models import (
    TraitAnalysis, GrowingConditions, YieldForecast, BreedingAdvice,
    TechniqueRecommendation, BreedingTechnique, Environment, 
    ExperienceLevel, TimeAvailability
)


def simulate_qml_prediction():
    """Simulate QML predictor output for demonstration."""
    return {
        "genotype": "142500",
        "pred_length": 6.2,
        "pred_width": 3.8,
        "pred_root_fill": 2.1,
        "composite_score": 0.82
    }


def create_trait_analysis(qml_output):
    """Convert QML prediction output to TraitAnalysis."""
    # Normalize traits (simplified normalization for demo)
    normalized_traits = {
        "length": min(qml_output["pred_length"] / 8.0, 1.0),  # Assume max length is 8
        "width": min(qml_output["pred_width"] / 5.0, 1.0),   # Assume max width is 5
        "root_fill": max(0, min(qml_output["pred_root_fill"] / 4.0, 1.0))  # Assume max root_fill is 4
    }
    
    # Calculate breeding potential
    breeding_potential = (normalized_traits["length"] * 0.4 + 
                         normalized_traits["width"] * 0.3 + 
                         normalized_traits["root_fill"] * 0.3)
    
    # Identify dominant traits and improvement areas
    dominant_traits = []
    improvement_areas = []
    
    for trait, value in normalized_traits.items():
        if value > 0.7:
            dominant_traits.append(trait)
        elif value < 0.5:
            improvement_areas.append(trait)
    
    return TraitAnalysis(
        genotype=qml_output["genotype"],
        normalized_traits=normalized_traits,
        composite_score=qml_output["composite_score"],
        breeding_potential=breeding_potential,
        dominant_traits=dominant_traits,
        improvement_areas=improvement_areas
    )


def simulate_breeding_recommendation_pipeline():
    """Demonstrate the complete breeding recommendation pipeline."""
    print("🌱 Breeding Recommendation System Demo")
    print("=" * 50)
    
    # Step 1: Load configurations
    print("\n1. Loading breeding configurations...")
    try:
        breeding_rules, growth_models, variety_baselines = load_all_configs()
        print("✅ Configurations loaded successfully")
        print(f"   - Cross-pollination threshold: {breeding_rules.cross_pollination_rules['composite_score_threshold']}")
        print(f"   - Grafting root fill threshold: {breeding_rules.grafting_rules['root_fill_threshold']}")
        print(f"   - Greenhouse growth modifier: {growth_models.environmental_modifiers['greenhouse']['growth_rate_modifier']}")
    except Exception as e:
        print(f"❌ Configuration loading failed: {e}")
        return
    
    # Step 2: Simulate QML prediction
    print("\n2. Simulating QML trait prediction...")
    qml_output = simulate_qml_prediction()
    print(f"✅ QML prediction for genotype {qml_output['genotype']}:")
    print(f"   - Length: {qml_output['pred_length']:.1f}")
    print(f"   - Width: {qml_output['pred_width']:.1f}")
    print(f"   - Root Fill: {qml_output['pred_root_fill']:.1f}")
    print(f"   - Composite Score: {qml_output['composite_score']:.2f}")
    
    # Step 3: Create trait analysis
    print("\n3. Analyzing traits for breeding recommendations...")
    trait_analysis = create_trait_analysis(qml_output)
    print(f"✅ Trait analysis completed:")
    print(f"   - Breeding potential: {trait_analysis.breeding_potential:.2f}")
    print(f"   - Dominant traits: {', '.join(trait_analysis.dominant_traits) if trait_analysis.dominant_traits else 'None'}")
    print(f"   - Improvement areas: {', '.join(trait_analysis.improvement_areas) if trait_analysis.improvement_areas else 'None'}")
    
    # Step 4: Apply breeding rules (simplified logic for demo)
    print("\n4. Applying breeding decision rules...")
    recommended_technique = None
    reasoning = ""
    
    if trait_analysis.composite_score >= breeding_rules.cross_pollination_rules['composite_score_threshold']:
        if trait_analysis.improvement_areas:
            recommended_technique = BreedingTechnique.CROSS_POLLINATION
            reasoning = f"High composite score ({trait_analysis.composite_score:.2f}) with improvement opportunities in {', '.join(trait_analysis.improvement_areas)}"
        else:
            recommended_technique = BreedingTechnique.CLONING
            reasoning = f"Exceptional traits ({trait_analysis.composite_score:.2f}) worth preserving through cloning"
    elif trait_analysis.normalized_traits.get("root_fill", 1.0) < 0.5:
        recommended_technique = BreedingTechnique.GRAFTING
        reasoning = f"Poor root performance ({trait_analysis.normalized_traits.get('root_fill', 0):.2f}) suggests grafting onto superior rootstock"
    else:
        recommended_technique = BreedingTechnique.SELF_POLLINATION
        reasoning = "Moderate traits suitable for self-pollination to maintain stability"
    
    print(f"✅ Recommended technique: {recommended_technique.value}")
    print(f"   - Reasoning: {reasoning}")
    
    # Step 5: Create user-friendly advice
    print("\n5. Generating user-friendly breeding advice...")
    
    # Create growing conditions (example user input)
    growing_conditions = GrowingConditions(
        environment=Environment.GREENHOUSE,
        climate_zone="temperate",
        space_available=12.0,
        experience_level=ExperienceLevel.INTERMEDIATE,
        available_time=TimeAvailability.MEDIUM
    )
    
    # Calculate yield forecast (simplified)
    base_yield = 100.0
    growth_modifier = growth_models.environmental_modifiers[growing_conditions.environment.value]['growth_rate_modifier']
    time_modifier = growth_models.technique_time_modifiers[recommended_technique.value]
    
    estimated_yield = base_yield * growth_modifier * trait_analysis.breeding_potential
    productivity_gain = ((estimated_yield - base_yield) / base_yield) * 100
    harvest_time_base = 3.0
    harvest_time_range = (harvest_time_base * time_modifier * 0.9, harvest_time_base * time_modifier * 1.1)
    
    yield_forecast = YieldForecast(
        estimated_yield=estimated_yield,
        productivity_gain_percent=productivity_gain,
        harvest_time_months=harvest_time_range,
        confidence_interval=(0.75, 0.90),
        assumptions=[
            f"Maintained {growing_conditions.environment.value} conditions",
            "Regular monitoring and care",
            "No major pest or disease issues"
        ]
    )
    
    # Generate user-friendly summary
    if productivity_gain > 0:
        gain_text = f"with {productivity_gain:.1f}% higher productivity"
    else:
        gain_text = f"with {abs(productivity_gain):.1f}% lower risk"
    
    summary = f"Recommended: {recommended_technique.value.replace('_', ' ').title()} → expect harvest in {harvest_time_range[0]:.1f}-{harvest_time_range[1]:.1f} months, {gain_text}"
    
    print(f"✅ Breeding advice generated:")
    print(f"   - Summary: {summary}")
    print(f"   - Estimated yield: {estimated_yield:.1f} units")
    print(f"   - Harvest timeframe: {harvest_time_range[0]:.1f}-{harvest_time_range[1]:.1f} months")
    print(f"   - Confidence: {yield_forecast.confidence_interval[0]:.0%}-{yield_forecast.confidence_interval[1]:.0%}")
    
    # Step 6: Show integration points
    print("\n6. API Integration Points:")
    print("✅ Ready for integration with existing endpoints:")
    print("   - /predictions → can include breeding recommendations")
    print("   - /predictions/multi → can add breeding advice to multi-trait output")
    print("   - /best_partners → can include specific breeding methods")
    print("   - New endpoint: /breeding_advice → comprehensive recommendations")
    
    print("\n🎉 Breeding recommendation system demonstration complete!")
    print("\nNext steps:")
    print("- Integrate with existing QMLPredictor class")
    print("- Add new API endpoints for breeding recommendations")
    print("- Implement trait analysis and rule engines")
    print("- Add yield forecasting capabilities")


if __name__ == "__main__":
    simulate_breeding_recommendation_pipeline()