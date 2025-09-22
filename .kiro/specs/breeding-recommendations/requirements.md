# Requirements Document

## Introduction

This specification extends the existing QML Breeding API to add practical breeding technique recommendations and yield forecasting capabilities. The system will translate trait predictions into actionable advice for plant breeders, particularly targeting small-scale and rooftop growers who need clear guidance on breeding methods and expected outcomes.

## Requirements

### Requirement 1: Breeding Technique Recommendation System

**User Story:** As a plant breeder, I want to receive specific breeding technique recommendations based on predicted traits, so that I can choose the most effective propagation method for my desired outcomes.

#### Acceptance Criteria

1. WHEN the system receives trait predictions for a genotype or cross THEN it SHALL analyze the trait characteristics and recommend the most suitable breeding technique
2. WHEN trait predictions indicate high genetic diversity potential THEN the system SHALL recommend cross-pollination with specific partner suggestions
3. WHEN trait predictions show stable, desirable characteristics THEN the system SHALL recommend self-pollination or cloning to preserve traits
4. WHEN trait predictions indicate structural advantages THEN the system SHALL recommend grafting with rootstock suggestions
5. IF predicted traits show moderate performance THEN the system SHALL provide multiple technique options with trade-offs
6. WHEN generating recommendations THEN the system SHALL include confidence scores and reasoning for each suggested technique
7. WHEN multiple techniques are viable THEN the system SHALL rank them by expected success rate and resource requirements

### Requirement 2: Rule-Based Breeding Decision Engine

**User Story:** As a system administrator, I want a configurable rule-based system that maps trait outputs to breeding methods, so that recommendations remain consistent and can be updated based on new research.

#### Acceptance Criteria

1. WHEN trait values exceed defined thresholds THEN the system SHALL apply corresponding breeding technique rules
2. WHEN length-to-width ratios indicate optimal plant structure THEN the system SHALL recommend preservation techniques (cloning/self-pollination)
3. WHEN root fill values are below average THEN the system SHALL recommend grafting onto superior rootstock
4. WHEN composite scores indicate breeding potential THEN the system SHALL recommend cross-pollination with top-ranked partners
5. IF trait combinations meet specific criteria THEN the system SHALL suggest hybrid breeding approaches
6. WHEN rule conflicts occur THEN the system SHALL prioritize based on user-defined breeding goals
7. WHEN new trait data is available THEN the system SHALL allow rule updates without code changes

### Requirement 3: Yield Time and Productivity Forecasting

**User Story:** As a small-scale grower, I want to know expected harvest times and productivity estimates for recommended breeding choices, so that I can plan my growing schedule and resource allocation.

#### Acceptance Criteria

1. WHEN the system calculates yield forecasts THEN it SHALL use predicted length × width × growth rate factors
2. WHEN user provides growing conditions (indoor/outdoor, climate, space) THEN the system SHALL adjust time estimates accordingly
3. WHEN forecasting productivity THEN the system SHALL compare against baseline varieties to show percentage improvements
4. WHEN generating time estimates THEN the system SHALL account for different breeding technique maturation periods
5. IF cross-pollination is recommended THEN the system SHALL add appropriate breeding cycle time to harvest estimates
6. WHEN environmental factors are specified THEN the system SHALL modify growth rate calculations based on optimal vs actual conditions
7. WHEN displaying forecasts THEN the system SHALL include confidence intervals and assumption disclaimers

### Requirement 4: User-Friendly Advisory Output

**User Story:** As a novice plant breeder, I want clear, actionable advice in plain language, so that I can successfully implement breeding recommendations without extensive technical knowledge.

#### Acceptance Criteria

1. WHEN generating advice THEN the system SHALL use non-technical language accessible to home growers
2. WHEN recommending crosses THEN the system SHALL format output as "Cross Plant A with Plant B → expect harvest in X months, with Y% productivity change"
3. WHEN suggesting techniques THEN the system SHALL include step-by-step guidance and resource requirements
4. WHEN providing time estimates THEN the system SHALL give ranges (e.g., "3-4 months") rather than precise dates
5. IF multiple options exist THEN the system SHALL present them in order of recommendation with clear pros/cons
6. WHEN displaying productivity gains THEN the system SHALL use percentage improvements and real-world comparisons
7. WHEN advice includes risks THEN the system SHALL clearly communicate potential challenges and mitigation strategies

### Requirement 5: Integration with Existing QML System

**User Story:** As a system user, I want the new breeding recommendations to seamlessly integrate with existing trait predictions, so that I can access all breeding insights through a single interface.

#### Acceptance Criteria

1. WHEN existing prediction endpoints are called THEN the system SHALL optionally include breeding recommendations in the response
2. WHEN trait predictions are generated THEN the system SHALL automatically trigger breeding technique analysis
3. WHEN best partner recommendations are provided THEN the system SHALL include specific breeding methods for each suggested cross
4. WHEN multi-trait predictions are available THEN the system SHALL use all trait data for comprehensive breeding advice
5. IF prediction confidence is low THEN the system SHALL indicate uncertainty in breeding recommendations
6. WHEN API responses include recommendations THEN the system SHALL maintain backward compatibility with existing clients
7. WHEN new recommendation features are added THEN the system SHALL not impact existing prediction performance