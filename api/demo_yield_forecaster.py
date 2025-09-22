"""
Demonstration script for the YieldForecaster functionality.

This script shows how to use the YieldForecaster to generate yield predictions
and harvest time estimates based on trait analysis and growing conditions.
"""
from yield_forecaster import YieldForecaster
from trait_analyzer import TraitAnalyzer
from breeding_models import (
    GrowingConditions, BreedingTechnique,
    Environment, ExperienceLevel, TimeAvailability
)


def main():
    """Demonstrate YieldForecaster functionality."""
    print("=== Yield Forecasting Engine Demo ===\n")
    
    # Initialize components
    print("Initializing YieldForecaster and TraitAnalyzer...")
    yield_forecaster = YieldForecaster()
    trait_analyzer = TraitAnalyzer()
    
    # Example trait predictions (raw values from QML model)
    example_predictions = {
        "length": 6.5,
        "width": 3.8,
        "root_fill": 2.3
    }
    
    print(f"Raw trait predictions: {example_predictions}")
    
    # Analyze traits
    print("\nAnalyzing traits...")
    trait_analysis = trait_analyzer.analyze_traits(
        genotype="DEMO_PLANT_001",
        raw_predictions=example_predictions
    )
    
    print(f"Normalized traits: {trait_analysis.normalized_traits}")
    print(f"Composite score: {trait_analysis.composite_score:.3f}")
    print(f"Breeding potential: {trait_analysis.breeding_potential:.3f}")
    print(f"Dominant traits: {trait_analysis.dominant_traits}")
    print(f"Improvement areas: {trait_analysis.improvement_areas}")
    
    # Define growing conditions
    growing_conditions = GrowingConditions(
        environment=Environment.GREENHOUSE,
        climate_zone="temperate",
        space_available=8.0,
        experience_level=ExperienceLevel.INTERMEDIATE,
        available_time=TimeAvailability.MEDIUM
    )
    
    print(f"\nGrowing conditions:")
    print(f"  Environment: {growing_conditions.environment.value}")
    print(f"  Climate zone: {growing_conditions.climate_zone}")
    print(f"  Space available: {growing_conditions.space_available} sq meters")
    print(f"  Experience level: {growing_conditions.experience_level.value}")
    print(f"  Time availability: {growing_conditions.available_time.value}")
    
    # Test different breeding techniques
    techniques = [
        BreedingTechnique.SELF_POLLINATION,
        BreedingTechnique.CROSS_POLLINATION,
        BreedingTechnique.GRAFTING,
        BreedingTechnique.CLONING
    ]
    
    print("\n=== Yield Forecasts by Breeding Technique ===")
    
    for technique in techniques:
        print(f"\n--- {technique.value.replace('_', ' ').title()} ---")
        
        forecast = yield_forecaster.forecast_yield(
            trait_analysis,
            growing_conditions,
            technique
        )
        
        print(f"Estimated yield: {forecast.estimated_yield:.2f}")
        print(f"Productivity gain: {forecast.productivity_gain_percent:+.1f}%")
        print(f"Harvest time: {forecast.harvest_time_months[0]:.1f}-{forecast.harvest_time_months[1]:.1f} months")
        print(f"Confidence interval: {forecast.confidence_interval[0]:.2f}-{forecast.confidence_interval[1]:.2f}")
        
        print("Key assumptions:")
        for assumption in forecast.assumptions[:3]:  # Show first 3 assumptions
            print(f"  • {assumption}")
    
    # Compare different environmental conditions
    print("\n=== Environmental Condition Comparison ===")
    
    environments = [
        ("Indoor, Small Space", GrowingConditions(
            environment=Environment.INDOOR,
            climate_zone="temperate",
            space_available=1.0,
            experience_level=ExperienceLevel.BEGINNER,
            available_time=TimeAvailability.LOW
        )),
        ("Outdoor, Medium Space", GrowingConditions(
            environment=Environment.OUTDOOR,
            climate_zone="temperate",
            space_available=5.0,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )),
        ("Greenhouse, Large Space", GrowingConditions(
            environment=Environment.GREENHOUSE,
            climate_zone="tropical",
            space_available=15.0,
            experience_level=ExperienceLevel.ADVANCED,
            available_time=TimeAvailability.HIGH
        ))
    ]
    
    for env_name, conditions in environments:
        print(f"\n--- {env_name} ---")
        
        forecast = yield_forecaster.forecast_yield(
            trait_analysis,
            conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        print(f"Yield: {forecast.estimated_yield:.2f} | "
              f"Gain: {forecast.productivity_gain_percent:+.1f}% | "
              f"Time: {forecast.harvest_time_months[0]:.1f}-{forecast.harvest_time_months[1]:.1f} months")
    
    # Show climate zone effects
    print("\n=== Climate Zone Effects ===")
    
    base_conditions = GrowingConditions(
        environment=Environment.OUTDOOR,
        climate_zone="temperate",  # Will be changed
        space_available=5.0,
        experience_level=ExperienceLevel.INTERMEDIATE,
        available_time=TimeAvailability.MEDIUM
    )
    
    climate_zones = ["tropical", "temperate", "arid", "cold"]
    
    for climate in climate_zones:
        conditions = GrowingConditions(
            environment=base_conditions.environment,
            climate_zone=climate,
            space_available=base_conditions.space_available,
            experience_level=base_conditions.experience_level,
            available_time=base_conditions.available_time
        )
        
        forecast = yield_forecaster.forecast_yield(
            trait_analysis,
            conditions,
            BreedingTechnique.SELF_POLLINATION
        )
        
        print(f"{climate.capitalize():>10}: Yield {forecast.estimated_yield:.2f}, "
              f"Time {forecast.harvest_time_months[0]:.1f}-{forecast.harvest_time_months[1]:.1f} months")
    
    print("\n=== Demo Complete ===")


if __name__ == "__main__":
    main()