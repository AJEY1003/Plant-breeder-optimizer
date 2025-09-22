# Breeding API Examples Collection

## Example Requests and Responses

### 1. Basic Breeding Advice for Beginners

**Request:**
```bash
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": "indoor",
    "climate_zone": "temperate", 
    "space_available": 5.0,
    "experience_level": "beginner",
    "available_time": "low"
  }'
```

**Response:**
```json
{
  "genotype": "143934",
  "growing_conditions": {
    "environment": "indoor",
    "climate_zone": "temperate",
    "space_available": 5.0,
    "experience_level": "beginner",
    "available_time": "low"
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
        "technique": "cloning",
        "confidence": 0.90,
        "reasoning": "Simple technique ideal for beginners to preserve good traits",
        "success_rate": 0.85,
        "time_to_results": "2-3 weeks"
      }
    ],
    "yield_forecast": {
      "estimated_yield": 0.95,
      "productivity_gain_percent": 8.2,
      "harvest_time_months": [2.5, 3.0]
    },
    "user_friendly_advice": "Clone this variety to preserve excellent length and width traits → ready for propagation in 2-3 weeks with ~8% productivity gain in indoor conditions"
  }
}
```

### 2. Advanced Greenhouse Cross-Pollination

**Request:**
```bash
curl -X POST "http://localhost:8000/breeding_advice?genotype=142500" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": "greenhouse",
    "climate_zone": "controlled",
    "space_available": 50.0,
    "experience_level": "advanced",
    "available_time": "high"
  }'
```

**Response:**
```json
{
  "genotype": "142500",
  "growing_conditions": {
    "environment": "greenhouse",
    "climate_zone": "controlled",
    "space_available": 50.0,
    "experience_level": "advanced",
    "available_time": "high"
  },
  "breeding_advice": {
    "genotype": "142500",
    "trait_analysis": {
      "composite_score": 0.75,
      "breeding_potential": 0.88,
      "dominant_traits": ["root_fill"],
      "improvement_areas": ["length", "width"]
    },
    "recommendations": [
      {
        "technique": "cross_pollination",
        "confidence": 0.92,
        "reasoning": "High breeding potential with complementary partners available for structural improvements",
        "success_rate": 0.78,
        "time_to_results": "3-4 months"
      }
    ],
    "yield_forecast": {
      "estimated_yield": 1.67,
      "productivity_gain_percent": 28.5,
      "harvest_time_months": [3.0, 3.5]
    },
    "user_friendly_advice": "Cross with high length/width varieties like 143934 → expect harvest in 3-3.5 months with ~28% productivity gain in controlled greenhouse conditions"
  }
}
```

### 3. Finding Best Breeding Partners

**Request:**
```bash
curl "http://localhost:8000/best_partners?seed=143934&top_k=3&include_breeding_methods=true&experience_level=intermediate"
```

**Response:**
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
    },
    {
      "parent1": "143934",
      "parent2": "141856",
      "score": 0.84,
      "breeding_method": {
        "recommended_technique": "cross_pollination",
        "confidence": 0.80,
        "expected_outcome": "Balanced trait improvement across multiple characteristics",
        "steps": [
          "Collect pollen from donor plant 141856",
          "Apply to recipient flowers on plant 143934",
          "Monitor seed development over 2-3 weeks"
        ]
      }
    }
  ]
}
```

### 4. Yield Forecasting for Different Environments

**Request:**
```bash
curl -X POST "http://localhost:8000/yield_forecast?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": "outdoor",
    "climate_zone": "arid",
    "space_available": 10.0,
    "experience_level": "intermediate",
    "available_time": "medium"
  }'
```

**Response:**
```json
{
  "genotype": "143934",
  "growing_conditions": {
    "environment": "outdoor",
    "climate_zone": "arid",
    "space_available": 10.0,
    "experience_level": "intermediate",
    "available_time": "medium"
  },
  "yield_forecast": {
    "estimated_yield": 0.88,
    "productivity_gain_percent": 5.2,
    "harvest_time_months": [4.5, 5.5],
    "confidence_interval": [0.75, 1.01],
    "environmental_adjustments": {
      "climate_modifier": 0.85,
      "space_constraint_impact": 1.0,
      "experience_adjustment": 0.95
    },
    "assumptions": [
      "Adequate water supply maintained despite arid conditions",
      "Standard fertilization schedule followed",
      "No major pest or disease issues",
      "Appropriate shade/protection during extreme heat"
    ]
  },
  "baseline_comparison": {
    "reference_variety": "standard_cultivar",
    "baseline_yield": 0.84,
    "improvement_summary": "5.2% higher yield expected under these challenging conditions"
  },
  "recommendations": [
    "Implement drip irrigation for water efficiency in arid climate",
    "Consider shade cloth during peak summer heat periods",
    "Monitor soil moisture levels more frequently than in temperate zones"
  ]
}
```

### 5. Step-by-Step Technique Guidance

**Request:**
```bash
curl "http://localhost:8000/technique_guide?technique=grafting&genotype=143934&experience_level=beginner&environment=greenhouse"
```

**Response:**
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
      "Consider taking a local gardening class",
      "Join online communities for support and advice"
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

### 6. Enhanced Predictions with Breeding Recommendations

**Request:**
```bash
curl "http://localhost:8000/predictions?top_k=3&include_breeding_recommendations=true&environment=indoor&experience_level=beginner"
```

**Response:**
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
          "technique": "cloning",
          "confidence": 0.90,
          "reasoning": "Simple technique ideal for beginners to preserve excellent structural traits",
          "success_rate": 0.85,
          "time_to_results": "2-3 weeks"
        }
      ],
      "yield_forecast": {
        "estimated_yield": 1.15,
        "productivity_gain_percent": 12.8,
        "harvest_time_months": [2.5, 3.0]
      },
      "user_friendly_advice": "Clone this variety to preserve excellent length and width traits → ready for propagation in 2-3 weeks"
    }
  },
  {
    "Genotype": "142500", 
    "prediction": 2.12,
    "breeding_recommendations": {
      "genotype": "142500",
      "trait_analysis": {
        "composite_score": 0.75,
        "breeding_potential": 0.88,
        "dominant_traits": ["root_fill"],
        "improvement_areas": ["length", "width"]
      },
      "recommendations": [
        {
          "technique": "self_pollination",
          "confidence": 0.85,
          "reasoning": "Preserve strong root traits while maintaining genetic stability for beginners",
          "success_rate": 0.90,
          "time_to_results": "3-4 months"
        }
      ],
      "yield_forecast": {
        "estimated_yield": 1.08,
        "productivity_gain_percent": 8.5,
        "harvest_time_months": [3.0, 4.0]
      },
      "user_friendly_advice": "Self-pollinate to preserve strong root performance → harvest in 3-4 months with stable traits"
    }
  }
]
```

### 7. Multi-Trait Analysis with Comprehensive Breeding Advice

**Request:**
```bash
curl "http://localhost:8000/predictions/multi?top_k=2&include_breeding_recommendations=true&environment=greenhouse&experience_level=advanced"
```

**Response:**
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
            "technique": "cross_pollination",
            "confidence": 0.88,
            "reasoning": "Advanced grower can optimize trait combinations through strategic crosses",
            "success_rate": 0.75,
            "time_to_results": "3-4 months"
          },
          {
            "technique": "grafting",
            "confidence": 0.92,
            "reasoning": "Combine excellent structural traits with superior rootstock for optimal performance",
            "success_rate": 0.80,
            "time_to_results": "4-6 months"
          }
        ],
        "yield_forecast": {
          "estimated_yield": 1.78,
          "productivity_gain_percent": 32.1,
          "harvest_time_months": [3.0, 4.0]
        },
        "user_friendly_advice": "Multiple advanced options: Cross-pollination for genetic diversity or grafting for immediate root improvement → greenhouse conditions accelerate results by ~20%"
      }
    }
  ],
  "breeding_recommendations_included": true
}
```

## Integration Code Examples

### Python Client Example
```python
import requests
import json

class BreedingAPIClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def get_breeding_advice(self, genotype, environment="outdoor", experience_level="intermediate"):
        """Get comprehensive breeding advice for a genotype."""
        url = f"{self.base_url}/breeding_advice"
        params = {"genotype": genotype}
        data = {
            "environment": environment,
            "experience_level": experience_level,
            "climate_zone": "temperate",
            "space_available": 10.0,
            "available_time": "medium"
        }
        
        response = requests.post(url, params=params, json=data)
        response.raise_for_status()
        return response.json()
    
    def find_best_partners(self, seed_genotype, top_k=5, include_methods=True):
        """Find best breeding partners with method recommendations."""
        url = f"{self.base_url}/best_partners"
        params = {
            "seed": seed_genotype,
            "top_k": top_k,
            "include_breeding_methods": include_methods
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_technique_guide(self, technique, experience_level="intermediate"):
        """Get step-by-step guidance for a breeding technique."""
        url = f"{self.base_url}/technique_guide"
        params = {
            "technique": technique,
            "experience_level": experience_level
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()

# Usage example
client = BreedingAPIClient()

# Get breeding advice
advice = client.get_breeding_advice("143934", environment="greenhouse", experience_level="beginner")
print(f"Recommendation: {advice['breeding_advice']['user_friendly_advice']}")

# Find breeding partners
partners = client.find_best_partners("143934", top_k=3)
for partner in partners['results']:
    print(f"Partner: {partner['parent2']}, Score: {partner['score']}")

# Get technique guidance
guide = client.get_technique_guide("cross_pollination", experience_level="beginner")
print(f"Steps: {guide['guidance']['steps'][:3]}")  # First 3 steps
```

### JavaScript/Node.js Example
```javascript
class BreedingAPIClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }
    
    async getBreedingAdvice(genotype, options = {}) {
        const params = new URLSearchParams({ genotype });
        const body = {
            environment: options.environment || 'outdoor',
            experience_level: options.experienceLevel || 'intermediate',
            climate_zone: options.climateZone || 'temperate',
            space_available: options.spaceAvailable || 10.0,
            available_time: options.availableTime || 'medium'
        };
        
        const response = await fetch(`${this.baseUrl}/breeding_advice?${params}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        
        if (!response.ok) throw new Error(`API Error: ${response.status}`);
        return response.json();
    }
    
    async findBestPartners(seedGenotype, topK = 5, includeMethods = true) {
        const params = new URLSearchParams({
            seed: seedGenotype,
            top_k: topK,
            include_breeding_methods: includeMethods
        });
        
        const response = await fetch(`${this.baseUrl}/best_partners?${params}`);
        if (!response.ok) throw new Error(`API Error: ${response.status}`);
        return response.json();
    }
    
    async getEnhancedPredictions(topK = 10, includeRecommendations = true, options = {}) {
        const params = new URLSearchParams({
            top_k: topK,
            include_breeding_recommendations: includeRecommendations,
            environment: options.environment || 'outdoor',
            experience_level: options.experienceLevel || 'intermediate'
        });
        
        const response = await fetch(`${this.baseUrl}/predictions?${params}`);
        if (!response.ok) throw new Error(`API Error: ${response.status}`);
        return response.json();
    }
}

// Usage example
const client = new BreedingAPIClient();

async function demonstrateAPI() {
    try {
        // Get breeding advice for indoor beginner
        const advice = await client.getBreedingAdvice('143934', {
            environment: 'indoor',
            experienceLevel: 'beginner'
        });
        console.log('Breeding advice:', advice.breeding_advice.user_friendly_advice);
        
        // Find best partners
        const partners = await client.findBestPartners('143934', 3);
        console.log('Best partners:', partners.results.map(p => p.parent2));
        
        // Get enhanced predictions
        const predictions = await client.getEnhancedPredictions(5, true, {
            environment: 'greenhouse'
        });
        console.log('Top genotype:', predictions[0].Genotype);
        
    } catch (error) {
        console.error('API Error:', error.message);
    }
}

demonstrateAPI();
```

## Testing Commands

### Quick API Health Check
```bash
# Test basic connectivity
curl -s "http://localhost:8000/health" | jq '.'

# Check system status
curl -s "http://localhost:8000/artifacts" | jq '.breeding_system_loaded'
```

### Test All New Endpoints
```bash
#!/bin/bash
# Test script for all breeding endpoints

echo "Testing breeding advice..."
curl -s -X POST "http://localhost:8000/breeding_advice?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{"environment":"outdoor","experience_level":"beginner"}' | jq '.breeding_advice.user_friendly_advice'

echo "Testing yield forecast..."
curl -s -X POST "http://localhost:8000/yield_forecast?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{"environment":"greenhouse"}' | jq '.yield_forecast.productivity_gain_percent'

echo "Testing technique guide..."
curl -s "http://localhost:8000/technique_guide?technique=cross_pollination&experience_level=beginner" | jq '.guidance.difficulty_level'

echo "Testing enhanced predictions..."
curl -s "http://localhost:8000/predictions?top_k=1&include_breeding_recommendations=true" | jq '.[0].breeding_recommendations.user_friendly_advice'

echo "Testing enhanced partners..."
curl -s "http://localhost:8000/best_partners?seed=143934&top_k=1&include_breeding_methods=true" | jq '.results[0].breeding_method.recommended_technique'
```