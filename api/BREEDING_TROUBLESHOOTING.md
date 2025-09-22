# Breeding Recommendations Troubleshooting Guide

## Common Issues and Solutions

### 1. Service Unavailable Errors

#### Error: "Breeding recommendation system not available" (503)

**Symptoms:**
- All breeding endpoints return 503 errors
- Basic predictions work but recommendations fail
- `/artifacts` shows `breeding_system_loaded: false`

**Causes & Solutions:**

**Missing Configuration Files:**
```bash
# Check if config files exist
ls -la api/config/
# Should contain:
# - breeding_rules.json
# - growth_models.json  
# - variety_baselines.json
# - breeding_knowledge_base.json
```

**Invalid JSON Configuration:**
```bash
# Validate each config file
python -m json.tool api/config/breeding_rules.json
python -m json.tool api/config/growth_models.json
python -m json.tool api/config/variety_baselines.json
python -m json.tool api/config/breeding_knowledge_base.json
```

**Missing Dependencies:**
```bash
# Reinstall requirements
pip install -r api/requirements.txt
```

**Fix Steps:**
1. Verify all config files exist and contain valid JSON
2. Check API startup logs for specific error messages
3. Restart the API service after fixing configuration
4. Test with: `curl http://localhost:8000/artifacts`

### 2. Genotype Not Found Errors

#### Error: "Genotype 999999 not found" (404)

**Symptoms:**
- Specific genotypes return 404 errors
- Other genotypes work correctly
- Error occurs on breeding advice endpoints

**Debugging Steps:**

**Check Available Genotypes:**
```bash
# List available genotypes
curl "http://localhost:8000/predictions?top_k=10" | jq '.[].Genotype'
```

**Verify Genotype Format:**
```bash
# Correct format: numeric string
✓ "143934"
✗ 143934 (number)
✗ "G143934" (with prefix)
```

**Test with Known Genotypes:**
```bash
# Try with confirmed working genotypes
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934"
curl -X POST "http://localhost:8000/breeding_advice?genotype=142500"
```

### 3. Parameter Validation Errors

#### Error: "Invalid parameter value" (400)

**Common Parameter Issues:**

**Environment Values:**
```bash
# Valid options
✓ "indoor", "outdoor", "greenhouse"
✗ "inside", "outside", "glasshouse"
```

**Experience Levels:**
```bash
# Valid options  
✓ "beginner", "intermediate", "advanced"
✗ "novice", "expert", "professional"
```

**Breeding Techniques:**
```bash
# Valid options
✓ "cross_pollination", "self_pollination", "grafting", "cloning"
✗ "crossbreeding", "hybridization", "cutting"
```

**Numeric Ranges:**
```bash
# Space available: positive numbers
✓ 1.0, 10.5, 100.0
✗ -5.0, 0, "large"

# Top_k: 1-1000
✓ 1, 50, 1000
✗ 0, 1001, -10
```

### 4. Incomplete Recommendations

#### Issue: Missing or limited breeding advice

**Symptoms:**
- Recommendations array is empty
- Only basic advice provided
- Missing yield forecasts

**Causes & Solutions:**

**Insufficient Trait Data:**
```bash
# Check if genotype has multi-trait predictions
curl "http://localhost:8000/predictions/multi?top_k=100" | \
  jq '.rows[] | select(.Genotype=="143934")'
```

**Missing Baseline Data:**
```bash
# Verify variety baselines configuration
cat api/config/variety_baselines.json | jq '.baselines | keys'
```

**Rule Configuration Issues:**
```bash
# Check breeding rules completeness
cat api/config/breeding_rules.json | jq 'keys'
# Should include: cross_pollination_rules, self_pollination_rules, 
# grafting_rules, cloning_rules
```

**Fix Steps:**
1. Ensure genotype has complete trait predictions
2. Verify baseline variety data exists
3. Check breeding rules cover all trait combinations
4. Test with genotypes known to have complete data

### 5. Performance Issues

#### Issue: Slow response times or timeouts

**Symptoms:**
- Requests take >30 seconds
- Timeout errors in client applications
- High memory usage

**Optimization Steps:**

**Reduce Request Complexity:**
```bash
# Use smaller top_k values
curl "http://localhost:8000/predictions?top_k=10&include_breeding_recommendations=true"

# Request specific genotypes instead of large lists
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934"
```

**Check System Resources:**
```bash
# Monitor memory usage
ps aux | grep uvicorn
top -p $(pgrep uvicorn)
```

**Use Trained Model Mode:**
```bash
# Ensure trained models are loaded (faster than CSV fallback)
curl "http://localhost:8000/artifacts" | jq '.model_loaded'
# Should return: true
```

### 6. Inconsistent Results

#### Issue: Different recommendations for same inputs

**Symptoms:**
- Recommendations change between requests
- Conflicting advice for similar genotypes
- Unexpected technique suggestions

**Debugging Steps:**

**Check Configuration Consistency:**
```bash
# Verify rule thresholds are reasonable
cat api/config/breeding_rules.json | jq '.cross_pollination_rules'
cat api/config/breeding_rules.json | jq '.grafting_rules'
```

**Validate Input Consistency:**
```bash
# Ensure same parameters produce same results
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934" \
  -d '{"environment":"outdoor","experience_level":"intermediate"}' \
  -H "Content-Type: application/json"
# Run multiple times and compare results
```

**Check for Data Quality Issues:**
```bash
# Verify trait predictions are stable
curl "http://localhost:8000/predictions/multi?top_k=1" | \
  jq '.rows[0]' 
# Run multiple times to check for variation
```

## Diagnostic Commands

### System Health Check
```bash
# Complete system status
curl "http://localhost:8000/health"
curl "http://localhost:8000/artifacts"
```

### Configuration Validation
```bash
# Validate all config files
for file in api/config/*.json; do
  echo "Checking $file..."
  python -m json.tool "$file" > /dev/null && echo "✓ Valid" || echo "✗ Invalid"
done
```

### Test Known Working Examples
```bash
# Test basic functionality
curl "http://localhost:8000/predictions?top_k=1"

# Test breeding recommendations
curl -X POST "http://localhost:8000/breeding_advice?genotype=143934" \
  -H "Content-Type: application/json" \
  -d '{"environment":"outdoor","experience_level":"beginner"}'

# Test technique guide
curl "http://localhost:8000/technique_guide?technique=cross_pollination"
```

### Performance Testing
```bash
# Measure response times
time curl "http://localhost:8000/predictions?include_breeding_recommendations=true&top_k=10"

# Test concurrent requests
for i in {1..5}; do
  curl "http://localhost:8000/breeding_advice?genotype=143934" \
    -X POST -H "Content-Type: application/json" \
    -d '{"environment":"outdoor"}' &
done
wait
```

## Configuration File Templates

### Minimal breeding_rules.json
```json
{
  "cross_pollination_rules": {
    "composite_score_threshold": 0.7,
    "genetic_diversity_min": 0.3
  },
  "self_pollination_rules": {
    "trait_stability_threshold": 0.8
  },
  "grafting_rules": {
    "root_fill_threshold": -1.0
  },
  "cloning_rules": {
    "exceptional_trait_threshold": 0.9
  }
}
```

### Minimal growth_models.json
```json
{
  "environmental_factors": {
    "indoor": {"growth_modifier": 0.9, "time_modifier": 1.1},
    "outdoor": {"growth_modifier": 1.0, "time_modifier": 1.0},
    "greenhouse": {"growth_modifier": 1.2, "time_modifier": 0.9}
  },
  "climate_zones": {
    "temperate": {"yield_modifier": 1.0},
    "tropical": {"yield_modifier": 1.1},
    "arid": {"yield_modifier": 0.8}
  }
}
```

## Getting Help

### Log Analysis
```bash
# Check API logs for detailed errors
tail -f /var/log/uvicorn.log  # or wherever logs are stored

# Enable debug logging (in development)
export LOG_LEVEL=DEBUG
uvicorn main:app --reload
```

### Contact Points
- Check the main API documentation for basic troubleshooting
- Review configuration file examples in the repository
- Test with the provided example genotypes: 143934, 142500, 141856
- Use the `/artifacts` endpoint to verify system component status

### Best Practices for Troubleshooting
1. Always start with the `/health` and `/artifacts` endpoints
2. Test with known working genotypes before investigating data issues
3. Validate configuration files after any changes
4. Use smaller request parameters during debugging
5. Check system resources if experiencing performance issues
6. Keep configuration backups before making changes