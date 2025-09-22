# Breeding API Quick Reference

## Common Use Cases

### 1. Get Basic Breeding Advice
```bash
# Simple recommendation for a genotype
POST /breeding_advice?genotype=143934
{
  "environment": "outdoor",
  "experience_level": "beginner"
}
```

### 2. Find Best Breeding Partners
```bash
# Get partners with breeding method guidance
GET /best_partners?seed=143934&include_breeding_methods=true&experience_level=intermediate
```

### 3. Get Yield Predictions
```bash
# Forecast productivity under specific conditions
POST /yield_forecast?genotype=143934
{
  "environment": "greenhouse",
  "climate_zone": "tropical",
  "space_available": 20.0
}
```

### 4. Learn Breeding Techniques
```bash
# Step-by-step guidance for specific techniques
GET /technique_guide?technique=cross_pollination&experience_level=beginner
GET /technique_guide?technique=grafting&genotype=143934
```

### 5. Enhanced Predictions with Recommendations
```bash
# Get predictions with breeding advice included
GET /predictions?top_k=10&include_breeding_recommendations=true&environment=indoor
```

## Parameter Quick Reference

### Environment Options
- `"indoor"` - Controlled indoor growing
- `"outdoor"` - Natural outdoor conditions  
- `"greenhouse"` - Protected greenhouse environment

### Experience Levels
- `"beginner"` - Simple techniques, detailed guidance
- `"intermediate"` - Balanced approach, moderate complexity
- `"advanced"` - Complex techniques, optimization focus

### Breeding Techniques
- `"cross_pollination"` - Combine traits from two parents
- `"self_pollination"` - Preserve existing trait combinations
- `"grafting"` - Combine root and shoot systems
- `"cloning"` - Exact genetic reproduction

### Time Availability
- `"low"` - Minimal maintenance techniques
- `"medium"` - Standard care requirements
- `"high"` - Intensive management approaches

## Response Format Examples

### Breeding Advice Response
```json
{
  "recommendations": [
    {
      "technique": "cross_pollination",
      "confidence": 0.85,
      "reasoning": "High genetic diversity potential",
      "success_rate": 0.75,
      "time_to_results": "3-4 months"
    }
  ],
  "user_friendly_advice": "Cross with high root-fill partners → harvest in 3-4 months, +15% productivity"
}
```

### Yield Forecast Response
```json
{
  "yield_forecast": {
    "estimated_yield": 1.23,
    "productivity_gain_percent": 15.2,
    "harvest_time_months": [3.5, 4.0],
    "confidence_interval": [1.10, 1.36]
  }
}
```

## Error Handling

### Common Errors
- `404` - Genotype not found
- `400` - Invalid parameters
- `503` - Breeding system unavailable
- `500` - Processing error

### Troubleshooting Tips
1. Verify genotype exists: `GET /predictions?top_k=1`
2. Check system status: `GET /artifacts`
3. Test with known genotype: `143934`, `142500`
4. Use valid parameter values from documentation

## Integration Examples

### Python Client
```python
import requests

# Get breeding advice
response = requests.post(
    "http://localhost:8000/breeding_advice?genotype=143934",
    json={
        "environment": "greenhouse",
        "experience_level": "intermediate",
        "space_available": 15.0
    }
)
advice = response.json()
print(advice["breeding_advice"]["user_friendly_advice"])
```

### JavaScript/Node.js
```javascript
const response = await fetch('/breeding_advice?genotype=143934', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    environment: 'indoor',
    experience_level: 'beginner',
    available_time: 'low'
  })
});
const advice = await response.json();
console.log(advice.breeding_advice.user_friendly_advice);
```

### cURL Examples
```bash
# Basic breeding advice
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{"environment":"outdoor","experience_level":"beginner"}'

# Enhanced predictions
curl "http://localhost:8000/predictions?include_breeding_recommendations=true&top_k=5"

# Technique guidance
curl "http://localhost:8000/technique_guide?technique=grafting&experience_level=intermediate"
```