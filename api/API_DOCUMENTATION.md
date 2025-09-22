# Breeding Recommendations API Documentation

## Overview

The Breeding Recommendations API extends the existing QML Breeding API with intelligent breeding technique recommendations and yield forecasting capabilities. This system analyzes trait predictions to provide actionable advice for plant breeders, particularly targeting small-scale and rooftop growers.

## Base URL

```
http://localhost:8000
```

## Authentication

No authentication required for this API.

## New Endpoints

### 1. Enhanced Predictions with Breeding Recommendations

#### GET /predictions

Enhanced version of the existing predictions endpoint with optional breeding recommendations.

**Parameters:**
- `top_k` (integer, optional): Number of top predictions to return (1-1000, default: 50)
- `sort_desc` (boolean, optional): Sort in descending order (default: true)
- `include_breeding_recommendations` (boolean, optional): Include breeding technique recommendations (default: false)
- `environment` (string, optional): Growing environment for recommendations ("indoor", "outdoor", "greenhouse", default: "outdoor")
- `climate_zone` (string, optional): Climate zone for yield forecasting (default: "temperate")
- `space_available` (float, optional): Available growing space in square meters (default: 10.0)
- `experience_level` (string, optional): User experience level ("beginner", "intermediate", "advanced", default: "intermediate")

**Example Request:**
```bash
GET /predictions?top_k=10&include_breeding_recommendations=true&environment=indoor&experience_level=beginner
```

**Example Response:**
```json
[
  {
    "Genotype": "143934",
    "prediction": 2.45,
    "breeding_recommendations": {
      "genotype": "143934",
      "trait_analysis": {
        "composite_score": 0.82,
        "breeding_potential": 0.78,
        "dominant_traits": ["length", "width"],
        "improvement_areas": ["root_fill"]
      },
      "recommendations": [
        {
          "technique": "cross_pollination",
          "confidence": 0.85,
          "reasoning": "High genetic diversity potential with strong structural traits",
          "success_rate": 0.75,
          "time_to_results": "3-4 months"
        }
      ],
      "yield_forecast": {
        "estimated_yield": 1.23,
        "productivity_gain_percent": 15.2,
        "harvest_time_months": [3.5, 4.0]
      },
      "user_friendly_advice": "Cross this variety with high root-fill partners → expect harvest in 3.5-4 months, with ~15% higher productivity"
    }
  }
]
```

### 2. Enhanced Multi-Trait Predictions

#### GET /predictions/multi

Enhanced multi-trait predictions with comprehensive breeding advice.

**Parameters:**
- `top_k` (integer, optional): Number of top predictions to return (1-1000, default: 50)
- `include_breeding_recommendations` (boolean, optional): Include comprehensive breeding advice (default: false)
- `environment` (string, optional): Growing environment ("indoor", "outdoor", "greenhouse", default: "outdoor")
- `climate_zone` (string, optional): Climate zone for yield forecasting (default: "temperate")
- `space_available` (float, optional): Available growing space in square meters (default: 10.0)
- `experience_level` (string, optional): User experience level ("beginner", "intermediate", "advanced", default: "intermediate")

**Example Request:**
```bash
GET /predictions/multi?top_k=5&include_breeding_recommendations=true&environment=greenhouse&climate_zone=tropical
```

**Example Response:**
```json
{
  "traits": ["pred_length", "pred_width", "pred_root_fill"],
  "rows": [
    {
      "Genotype": "143934",
      "pred_length": 2.1,
      "pred_width": 1.8,
      "pred_root_fill": -0.3,
      "breeding_recommendations": {
        "genotype": "143934",
        "trait_analysis": {
          "composite_score": 0.82,
          "breeding_potential": 0.78,
          "dominant_traits": ["length", "width"],
          "improvement_areas": ["root_fill"]
        },
        "recommendations": [
          {
            "technique": "grafting",
            "confidence": 0.90,
            "reasoning": "Poor root performance suggests grafting onto superior rootstock",
            "success_rate": 0.80,
            "time_to_results": "4-6 months"
          }
        ],
        "yield_forecast": {
          "estimated_yield": 1.45,
          "productivity_gain_percent": 22.3,
          "harvest_time_months": [4.0, 6.0]
        },
        "user_friendly_advice": "Graft onto rootstock variety 142732 to improve root performance → mature plants in 4-6 months with ~22% productivity gain"
      }
    }
  ],
  "breeding_recommendations_included": true
}
```

### 3. Enhanced Best Partners with Breeding Methods

#### GET /best_partners

Enhanced partner recommendations with specific breeding method guidance.

**Parameters:**
- `seed` (string, required): Target genotype for finding breeding partners
- `top_k` (integer, optional): Number of top partners to return (1-1000, default: 50)
- `include_breeding_methods` (boolean, optional): Include specific breeding method recommendations (default: false)
- `environment` (string, optional): Growing environment for method selection (default: "outdoor")
- `experience_level` (string, optional): User experience level (default: "intermediate")

**Example Request:**
```bash
GET /best_partners?seed=143934&top_k=3&include_breeding_methods=true&experience_level=beginner
```

**Example Response:**
```json
{
  "seed": "143934",
  "score_column": "predicted_value",
  "model_loaded": true,
  "breeding_methods_included": true,
  "results": [
    {
      "parent1": "143934",
      "parent2": "142500",
      "score": 0.89,
      "breeding_method": {
        "recommended_technique": "cross_pollination",
        "confidence": 0.85,
        "expected_outcome": "Improved trait combination with enhanced root performance",
        "steps": [
          "Collect pollen from donor plant 142500",
          "Apply to recipient flowers on plant 143934",
          "Monitor seed development over 2-3 weeks"
        ]
      }
    }
  ]
}
```

### 4. Comprehensive Breeding Advice

#### POST /breeding_advice

Get comprehensive breeding recommendations for a specific genotype with detailed growing conditions.

**Parameters:**
- `genotype` (string, required, query): Target genotype for breeding advice

**Request Body:**
```json
{
  "environment": "indoor",
  "climate_zone": "temperate",
  "space_available": 15.0,
  "experience_level": "intermediate",
  "available_time": "medium"
}
```

**Example Request:**
```bash
POST /breeding_advice?genotype=143934
Content-Type: application/json

{
  "environment": "greenhouse",
  "climate_zone": "tropical",
  "space_available": 25.0,
  "experience_level": "advanced",
  "available_time": "high"
}
```

**Example Response:**
```json
{
  "genotype": "143934",
  "growing_conditions": {
    "environment": "greenhouse",
    "climate_zone": "tropical",
    "space_available": 25.0,
    "experience_level": "advanced",
    "available_time": "high"
  },
  "breeding_advice": {
    "genotype": "143934",
    "trait_analysis": {
      "composite_score": 0.82,
      "breeding_potential": 0.78,
      "dominant_traits": ["length", "width"],
      "improvement_areas": ["root_fill"]
    },
    "recommendations": [
      {
        "technique": "cross_pollination",
        "confidence": 0.85,
        "reasoning": "High genetic diversity potential with complementary partner traits available",
        "success_rate": 0.75,
        "time_to_results": "3-4 months"
      },
      {
        "technique": "grafting",
        "confidence": 0.90,
        "reasoning": "Poor root performance suggests grafting onto superior rootstock",
        "success_rate": 0.80,
        "time_to_results": "4-6 months"
      }
    ],
    "yield_forecast": {
      "estimated_yield": 1.67,
      "productivity_gain_percent": 28.5,
      "harvest_time_months": [3.5, 4.0]
    },
    "user_friendly_advice": "Multiple breeding options available: Cross-pollination for genetic diversity or grafting for improved root performance. Greenhouse conditions will accelerate growth by ~20%."
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 5. Yield Forecasting

#### POST /yield_forecast

Get detailed yield and productivity predictions for a genotype under specific growing conditions.

**Parameters:**
- `genotype` (string, required, query): Target genotype for yield forecasting

**Request Body:**
```json
{
  "environment": "outdoor",
  "climate_zone": "temperate",
  "space_available": 10.0,
  "experience_level": "intermediate",
  "available_time": "medium"
}
```

**Example Request:**
```bash
POST /yield_forecast?genotype=143934
Content-Type: application/json

{
  "environment": "outdoor",
  "climate_zone": "arid",
  "space_available": 5.0,
  "experience_level": "beginner",
  "available_time": "low"
}
```

**Example Response:**
```json
{
  "genotype": "143934",
  "growing_conditions": {
    "environment": "outdoor",
    "climate_zone": "arid",
    "space_available": 5.0,
    "experience_level": "beginner",
    "available_time": "low"
  },
  "yield_forecast": {
    "estimated_yield": 0.95,
    "productivity_gain_percent": 8.2,
    "harvest_time_months": [4.5, 5.5],
    "confidence_interval": [0.85, 1.05],
    "environmental_adjustments": {
      "climate_modifier": 0.85,
      "space_constraint_impact": 0.90,
      "experience_adjustment": 0.95
    },
    "assumptions": [
      "Adequate water supply maintained",
      "Standard fertilization schedule followed",
      "No major pest or disease issues"
    ]
  },
  "baseline_comparison": {
    "reference_variety": "standard_cultivar",
    "baseline_yield": 0.88,
    "improvement_summary": "8.2% higher yield expected under these conditions"
  },
  "recommendations": [
    "Consider shade cloth during peak summer heat",
    "Implement drip irrigation for water efficiency",
    "Start with proven varieties for first growing season"
  ]
}
```

### 6. Technique Guide

#### GET /technique_guide

Get step-by-step guidance for specific breeding techniques.

**Parameters:**
- `technique` (string, required): Breeding technique ("cross_pollination", "self_pollination", "grafting", "cloning")
- `genotype` (string, optional): Specific genotype for tailored advice
- `experience_level` (string, optional): User experience level (default: "intermediate")
- `environment` (string, optional): Growing environment (default: "outdoor")

**Example Request:**
```bash
GET /technique_guide?technique=grafting&genotype=143934&experience_level=beginner&environment=greenhouse
```

**Example Response:**
```json
{
  "technique": "grafting",
  "genotype": "143934",
  "experience_level": "beginner",
  "environment": "greenhouse",
  "guidance": {
    "overview": "Step-by-step guide for grafting breeding technique",
    "steps": [
      "Select healthy rootstock with strong root system",
      "Choose scion with desired above-ground traits",
      "Make clean diagonal cuts on both rootstock and scion",
      "Join cut surfaces ensuring cambium layers align",
      "Secure graft union with grafting tape or clips"
    ],
    "required_resources": [
      "Sharp grafting knife",
      "Grafting tape or clips",
      "Grafting wax or sealant",
      "Rootstock plants",
      "Humidity chamber or plastic covers"
    ],
    "success_tips": [
      "Ensure rootstock and scion are compatible species",
      "Make cuts quickly to prevent tissue drying",
      "Maintain high humidity during healing period",
      "Start with easy-to-grow varieties",
      "Consider taking a local gardening class"
    ],
    "estimated_time": "2-6 months depending on species and technique",
    "difficulty_level": "intermediate"
  },
  "genotype_specific_advice": {
    "recommended_rootstock": ["142732", "141856"],
    "compatibility_notes": "Strong structural traits make this variety excellent for scion material",
    "success_probability": 0.85
  }
}
```

## Data Models

### BreedingRecommendationRequest

```json
{
  "environment": "string (indoor|outdoor|greenhouse)",
  "climate_zone": "string",
  "space_available": "number (square meters)",
  "experience_level": "string (beginner|intermediate|advanced)",
  "available_time": "string (low|medium|high)"
}
```

### TraitAnalysis

```json
{
  "composite_score": "number (0-1)",
  "breeding_potential": "number (0-1)",
  "dominant_traits": ["string"],
  "improvement_areas": ["string"]
}
```

### TechniqueRecommendation

```json
{
  "technique": "string (cross_pollination|self_pollination|grafting|cloning)",
  "confidence": "number (0-1)",
  "reasoning": "string",
  "success_rate": "number (0-1)",
  "time_to_results": "string"
}
```

### YieldForecast

```json
{
  "estimated_yield": "number",
  "productivity_gain_percent": "number",
  "harvest_time_months": ["number", "number"],
  "confidence_interval": ["number", "number"],
  "assumptions": ["string"]
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid parameter value or missing required field"
}
```

### 404 Not Found
```json
{
  "detail": "Genotype 999999 not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Failed to generate breeding recommendations: [error details]"
}
```

### 503 Service Unavailable
```json
{
  "detail": "Breeding recommendation system not available"
}
```

## Breeding Scenarios Examples

### Scenario 1: Beginner Indoor Grower

**Request:**
```bash
POST /breeding_advice?genotype=143934
{
  "environment": "indoor",
  "climate_zone": "temperate",
  "space_available": 2.0,
  "experience_level": "beginner",
  "available_time": "low"
}
```

**Expected Advice:**
- Simple techniques like cloning or self-pollination
- Conservative time estimates
- Detailed step-by-step guidance
- Resource lists with beginner-friendly options

### Scenario 2: Advanced Greenhouse Operation

**Request:**
```bash
POST /breeding_advice?genotype=142500
{
  "environment": "greenhouse",
  "climate_zone": "controlled",
  "space_available": 100.0,
  "experience_level": "advanced",
  "available_time": "high"
}
```

**Expected Advice:**
- Complex breeding strategies including cross-pollination
- Optimized timing and resource utilization
- Advanced techniques and experimental approaches
- Detailed yield optimization recommendations

### Scenario 3: Cross-Pollination Partner Selection

**Request:**
```bash
GET /best_partners?seed=143934&include_breeding_methods=true&experience_level=intermediate
```

**Expected Response:**
- Ranked list of compatible partners
- Specific cross-pollination guidance for each partner
- Expected outcomes and trait combinations
- Step-by-step breeding instructions

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. "Breeding recommendation system not available" (503 Error)

**Cause:** The breeding recommendation components failed to load during API startup.

**Solutions:**
- Check that all configuration files exist in `api/config/`:
  - `breeding_rules.json`
  - `growth_models.json`
  - `variety_baselines.json`
  - `breeding_knowledge_base.json`
- Verify configuration file format is valid JSON
- Check API logs for specific loading errors
- Restart the API service

#### 2. "Genotype not found" (404 Error)

**Cause:** The requested genotype doesn't exist in the dataset.

**Solutions:**
- Verify genotype ID format (should be numeric string like "143934")
- Check available genotypes using `/predictions` endpoint
- Ensure the genotype exists in your phenotype data
- Try with a known working genotype for testing

#### 3. "Invalid parameter value" (400 Error)

**Cause:** Request parameters don't match expected values or formats.

**Solutions:**
- Check parameter values against allowed options:
  - `environment`: "indoor", "outdoor", "greenhouse"
  - `experience_level`: "beginner", "intermediate", "advanced"
  - `available_time`: "low", "medium", "high"
- Ensure numeric parameters are within valid ranges
- Verify JSON request body format for POST endpoints

#### 4. Incomplete or Missing Recommendations

**Cause:** Insufficient trait data or configuration issues.

**Solutions:**
- Verify that multi-trait predictions are available for the genotype
- Check that all required trait columns exist in your data
- Ensure breeding rules configuration covers the trait combinations
- Try with genotypes that have complete trait data

#### 5. Slow Response Times

**Cause:** Complex calculations or large datasets.

**Solutions:**
- Reduce `top_k` parameter for faster responses
- Set `include_breeding_recommendations=false` for basic predictions
- Consider caching frequently requested genotypes
- Monitor system resources and scale if needed

#### 6. Inconsistent Recommendations

**Cause:** Configuration conflicts or data quality issues.

**Solutions:**
- Review breeding rules configuration for conflicts
- Check trait data quality and completeness
- Verify that baseline variety data is accurate
- Update configuration files based on latest research

### Performance Optimization

#### For High-Volume Usage:
- Use the trained model mode instead of CSV fallback
- Implement response caching for frequently requested genotypes
- Consider batch processing for multiple genotype requests
- Monitor memory usage with large datasets

#### For Development/Testing:
- Use smaller `top_k` values during development
- Test with known genotypes that have complete data
- Use CSV fallback mode for consistent test results
- Enable detailed logging for debugging

### Configuration Validation

#### Breeding Rules Configuration:
```bash
# Validate JSON format
python -m json.tool api/config/breeding_rules.json

# Check required sections exist
grep -E "(cross_pollination_rules|self_pollination_rules|grafting_rules|cloning_rules)" api/config/breeding_rules.json
```

#### Growth Models Configuration:
```bash
# Validate JSON format
python -m json.tool api/config/growth_models.json

# Check environmental factors
grep -E "(indoor|outdoor|greenhouse)" api/config/growth_models.json
```

### API Health Checks

#### Basic Health Check:
```bash
curl http://localhost:8000/health
```

#### System Status Check:
```bash
curl http://localhost:8000/artifacts
```

#### Test Breeding Recommendations:
```bash
curl "http://localhost:8000/predictions?top_k=1&include_breeding_recommendations=true"
```

## Support and Resources

### Getting Help:
- Check API logs for detailed error messages
- Use the `/artifacts` endpoint to verify system status
- Test with simple requests before complex scenarios
- Refer to the main API documentation for basic endpoint usage

### Best Practices:
- Always validate input parameters before making requests
- Handle errors gracefully in client applications
- Cache responses when appropriate to reduce API load
- Use appropriate timeout values for breeding recommendation requests
- Test with known good genotypes before production use