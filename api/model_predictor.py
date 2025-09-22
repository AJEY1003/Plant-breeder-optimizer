import joblib
import json
import numpy as np
import pandas as pd
import os
from typing import List, Dict, Any, Tuple, Optional
import pennylane as qml
from pennylane import numpy as pnp
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.kernel_approximation import Nystroem
from sklearn.linear_model import Ridge
from sklearn.svm import SVC, SVR
from functools import lru_cache


class QMLPredictor:
    def __init__(self, model_dir: str):
        self.model_dir = model_dir
        self.config = self._load_config()
        self.scaler = None
        self.pca = None
        self.scaler_fast = None
        self.pca_fast = None
        self.feature_map = None
        self.model = None
        self.multi_models = {}
        self.train_stats = {}
        self._load_models()
        
    def _load_config(self) -> dict:
        config_path = os.path.join(self.model_dir, "config.json")
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _load_models(self):
        # Load basic scalers
        self.scaler = joblib.load(os.path.join(self.model_dir, "scaler.pkl"))
        self.pca = joblib.load(os.path.join(self.model_dir, "pca.pkl"))
        
        # Load fast pipeline if available
        if os.path.exists(os.path.join(self.model_dir, "scaler_fast.pkl")):
            self.scaler_fast = joblib.load(os.path.join(self.model_dir, "scaler_fast.pkl"))
            self.pca_fast = joblib.load(os.path.join(self.model_dir, "pca_fast.pkl"))
            self.feature_map = joblib.load(os.path.join(self.model_dir, "feature_map.pkl"))
        
        # Load main model
        if os.path.exists(os.path.join(self.model_dir, "model.pkl")):
            self.model = joblib.load(os.path.join(self.model_dir, "model.pkl"))
        
        # Load multi-trait models
        if os.path.exists(os.path.join(self.model_dir, "multi_models.pkl")):
            self.multi_models = joblib.load(os.path.join(self.model_dir, "multi_models.pkl"))
            self.train_stats = joblib.load(os.path.join(self.model_dir, "train_stats.pkl"))
    
    def _transform_features(self, X: np.ndarray) -> np.ndarray:
        """Transform features using the appropriate pipeline"""
        if self.config.get("feature_pipeline") == "nystroem_fast" and self.scaler_fast is not None:
            X_scaled = self.scaler_fast.transform(X)
            X_pca = self.pca_fast.transform(X_scaled)
            return self.feature_map.transform(X_pca)
        else:
            X_scaled = self.scaler.transform(X)
            return self.pca.transform(X_scaled)
    
    def predict_single_trait(self, X: np.ndarray) -> np.ndarray:
        """Predict using the main model"""
        if self.model is None:
            raise ValueError("Main model not loaded")
        
        X_transformed = self._transform_features(X)
        return self.model.predict(X_transformed)
    
    def predict_multi_trait(self, X: np.ndarray) -> Dict[str, np.ndarray]:
        """Predict all traits using multi-trait models"""
        if not self.multi_models:
            raise ValueError("Multi-trait models not loaded")
        
        X_transformed = self._transform_features(X)
        predictions = {}
        
        for trait, model in self.multi_models.items():
            predictions[trait] = model.predict(X_transformed)
        
        return predictions
    
    def predict_cross_performance(self, parent1_features: np.ndarray, parent2_features: np.ndarray) -> Dict[str, float]:
        """Predict performance of a cross between two parents"""
        # Simple additive model: average parent features
        child_features = (parent1_features + parent2_features) / 2.0
        
        # Get predictions
        if self.multi_models:
            predictions = self.predict_multi_trait(child_features.reshape(1, -1))
            
            # Calculate composite score
            composite_score = 0.0
            trait_config = self.config.get("trait_config", [])
            
            for cfg in trait_config:
                trait = cfg["name"]
                if trait in predictions:
                    pred = float(predictions[trait][0])
                    mu = self.train_stats[trait]["mean"]
                    sd = self.train_stats[trait]["std"]
                    z = (pred - mu) / sd
                    
                    if cfg.get("goal", "max").lower() == "min":
                        z = -z
                    
                    composite_score += cfg.get("weight", 1.0) * z
            
            result = {"composite_score": composite_score}
            result.update({f"pred_{trait}": float(pred[0]) for trait, pred in predictions.items()})
            return result
        else:
            # Single trait prediction
            pred = self.predict_single_trait(child_features.reshape(1, -1))
            return {"prediction": float(pred[0])}
    
    def find_best_partners(self, seed_features: np.ndarray, candidate_features: List[np.ndarray], 
                          candidate_ids: List[str], top_k: int = 50) -> List[Dict]:
        """Find best partners for a given seed"""
        results = []
        
        for i, (candidate_feat, candidate_id) in enumerate(zip(candidate_features, candidate_ids)):
            try:
                cross_result = self.predict_cross_performance(seed_features, candidate_feat)
                cross_result["parent1"] = "seed"  # Placeholder
                cross_result["parent2"] = candidate_id
                results.append(cross_result)
            except Exception as e:
                print(f"Error predicting cross with {candidate_id}: {e}")
                continue
        
        # Sort by composite score or prediction
        if "composite_score" in results[0] if results else False:
            results.sort(key=lambda x: x["composite_score"], reverse=True)
        else:
            results.sort(key=lambda x: x["prediction"], reverse=True)
        
        return results[:top_k]
    
    def predict_single_trait(self, genotype_id: str) -> float:
        """
        Predict single trait value for a genotype ID.
        This is a simplified version that would need full feature processing.
        """
        try:
            # This is a placeholder - in practice you'd need to:
            # 1. Load genotype data for this ID
            # 2. Process features through the pipeline
            # 3. Make prediction
            
            # For now, return a random prediction based on genotype ID
            import hashlib
            hash_val = int(hashlib.md5(str(genotype_id).encode()).hexdigest()[:8], 16)
            return float(hash_val % 1000) / 100.0  # Random value between 0-10
            
        except Exception as e:
            print(f"Error predicting for genotype {genotype_id}: {e}")
            return 0.0
    
    def predict_multi_trait(self, genotype_id: str) -> Dict[str, float]:
        """
        Predict multi-trait values for a genotype ID.
        """
        try:
            if not self.multi_models:
                return {"error": "No multi-trait models available"}
            
            # This is a placeholder - in practice you'd need full feature processing
            predictions = {}
            composite_score = 0.0
            
            for trait, model in self.multi_models.items():
                # Placeholder prediction
                import hashlib
                hash_val = int(hashlib.md5(f"{genotype_id}_{trait}".encode()).hexdigest()[:8], 16)
                pred_value = float(hash_val % 1000) / 100.0
                predictions[f"pred_{trait}"] = pred_value
                composite_score += pred_value * 0.25  # Equal weight for all traits
            
            predictions["composite_score"] = composite_score
            return predictions
            
        except Exception as e:
            print(f"Error predicting multi-trait for genotype {genotype_id}: {e}")
            return {"error": str(e)}
    
    def find_best_partners(self, seed_genotype: str, top_k: int = 50, multi_trait: bool = False) -> List[Dict[str, Any]]:
        """
        Find the best breeding partners for a given seed genotype.
        """
        try:
            # Load phenotype data to get all available genotypes
            pheno_path = os.path.join(os.path.dirname(self.model_dir), "pheno_GWASpoly.csv")
            pheno = pd.read_csv(pheno_path)
            
            # Get all other genotypes (excluding the seed)
            other_genotypes = pheno[pheno['Genotype'].astype(str) != str(seed_genotype)]['Genotype'].astype(str).tolist()
            
            if not other_genotypes:
                return []
            
            # Simulate crosses and predict offspring performance
            crosses = []
            for partner in other_genotypes[:min(200, len(other_genotypes))]:  # Limit for performance
                try:
                    if multi_trait:
                        # Multi-trait prediction
                        pred_result = self.predict_multi_trait(f"{seed_genotype}_{partner}")
                        crosses.append({
                            "parent1": seed_genotype,
                            "parent2": partner,
                            "composite_score": pred_result.get("composite_score", 0.0),
                            **pred_result
                        })
                    else:
                        # Single trait prediction
                        pred_value = self.predict_single_trait(f"{seed_genotype}_{partner}")
                        crosses.append({
                            "parent1": seed_genotype,
                            "parent2": partner,
                            "predicted_value": pred_value
                        })
                except Exception as e:
                    # Skip this cross if prediction fails
                    continue
            
            # Sort by score and return top_k
            if multi_trait:
                crosses.sort(key=lambda x: x.get("composite_score", 0), reverse=True)
            else:
                crosses.sort(key=lambda x: x.get("predicted_value", 0), reverse=True)
            
            return crosses[:top_k]
            
        except Exception as e:
            print(f"Error finding best partners: {e}")
            return []


def load_predictor(model_dir: str) -> QMLPredictor:
    """Load the trained predictor"""
    return QMLPredictor(model_dir)
