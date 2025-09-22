from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np
import os
from model_predictor import load_predictor, QMLPredictor
from trait_analyzer import TraitAnalyzer
from breeding_rule_engine import BreedingRuleEngine
from breeding_recommender import BreedingRecommender
from yield_forecaster import YieldForecaster
from advisory_generator import AdvisoryGenerator
from breeding_models import GrowingConditions, Environment, ExperienceLevel, TimeAvailability


WORKDIR = os.environ.get("SPRINTATHON_WORKDIR", os.path.join(os.getcwd(), ".."))
MODEL_DIR = os.path.join(WORKDIR, "Modeltrain", "models")

# Try to load the trained model predictor
try:
    predictor = load_predictor(MODEL_DIR)
    model_loaded = True
    print(f"✅ Loaded trained models from {MODEL_DIR}")
except Exception as e:
    predictor = None
    model_loaded = False
    print(f"❌ Could not load models from {MODEL_DIR}: {e}")
    print("Falling back to CSV-based predictions")

# Initialize breeding recommendation components
try:
    trait_analyzer = TraitAnalyzer()
    rule_engine = BreedingRuleEngine()
    breeding_recommender = BreedingRecommender()
    yield_forecaster = YieldForecaster()
    advisory_generator = AdvisoryGenerator()
    breeding_system_loaded = True
    print("✅ Loaded breeding recommendation system")
except Exception as e:
    trait_analyzer = None
    rule_engine = None
    breeding_recommender = None
    yield_forecaster = None
    advisory_generator = None
    breeding_system_loaded = False
    print(f"❌ Could not load breeding recommendation system: {e}")

# CSV fallback paths
PRED_PATH = os.path.join(WORKDIR, "Modeltrain", "qml_predictions.csv")
PRED_MT_PATH = os.path.join(WORKDIR, "Modeltrain", "qml_multi_trait_predictions.csv")
CROSSES_PATH = os.path.join(WORKDIR, "Modeltrain", "qml_crosses_ranked.csv")
CROSSES_MT_PATH = os.path.join(WORKDIR, "Modeltrain", "qml_crosses_ranked_multi.csv")


class Prediction(BaseModel):
    Genotype: str
    prediction: float


class BestPartner(BaseModel):
    parent1: str
    parent2: str
    score: float


class BreedingRecommendationRequest(BaseModel):
    environment: Optional[str] = "outdoor"
    climate_zone: Optional[str] = "temperate"
    space_available: Optional[float] = 10.0
    experience_level: Optional[str] = "intermediate"
    available_time: Optional[str] = "medium"


class PredictionWithRecommendations(BaseModel):
    Genotype: str
    prediction: float
    breeding_recommendations: Optional[Dict[str, Any]] = None


app = FastAPI(title="Sprintathon QML Breeding API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _read_csv_or_404(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Artifact not found: {path}")
    try:
        return pd.read_csv(path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read {path}: {e}")


def _generate_breeding_recommendations(genotype: str, traits: Dict[str, float], 
                                     growing_conditions: Optional[GrowingConditions] = None) -> Optional[Dict[str, Any]]:
    """Generate breeding recommendations for a genotype with given traits."""
    if not breeding_system_loaded:
        return None
    
    try:
        # Analyze traits
        trait_analysis = trait_analyzer.analyze_traits(genotype, traits)
        
        # Get rule-based recommendations
        rule_results = rule_engine.evaluate_rules(trait_analysis)
        
        # Generate technique recommendations
        technique_recommendations = breeding_recommender.recommend_techniques(trait_analysis, rule_results)
        
        # Generate yield forecast if growing conditions provided
        yield_forecast = None
        if growing_conditions:
            yield_forecast = yield_forecaster.forecast_yield(trait_analysis, growing_conditions)
        
        # Generate user-friendly advice
        breeding_advice = advisory_generator.generate_breeding_advice(
            technique_recommendations, yield_forecast
        )
        
        return {
            "genotype": genotype,
            "trait_analysis": {
                "composite_score": trait_analysis.composite_score,
                "breeding_potential": trait_analysis.breeding_potential,
                "dominant_traits": trait_analysis.dominant_traits,
                "improvement_areas": trait_analysis.improvement_areas
            },
            "recommendations": [
                {
                    "technique": rec.technique.value,
                    "confidence": rec.confidence,
                    "reasoning": rec.reasoning,
                    "success_rate": rec.success_rate,
                    "time_to_results": rec.time_to_results
                } for rec in technique_recommendations
            ],
            "yield_forecast": {
                "estimated_yield": yield_forecast.estimated_yield if yield_forecast else None,
                "productivity_gain_percent": yield_forecast.productivity_gain_percent if yield_forecast else None,
                "harvest_time_months": yield_forecast.harvest_time_months if yield_forecast else None
            } if yield_forecast else None,
            "user_friendly_advice": breeding_advice.user_friendly_summary if breeding_advice else None
        }
    except Exception as e:
        print(f"Warning: Could not generate breeding recommendations for {genotype}: {e}")
        return None


@app.get("/")
def root() -> dict:
    return {
        "message": "Sprintathon QML Breeding API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "artifacts": "/artifacts", 
            "predictions": "/predictions",
            "predictions_multi": "/predictions/multi",
            "best_partners": "/best_partners?seed=GENOTYPE_ID",
            "best_partners_multi": "/best_partners_multi?seed=GENOTYPE_ID",
            "breeding_advice": "/breeding_advice",
            "yield_forecast": "/yield_forecast",
            "technique_guide": "/technique_guide",
            "docs": "/docs"
        },
        "status": "running"
    }

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/artifacts")
def artifacts() -> dict:
    return {
        "workdir": WORKDIR,
        "model_loaded": model_loaded,
        "breeding_system_loaded": breeding_system_loaded,
        "model_dir": MODEL_DIR,
        "csv_exists": {
            "qml_predictions.csv": os.path.exists(PRED_PATH),
            "qml_multi_trait_predictions.csv": os.path.exists(PRED_MT_PATH),
            "qml_crosses_ranked.csv": os.path.exists(CROSSES_PATH),
            "qml_crosses_ranked_multi.csv": os.path.exists(CROSSES_MT_PATH),
        },
    }


@app.get("/predictions")
def predictions(
    top_k: int = Query(50, ge=1, le=1000), 
    sort_desc: bool = True,
    include_breeding_recommendations: bool = Query(False, description="Include breeding technique recommendations"),
    environment: Optional[str] = Query("outdoor", description="Growing environment for recommendations"),
    climate_zone: Optional[str] = Query("temperate", description="Climate zone for yield forecasting"),
    space_available: Optional[float] = Query(10.0, description="Available growing space in square meters"),
    experience_level: Optional[str] = Query("intermediate", description="User experience level")
):
    if model_loaded and predictor:
        # Use trained model for real-time prediction
        try:
            # Load the original data to get all genotypes
            pheno_path = os.path.join(WORKDIR, "Modeltrain", "pheno_GWASpoly.csv")
            pheno = pd.read_csv(pheno_path)
            
            # Get predictions for all genotypes using the trained model
            predictions = []
            for _, row in pheno.iterrows():
                genotype = str(row['Genotype'])
                try:
                    # Use the predictor to get real-time prediction
                    pred_value = predictor.predict_single_trait(genotype)
                    
                    result = {
                        "Genotype": genotype,
                        "prediction": float(pred_value)
                    }
                    
                    # Add breeding recommendations if requested
                    if include_breeding_recommendations:
                        growing_conditions = GrowingConditions(
                            environment=Environment(environment),
                            climate_zone=climate_zone,
                            space_available=space_available,
                            experience_level=ExperienceLevel(experience_level),
                            available_time=TimeAvailability.MEDIUM
                        )
                        
                        # Get multi-trait predictions for recommendations
                        multi_traits = predictor.predict_multi_trait(genotype)
                        breeding_rec = _generate_breeding_recommendations(genotype, multi_traits, growing_conditions)
                        result["breeding_recommendations"] = breeding_rec
                    
                    predictions.append(result)
                except Exception as e:
                    # If prediction fails for this genotype, skip it
                    print(f"Warning: Could not predict for genotype {genotype}: {e}")
                    continue
            
            # Sort and return top_k
            predictions.sort(key=lambda x: x["prediction"], reverse=sort_desc)
            return predictions[:top_k]
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Model prediction failed: {e}")
    else:
        # Fallback to CSV-based prediction
        df = _read_csv_or_404(PRED_PATH)
        if "prediction" not in df.columns:
            raise HTTPException(status_code=400, detail="prediction column not found in qml_predictions.csv")
        df = df.copy()
        df["Genotype"] = df["Genotype"].astype(str)
        df = df.sort_values(by=["prediction"], ascending=not sort_desc).head(top_k)
        
        results = []
        for _, row in df.iterrows():
            result = {
                "Genotype": row["Genotype"],
                "prediction": float(row["prediction"])
            }
            
            # Add breeding recommendations if requested (CSV fallback has limited capability)
            if include_breeding_recommendations:
                # For CSV fallback, provide basic recommendations based on prediction value
                result["breeding_recommendations"] = {
                    "genotype": row["Genotype"],
                    "note": "Limited recommendations available in CSV mode. Use trained model for full recommendations.",
                    "basic_advice": "High prediction values suggest good breeding potential" if row["prediction"] > 0 else "Consider cross-pollination to improve traits"
                }
            
            results.append(result)
        
        return results


@app.get("/predictions/multi")
def predictions_multi(
    top_k: int = Query(50, ge=1, le=1000),
    include_breeding_recommendations: bool = Query(False, description="Include comprehensive breeding advice"),
    environment: Optional[str] = Query("outdoor", description="Growing environment for recommendations"),
    climate_zone: Optional[str] = Query("temperate", description="Climate zone for yield forecasting"),
    space_available: Optional[float] = Query(10.0, description="Available growing space in square meters"),
    experience_level: Optional[str] = Query("intermediate", description="User experience level")
) -> dict:
    if model_loaded and predictor:
        # Use trained model for real-time multi-trait prediction
        try:
            # Load the original data to get all genotypes
            pheno_path = os.path.join(WORKDIR, "Modeltrain", "pheno_GWASpoly.csv")
            pheno = pd.read_csv(pheno_path)
            
            # Get multi-trait predictions for all genotypes using the trained model
            predictions = []
            trait_cols = []
            
            for _, row in pheno.iterrows():
                genotype = str(row['Genotype'])
                try:
                    # Use the predictor to get real-time multi-trait prediction
                    multi_pred = predictor.predict_multi_trait(genotype)
                    if not trait_cols:
                        trait_cols = list(multi_pred.keys())
                    
                    pred_row = {"Genotype": genotype}
                    pred_row.update(multi_pred)
                    
                    # Add comprehensive breeding recommendations if requested
                    if include_breeding_recommendations:
                        growing_conditions = GrowingConditions(
                            environment=Environment(environment),
                            climate_zone=climate_zone,
                            space_available=space_available,
                            experience_level=ExperienceLevel(experience_level),
                            available_time=TimeAvailability.MEDIUM
                        )
                        
                        breeding_rec = _generate_breeding_recommendations(genotype, multi_pred, growing_conditions)
                        pred_row["breeding_recommendations"] = breeding_rec
                    
                    predictions.append(pred_row)
                    
                except Exception as e:
                    # If prediction fails for this genotype, skip it
                    print(f"Warning: Could not predict multi-trait for genotype {genotype}: {e}")
                    continue
            
            # Sort by composite score if available, otherwise by first trait
            if predictions and "composite_score" in predictions[0]:
                predictions.sort(key=lambda x: x.get("composite_score", 0), reverse=True)
            elif predictions and trait_cols:
                predictions.sort(key=lambda x: x.get(trait_cols[0], 0), reverse=True)
            
            return {
                "traits": trait_cols,
                "rows": predictions[:top_k],
                "breeding_recommendations_included": include_breeding_recommendations
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Multi-trait model prediction failed: {e}")
    else:
        # Fallback to CSV-based prediction
        df = _read_csv_or_404(PRED_MT_PATH)
        trait_cols = [c for c in df.columns if c.startswith("pred_")]
        if not trait_cols:
            raise HTTPException(status_code=400, detail="No pred_* columns found in qml_multi_trait_predictions.csv")
        df = df.copy()
        df["Genotype"] = df["Genotype"].astype(str)
        sample = df.head(top_k)
        rows = sample.to_dict(orient="records")
        
        # Add basic breeding recommendations if requested (CSV fallback)
        if include_breeding_recommendations:
            for row in rows:
                row["breeding_recommendations"] = {
                    "genotype": row["Genotype"],
                    "note": "Limited recommendations available in CSV mode. Use trained model for full recommendations.",
                    "basic_advice": "Multi-trait data available for comprehensive breeding analysis"
                }
        
        return {
            "traits": trait_cols,
            "rows": rows,
            "breeding_recommendations_included": include_breeding_recommendations
        }


@app.get("/best_partners")
def best_partners(
    seed: str, 
    top_k: int = Query(50, ge=1, le=1000),
    include_breeding_methods: bool = Query(False, description="Include specific breeding method recommendations"),
    environment: Optional[str] = Query("outdoor", description="Growing environment for method selection"),
    experience_level: Optional[str] = Query("intermediate", description="User experience level")
) -> dict:
    if model_loaded and predictor:
        # Use trained model for real-time prediction
        try:
            # Use the predictor to find best breeding partners
            best_partners_list = predictor.find_best_partners(seed, top_k)
            
            # Add breeding method recommendations if requested
            if include_breeding_methods and breeding_system_loaded:
                try:
                    # Get trait analysis for the seed genotype
                    seed_traits = predictor.predict_multi_trait(seed)
                    seed_analysis = trait_analyzer.analyze_traits(seed, seed_traits)
                    
                    # Add breeding method recommendations for each partner
                    for partner in best_partners_list:
                        partner_genotype = partner.get('parent2') if partner.get('parent1') == seed else partner.get('parent1')
                        if partner_genotype:
                            try:
                                partner_traits = predictor.predict_multi_trait(partner_genotype)
                                
                                # Generate cross-pollination specific advice
                                cross_advice = breeding_recommender.get_cross_pollination_advice(seed, [partner_genotype])
                                partner["breeding_method"] = {
                                    "recommended_technique": "cross_pollination",
                                    "confidence": cross_advice.confidence if cross_advice else 0.7,
                                    "expected_outcome": cross_advice.expected_outcome if cross_advice else "Improved trait combination",
                                    "steps": cross_advice.steps[:3] if cross_advice and cross_advice.steps else ["Collect pollen from donor", "Apply to recipient flowers", "Monitor seed development"]
                                }
                            except Exception as e:
                                partner["breeding_method"] = {"error": f"Could not generate method for {partner_genotype}"}
                except Exception as e:
                    print(f"Warning: Could not add breeding methods: {e}")
            
            return {
                "seed": str(seed),
                "score_column": "predicted_value",
                "model_loaded": True,
                "breeding_methods_included": include_breeding_methods,
                "results": best_partners_list,
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Model prediction failed: {e}")
    else:
        # Fallback to CSV-based prediction
        df = _read_csv_or_404(CROSSES_PATH)
        if not set(["parent1", "parent2"]).issubset(df.columns):
            raise HTTPException(status_code=400, detail="Crosses file missing parent1/parent2 columns")
        # choose score column
        score_col = "probability" if "probability" in df.columns else ("score" if "score" in df.columns else "predicted_value")
        if score_col not in df.columns:
            raise HTTPException(status_code=400, detail="No score/probability/predicted_value column in crosses file")
        seed_s = str(seed)
        df = df.copy()
        df["parent1"] = df["parent1"].astype(str)
        df["parent2"] = df["parent2"].astype(str)
        mask = (df["parent1"] == seed_s) | (df["parent2"] == seed_s)
        df = df.loc[mask]
        df = df.sort_values(by=[score_col], ascending=False).head(top_k)
        results = df.to_dict(orient="records")
        
        # Add basic breeding method info if requested (CSV fallback)
        if include_breeding_methods:
            for result in results:
                result["breeding_method"] = {
                    "recommended_technique": "cross_pollination",
                    "note": "Limited method details available in CSV mode. Use trained model for detailed guidance.",
                    "basic_steps": ["Cross-pollinate with selected partner", "Collect and plant seeds", "Evaluate offspring"]
                }
        
        return {
            "seed": seed_s,
            "score_column": score_col,
            "model_loaded": False,
            "breeding_methods_included": include_breeding_methods,
            "results": results,
        }


@app.get("/best_partners_multi")
def best_partners_multi(
    seed: str, 
    top_k: int = Query(50, ge=1, le=1000),
    include_breeding_methods: bool = Query(False, description="Include specific breeding method recommendations"),
    environment: Optional[str] = Query("outdoor", description="Growing environment for method selection"),
    experience_level: Optional[str] = Query("intermediate", description="User experience level")
) -> dict:
    if model_loaded and predictor:
        # Use trained model for real-time multi-trait prediction
        try:
            # Use the predictor to find best multi-trait breeding partners
            best_partners_list = predictor.find_best_partners(seed, top_k, multi_trait=True)
            
            # Add comprehensive breeding method recommendations if requested
            if include_breeding_methods and breeding_system_loaded:
                try:
                    # Get comprehensive trait analysis for the seed genotype
                    seed_traits = predictor.predict_multi_trait(seed)
                    seed_analysis = trait_analyzer.analyze_traits(seed, seed_traits)
                    
                    # Add detailed breeding method recommendations for each partner
                    for partner in best_partners_list:
                        partner_genotype = partner.get('parent2') if partner.get('parent1') == seed else partner.get('parent1')
                        if partner_genotype:
                            try:
                                partner_traits = predictor.predict_multi_trait(partner_genotype)
                                partner_analysis = trait_analyzer.analyze_traits(partner_genotype, partner_traits)
                                
                                # Generate comprehensive breeding advice
                                growing_conditions = GrowingConditions(
                                    environment=Environment(environment),
                                    climate_zone="temperate",
                                    space_available=10.0,
                                    experience_level=ExperienceLevel(experience_level),
                                    available_time=TimeAvailability.MEDIUM
                                )
                                
                                # Get rule-based recommendations for this cross
                                rule_results = rule_engine.evaluate_rules(seed_analysis)
                                technique_recs = breeding_recommender.recommend_techniques(seed_analysis, rule_results)
                                
                                # Focus on cross-pollination for partner recommendations
                                cross_rec = next((rec for rec in technique_recs if rec.technique.value == "cross_pollination"), None)
                                
                                partner["breeding_method"] = {
                                    "recommended_technique": "cross_pollination",
                                    "confidence": cross_rec.confidence if cross_rec else 0.8,
                                    "reasoning": cross_rec.reasoning if cross_rec else "Multi-trait compatibility analysis",
                                    "success_rate": cross_rec.success_rate if cross_rec else 0.75,
                                    "time_to_results": cross_rec.time_to_results if cross_rec else "3-4 months",
                                    "complementary_traits": list(set(seed_analysis.improvement_areas) & set(partner_analysis.dominant_traits))
                                }
                            except Exception as e:
                                partner["breeding_method"] = {"error": f"Could not generate method for {partner_genotype}"}
                except Exception as e:
                    print(f"Warning: Could not add breeding methods: {e}")
            
            return {
                "seed": str(seed),
                "score_column": "composite_score",
                "model_loaded": True,
                "breeding_methods_included": include_breeding_methods,
                "results": best_partners_list,
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Multi-trait model prediction failed: {e}")
    else:
        # Fallback to CSV-based prediction
        df = _read_csv_or_404(CROSSES_MT_PATH)
        required_cols = {"parent1", "parent2", "composite_score"}
        if not required_cols.issubset(df.columns):
            raise HTTPException(status_code=400, detail="Multi-trait crosses file missing required columns")
        seed_s = str(seed)
        df = df.copy()
        df["parent1"] = df["parent1"].astype(str)
        df["parent2"] = df["parent2"].astype(str)
        mask = (df["parent1"] == seed_s) | (df["parent2"] == seed_s)
        df = df.loc[mask]
        df = df.sort_values(by=["composite_score"], ascending=False).head(top_k)
        results = df.to_dict(orient="records")
        
        # Add comprehensive breeding method info if requested (CSV fallback)
        if include_breeding_methods:
            for result in results:
                result["breeding_method"] = {
                    "recommended_technique": "cross_pollination",
                    "note": "Limited method details available in CSV mode. Use trained model for comprehensive guidance.",
                    "multi_trait_focus": "Cross combines multiple beneficial traits",
                    "basic_steps": ["Analyze trait complementarity", "Cross-pollinate with selected partner", "Evaluate multi-trait offspring"]
                }
        
        return {
            "seed": seed_s,
            "score_column": "composite_score",
            "model_loaded": False,
            "breeding_methods_included": include_breeding_methods,
            "results": results,
        }


@app.post("/breeding_advice")
def breeding_advice(request: BreedingRecommendationRequest, genotype: str = Query(..., description="Target genotype for breeding advice")) -> dict:
    """
    Get comprehensive breeding recommendations for a specific genotype.
    
    Provides detailed breeding technique recommendations, yield forecasts, and user-friendly advice
    based on trait predictions and growing conditions.
    """
    if not breeding_system_loaded:
        raise HTTPException(status_code=503, detail="Breeding recommendation system not available")
    
    try:
        # Get trait predictions for the genotype
        if model_loaded and predictor:
            traits = predictor.predict_multi_trait(genotype)
        else:
            # Fallback to CSV data if available
            df = _read_csv_or_404(PRED_MT_PATH)
            df["Genotype"] = df["Genotype"].astype(str)
            genotype_data = df[df["Genotype"] == genotype]
            if genotype_data.empty:
                raise HTTPException(status_code=404, detail=f"Genotype {genotype} not found")
            
            # Extract trait predictions from CSV
            trait_cols = [c for c in df.columns if c.startswith("pred_")]
            traits = {col.replace("pred_", ""): float(genotype_data.iloc[0][col]) for col in trait_cols}
        
        # Create growing conditions from request
        growing_conditions = GrowingConditions(
            environment=Environment(request.environment),
            climate_zone=request.climate_zone,
            space_available=request.space_available,
            experience_level=ExperienceLevel(request.experience_level),
            available_time=TimeAvailability(request.available_time)
        )
        
        # Generate comprehensive breeding recommendations
        breeding_rec = _generate_breeding_recommendations(genotype, traits, growing_conditions)
        
        if not breeding_rec:
            raise HTTPException(status_code=500, detail="Could not generate breeding recommendations")
        
        return {
            "genotype": genotype,
            "growing_conditions": {
                "environment": request.environment,
                "climate_zone": request.climate_zone,
                "space_available": request.space_available,
                "experience_level": request.experience_level,
                "available_time": request.available_time
            },
            "breeding_advice": breeding_rec,
            "timestamp": "2024-01-01T00:00:00Z"  # Would use actual timestamp in production
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate breeding advice: {str(e)}")


@app.get("/yield_forecast")
def yield_forecast(
    genotype: str = Query(..., description="Target genotype for yield forecasting"),
    environment: str = Query("outdoor", description="Growing environment"),
    climate_zone: str = Query("temperate", description="Climate zone"),
    space_available: float = Query(10.0, description="Available growing space in square meters"),
    baseline_variety: Optional[str] = Query(None, description="Baseline variety for productivity comparison")
) -> dict:
    """
    Get detailed productivity predictions and harvest time estimates.
    
    Provides yield forecasts, productivity gain calculations, and harvest timing
    based on trait predictions and growing conditions.
    """
    if not breeding_system_loaded:
        raise HTTPException(status_code=503, detail="Yield forecasting system not available")
    
    try:
        # Get trait predictions for the genotype
        if model_loaded and predictor:
            traits = predictor.predict_multi_trait(genotype)
        else:
            # Fallback to CSV data
            df = _read_csv_or_404(PRED_MT_PATH)
            df["Genotype"] = df["Genotype"].astype(str)
            genotype_data = df[df["Genotype"] == genotype]
            if genotype_data.empty:
                raise HTTPException(status_code=404, detail=f"Genotype {genotype} not found")
            
            trait_cols = [c for c in df.columns if c.startswith("pred_")]
            traits = {col.replace("pred_", ""): float(genotype_data.iloc[0][col]) for col in trait_cols}
        
        # Analyze traits
        trait_analysis = trait_analyzer.analyze_traits(genotype, traits)
        
        # Create growing conditions
        growing_conditions = GrowingConditions(
            environment=Environment(environment),
            climate_zone=climate_zone,
            space_available=space_available,
            experience_level=ExperienceLevel.INTERMEDIATE,
            available_time=TimeAvailability.MEDIUM
        )
        
        # Generate yield forecast
        forecast = yield_forecaster.forecast_yield(trait_analysis, growing_conditions)
        
        # Get baseline comparison if requested
        baseline_comparison = None
        if baseline_variety:
            try:
                if model_loaded and predictor:
                    baseline_traits = predictor.predict_multi_trait(baseline_variety)
                    baseline_analysis = trait_analyzer.analyze_traits(baseline_variety, baseline_traits)
                    baseline_forecast = yield_forecaster.forecast_yield(baseline_analysis, growing_conditions)
                    
                    baseline_comparison = {
                        "baseline_variety": baseline_variety,
                        "baseline_yield": baseline_forecast.estimated_yield,
                        "yield_difference": forecast.estimated_yield - baseline_forecast.estimated_yield,
                        "productivity_improvement": forecast.productivity_gain_percent
                    }
            except Exception as e:
                baseline_comparison = {"error": f"Could not compare with baseline {baseline_variety}: {str(e)}"}
        
        return {
            "genotype": genotype,
            "growing_conditions": {
                "environment": environment,
                "climate_zone": climate_zone,
                "space_available": space_available
            },
            "yield_forecast": {
                "estimated_yield": forecast.estimated_yield,
                "productivity_gain_percent": forecast.productivity_gain_percent,
                "harvest_time_months": {
                    "min": forecast.harvest_time_months[0],
                    "max": forecast.harvest_time_months[1]
                },
                "confidence_interval": {
                    "lower": forecast.confidence_interval[0],
                    "upper": forecast.confidence_interval[1]
                },
                "assumptions": forecast.assumptions
            },
            "baseline_comparison": baseline_comparison,
            "trait_analysis": {
                "composite_score": trait_analysis.composite_score,
                "breeding_potential": trait_analysis.breeding_potential,
                "dominant_traits": trait_analysis.dominant_traits
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate yield forecast: {str(e)}")


@app.get("/technique_guide")
def technique_guide(
    technique: str = Query(..., description="Breeding technique (cross_pollination, self_pollination, grafting, cloning)"),
    genotype: Optional[str] = Query(None, description="Target genotype for technique-specific guidance"),
    experience_level: str = Query("intermediate", description="User experience level"),
    environment: str = Query("outdoor", description="Growing environment")
) -> dict:
    """
    Get step-by-step breeding instructions for specific techniques.
    
    Provides detailed guidance, resource requirements, timing, and success tips
    for implementing specific breeding techniques.
    """
    if not breeding_system_loaded:
        raise HTTPException(status_code=503, detail="Breeding guidance system not available")
    
    # Validate technique
    valid_techniques = ["cross_pollination", "self_pollination", "grafting", "cloning"]
    if technique not in valid_techniques:
        raise HTTPException(status_code=400, detail=f"Invalid technique. Must be one of: {valid_techniques}")
    
    try:
        # Get technique-specific guidance
        if genotype:
            # Get trait-specific guidance for the genotype
            if model_loaded and predictor:
                traits = predictor.predict_multi_trait(genotype)
                trait_analysis = trait_analyzer.analyze_traits(genotype, traits)
            else:
                # Use generic guidance without specific trait analysis
                trait_analysis = None
        else:
            trait_analysis = None
        
        # Generate technique-specific guidance
        guidance = None
        if technique == "cross_pollination":
            if trait_analysis:
                try:
                    guidance = breeding_recommender.get_cross_pollination_advice(genotype, [])
                except:
                    guidance = None
            
            steps = [
                "Select compatible parent plants with complementary traits",
                "Identify flowers ready for pollination (stigma receptive, anthers mature)",
                "Remove anthers from recipient flower to prevent self-pollination",
                "Collect pollen from donor plant using small brush or cotton swab",
                "Transfer pollen to stigma of recipient flower",
                "Label the cross with parent information and date",
                "Cover pollinated flower with bag to prevent contamination",
                "Monitor seed development over 4-8 weeks",
                "Harvest mature seeds when pods/fruits are fully developed",
                "Plant seeds and evaluate offspring for desired traits"
            ]
            
            resources = [
                "Small paintbrush or cotton swabs",
                "Paper bags or mesh covers",
                "Plant labels and waterproof marker",
                "Hand lens for flower examination",
                "Notebook for record keeping"
            ]
            
            success_tips = [
                "Perform crosses in morning when pollen viability is highest",
                "Keep detailed records of all crosses made",
                "Make multiple crosses to increase success rate",
                "Ensure parent plants are healthy and well-watered"
            ]
            
        elif technique == "self_pollination":
            steps = [
                "Identify plants with desirable stable traits",
                "Select flowers before they open naturally",
                "Cover flower buds with bags before anthers mature",
                "Allow natural self-pollination within the covered flower",
                "Monitor seed development",
                "Harvest seeds when mature",
                "Plant seeds and verify trait stability in offspring"
            ]
            
            resources = [
                "Paper or cloth bags",
                "Plant labels",
                "Twist ties or clips"
            ]
            
            success_tips = [
                "Best for preserving known good trait combinations",
                "Monitor for inbreeding depression over generations",
                "Select healthiest plants for continued self-pollination"
            ]
            
        elif technique == "grafting":
            steps = [
                "Select healthy rootstock with strong root system",
                "Choose scion with desired above-ground traits",
                "Make clean diagonal cuts on both rootstock and scion",
                "Join cut surfaces ensuring cambium layers align",
                "Secure graft union with grafting tape or clips",
                "Apply grafting wax to prevent moisture loss",
                "Keep grafted plant in humid, shaded environment",
                "Monitor for successful union (2-4 weeks)",
                "Gradually acclimate to normal growing conditions",
                "Remove grafting materials once union is established"
            ]
            
            resources = [
                "Sharp grafting knife",
                "Grafting tape or clips",
                "Grafting wax or sealant",
                "Rootstock plants",
                "Humidity chamber or plastic covers"
            ]
            
            success_tips = [
                "Ensure rootstock and scion are compatible species",
                "Make cuts quickly to prevent tissue drying",
                "Maintain high humidity during healing period",
                "Practice technique on non-valuable plants first"
            ]
            
        elif technique == "cloning":
            steps = [
                "Select healthy parent plant with desired traits",
                "Take cuttings from vigorous, disease-free shoots",
                "Make clean cuts just below a node",
                "Remove lower leaves to reduce water loss",
                "Dip cutting in rooting hormone (optional)",
                "Plant in well-draining rooting medium",
                "Maintain high humidity and indirect light",
                "Monitor for root development (1-4 weeks)",
                "Transplant rooted cuttings to individual containers",
                "Gradually acclimate to normal growing conditions"
            ]
            
            resources = [
                "Sharp, clean pruning shears",
                "Rooting hormone (optional)",
                "Rooting medium (perlite, vermiculite, or potting mix)",
                "Humidity dome or plastic bags",
                "Small containers for rooting"
            ]
            
            success_tips = [
                "Take cuttings in early morning when plants are well-hydrated",
                "Use young, actively growing shoots for best results",
                "Maintain consistent moisture without waterlogging",
                "Provide bright, indirect light during rooting"
            ]
        
        # Adjust guidance based on experience level
        if experience_level == "beginner":
            # Simplify steps and add more detailed explanations
            simplified_steps = steps[:5] if len(steps) > 5 else steps
            additional_tips = [
                "Start with easy-to-grow varieties",
                "Consider taking a local gardening class",
                "Join online communities for support and advice"
            ]
            success_tips.extend(additional_tips)
        elif experience_level == "advanced":
            # Add advanced techniques and considerations
            advanced_tips = [
                "Consider environmental factors affecting success rates",
                "Experiment with timing variations for optimal results",
                "Keep detailed records for future reference and improvement"
            ]
            success_tips.extend(advanced_tips)
        
        return {
            "technique": technique,
            "genotype": genotype,
            "experience_level": experience_level,
            "environment": environment,
            "guidance": {
                "overview": f"Step-by-step guide for {technique.replace('_', ' ')} breeding technique",
                "steps": steps,
                "required_resources": resources,
                "success_tips": success_tips,
                "estimated_time": "2-6 months depending on species and technique",
                "difficulty_level": "beginner" if technique in ["self_pollination", "cloning"] else "intermediate"
            },
            "genotype_specific_advice": guidance.__dict__ if guidance else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate technique guide: {str(e)}")


# Entry point for uvicorn workers
def create_app() -> FastAPI:
    return app


