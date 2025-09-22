# Sprintathon QML Breeding API

Serves predictions and best parent partners using trained models from the notebook.

## Prereqs
- Python 3.12+
- Trained models in the working directory:
  - models/ folder with saved models (from notebook)
  - OR CSV artifacts as fallback:
    - qml_predictions.csv
    - qml_multi_trait_predictions.csv
    - qml_crosses_ranked.csv
    - qml_crosses_ranked_multi.csv

## Install
```
cd api
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```
# cmd
set SPRINTATHON_WORKDIR=D:\sprintathon
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# PowerShell
$env:SPRINTATHON_WORKDIR = 'D:\sprintathon'
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints

### Core Endpoints
- GET /health
- GET /artifacts
- GET /predictions?top_k=50&sort_desc=true
- GET /predictions/multi?top_k=50
- GET /best_partners?seed=143934&top_k=50
- GET /best_partners_multi?seed=143934&top_k=50

### New Breeding Recommendation Endpoints
- POST /breeding_advice?genotype=143934
- POST /yield_forecast?genotype=143934
- GET /technique_guide?technique=cross_pollination

### Enhanced Endpoints with Breeding Features
All existing endpoints now support optional breeding recommendation parameters:
- `include_breeding_recommendations=true` - Add breeding advice to predictions
- `include_breeding_methods=true` - Add method guidance to partner recommendations
- `environment`, `experience_level`, `climate_zone` - Customize recommendations

## Documentation

### API Documentation
- **[API_DOCUMENTATION.md](./API_DOCUMENTATION.md)** - Complete endpoint documentation with examples and data models
- **[BREEDING_API_QUICK_REFERENCE.md](./BREEDING_API_QUICK_REFERENCE.md)** - Quick reference for common breeding scenarios
- **[BREEDING_TROUBLESHOOTING.md](./BREEDING_TROUBLESHOOTING.md)** - Troubleshooting guide for common issues
- **[FastAPI Interactive Docs](http://localhost:8000/docs)** - Auto-generated API documentation (when running)

### Getting Started with Breeding Recommendations
1. Start the API server with breeding system enabled
2. Check system status: `GET /artifacts` (should show `breeding_system_loaded: true`)
3. Try basic breeding advice: `POST /breeding_advice?genotype=143934`
4. Explore enhanced predictions: `GET /predictions?include_breeding_recommendations=true`
5. Get technique guidance: `GET /technique_guide?technique=cross_pollination`

Set SPRINTATHON_WORKDIR to the folder containing the CSV artifacts.

