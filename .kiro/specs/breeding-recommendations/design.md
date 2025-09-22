# Design Document

## Overview

The Breeding Recommendations System extends the existing QML Breeding API with intelligent breeding technique recommendations and yield forecasting. The system analyzes trait predictions to provide actionable advice for plant breeders, focusing on practical guidance for small-scale and rooftop growers.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    A[Existing QML Predictor] --> B[Trait Analysis Engine]
    B --> C[Rule-Based Decision Engine]
    C --> D[Breeding Technique Recommender]
    B --> E[Yield Forecasting Engine]
    D --> F[Advisory Output Generator]
    E --> F
    F --> G[Enhanced API Responses]
    
    H[Configuration Files] --> C
    I[Growth Models] --> E
    J[Breeding Knowledge Base] --> D
```

### System Integration

The new components integrate with the existing system through:
- **Trait Prediction Pipeline**: Intercepts predictions from `QMLPredictor`
- **API Enhancement**: Extends existing endpoints with optional recommendation parameters
- **Data Flow**: Uses existing genotype/phenotype data plus new configuration files

## Components and Interfaces

### 1. Trait Analysis Engine

**Purpose**: Processes raw trait predictions into breeding-relevant metrics

**Interface**:
```python
class TraitAnalyzer:
    def analyze_traits(self, predictions: Dict[str, float]) -> TraitAnalysis
    def calculate_breeding_potential(self, traits: TraitAnalysis) -> float
    def identify_trait_strengths(self, traits: TraitAnalysis) -> List[str]
    def detect_improvement_areas(self, traits: TraitAnalysis) -> List[str]
```

**Key Methods**:
- Normalizes trait values against population statistics
- Calculates composite breeding scores
- Identifies dominant characteristics
- Flags potential genetic bottlenecks

### 2. Rule-Based Decision Engine

**Purpose**: Maps trait characteristics to breeding technique recommendations using configurable rules

**Interface**:
```python
class BreedingRuleEngine:
    def __init__(self, rules_config: str)
    def evaluate_rules(self, trait_analysis: TraitAnalysis) -> List[BreedingRecommendation]
    def get_technique_scores(self, traits: TraitAnalysis) -> Dict[str, float]
    def update_rules(self, new_rules: Dict) -> None
```

**Rule Configuration Format**:
```json
{
  "cross_pollination_rules": {
    "composite_score_threshold": 0.7,
    "genetic_diversity_min": 0.3,
    "trait_complementarity_weight": 0.4
  },
  "self_pollination_rules": {
    "trait_stability_threshold": 0.8,
    "desired_trait_count_min": 3
  },
  "grafting_rules": {
    "root_fill_threshold": -1.0,
    "structural_advantage_min": 0.6
  },
  "cloning_rules": {
    "exceptional_trait_threshold": 0.9,
    "genetic_uniformity_desired": true
  }
}
```

### 3. Breeding Technique Recommender

**Purpose**: Generates specific breeding method recommendations with detailed guidance

**Interface**:
```python
class BreedingRecommender:
    def recommend_techniques(self, trait_analysis: TraitAnalysis, 
                           rule_results: List[BreedingRecommendation]) -> List[TechniqueRecommendation]
    def get_cross_pollination_advice(self, genotype: str, partners: List[str]) -> CrossPollinationAdvice
    def get_grafting_recommendations(self, scion_traits: TraitAnalysis) -> GraftingAdvice
    def get_cloning_guidance(self, traits: TraitAnalysis) -> CloningAdvice
```

**Data Models**:
```python
@dataclass
class TechniqueRecommendation:
    technique: str  # "cross_pollination", "self_pollination", "grafting", "cloning"
    confidence: float
    reasoning: str
    steps: List[str]
    resources_needed: List[str]
    success_rate: float
    time_to_results: str
```

### 4. Yield Forecasting Engine

**Purpose**: Predicts harvest times and productivity based on trait predictions and growing conditions

**Interface**:
```python
class YieldForecaster:
    def forecast_yield(self, traits: TraitAnalysis, conditions: GrowingConditions) -> YieldForecast
    def calculate_productivity_gain(self, baseline_variety: str, predicted_traits: TraitAnalysis) -> float
    def estimate_harvest_time(self, breeding_technique: str, traits: TraitAnalysis, 
                            conditions: GrowingConditions) -> TimeEstimate
```

**Growth Models**:
- **Base Growth Rate**: `growth_rate = f(length, width, environmental_factors)`
- **Technique Modifiers**: Different breeding methods have different maturation periods
- **Environmental Adjustments**: Indoor vs outdoor, climate zone, space constraints

**Yield Calculation**:
```python
# Simplified yield model
estimated_yield = (predicted_length * predicted_width * growth_rate_factor) * environmental_modifier
productivity_gain = (estimated_yield - baseline_yield) / baseline_yield * 100
```

### 5. Advisory Output Generator

**Purpose**: Converts technical recommendations into user-friendly advice

**Interface**:
```python
class AdvisoryGenerator:
    def generate_breeding_advice(self, recommendations: List[TechniqueRecommendation], 
                               yield_forecast: YieldForecast) -> BreedingAdvice
    def format_cross_advice(self, parent1: str, parent2: str, forecast: YieldForecast) -> str
    def create_step_by_step_guide(self, technique: TechniqueRecommendation) -> List[str]
```

**Output Format Examples**:
- `"Cross Plant A (143934) with Plant B (142500) → expect harvest in 3.5-4 months, with ~23% higher productivity"`
- `"Clone this variety to preserve exceptional length traits → ready for propagation in 2-3 weeks"`
- `"Graft onto rootstock variety 142732 to improve root performance → mature plants in 4-6 months"`

## Data Models

### Core Data Structures

```python
@dataclass
class TraitAnalysis:
    genotype: str
    normalized_traits: Dict[str, float]
    composite_score: float
    breeding_potential: float
    dominant_traits: List[str]
    improvement_areas: List[str]

@dataclass
class GrowingConditions:
    environment: str  # "indoor", "outdoor", "greenhouse"
    climate_zone: str
    space_available: float  # square meters
    experience_level: str  # "beginner", "intermediate", "advanced"
    available_time: str  # "low", "medium", "high"

@dataclass
class YieldForecast:
    estimated_yield: float
    productivity_gain_percent: float
    harvest_time_months: Tuple[float, float]  # min, max
    confidence_interval: Tuple[float, float]
    assumptions: List[str]

@dataclass
class BreedingAdvice:
    primary_recommendation: TechniqueRecommendation
    alternative_options: List[TechniqueRecommendation]
    yield_forecast: YieldForecast
    user_friendly_summary: str
    detailed_steps: List[str]
    warnings_and_tips: List[str]
```

## Error Handling

### Exception Types
- `InsufficientTraitDataError`: When trait predictions are incomplete
- `InvalidGrowingConditionsError`: When user-provided conditions are unrealistic
- `RuleConfigurationError`: When breeding rules are malformed
- `ForecastingError`: When yield calculations fail

### Error Recovery Strategies
- **Graceful Degradation**: Provide basic recommendations when advanced features fail
- **Default Fallbacks**: Use conservative estimates when specific data is unavailable
- **User Feedback**: Clear error messages with suggested corrections

## Testing Strategy

### Unit Testing
- **Trait Analysis**: Test normalization and scoring algorithms with known datasets
- **Rule Engine**: Verify rule evaluation with various trait combinations
- **Yield Forecasting**: Validate calculations against historical breeding data
- **Output Generation**: Ensure user-friendly formatting meets readability standards

### Integration Testing
- **API Integration**: Test new endpoints with existing QML prediction system
- **Data Flow**: Verify trait predictions flow correctly through recommendation pipeline
- **Configuration Loading**: Test rule updates and configuration changes

### Performance Testing
- **Response Time**: Ensure recommendations don't significantly slow API responses
- **Memory Usage**: Monitor memory consumption with large genotype datasets
- **Concurrent Users**: Test system behavior under multiple simultaneous requests

### User Acceptance Testing
- **Recommendation Quality**: Validate advice accuracy with plant breeding experts
- **Usability**: Test user-friendly output with target audience (home growers)
- **Completeness**: Ensure all breeding scenarios are covered appropriately

## Configuration Management

### Rule Configuration Files
- `breeding_rules.json`: Core decision rules for technique selection
- `growth_models.json`: Environmental factors and growth rate modifiers
- `variety_baselines.json`: Reference data for productivity comparisons

### Environment-Specific Settings
- Development: Relaxed thresholds for testing
- Production: Validated rules based on research data
- User Customization: Allow advanced users to adjust recommendation sensitivity