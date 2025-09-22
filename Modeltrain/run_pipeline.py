#!/usr/bin/env python3
"""
Complete QML pipeline execution script
This runs the entire machine learning pipeline and saves all models properly.
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.decomposition import PCA
from sklearn.kernel_approximation import Nystroem
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, mean_squared_error, r2_score
import pennylane as qml
from pennylane import numpy as pnp
import joblib
import json
from functools import lru_cache

# Set working directory
WORKDIR = r"D:\sprintathon"
os.chdir(WORKDIR)

print("Starting QML Pipeline...")

# 1. Data Loading and Merging
print("1. Loading and merging data...")
GENO_PATH = os.path.join(WORKDIR, "Modeltrain", "geno_GWASpoly.csv")
PHENO_PATH = os.path.join(WORKDIR, "Modeltrain", "pheno_GWASpoly.csv")

geno_head = pd.read_csv(GENO_PATH, nrows=5)
pheno = pd.read_csv(PHENO_PATH)
print(f"Loaded (preview): {geno_head.shape} {pheno.shape}")

# Find merge key
common_cols = [c for c in geno_head.columns if c in set(pheno.columns)]
preferred_keys = [
    "Variety", "variety", "Genotype", "genotype", "Line", "line",
    "ID", "id", "Name", "name", "Accession", "accession"
]
merge_key = None
for key in preferred_keys:
    if key in common_cols:
        merge_key = key
        break
if merge_key is None and len(common_cols) > 0:
    merge_key = common_cols[0]

if merge_key is not None:
    # Direct merge
    geno = pd.read_csv(GENO_PATH)
    geno = geno.drop_duplicates(subset=[merge_key])
    pheno = pheno.drop_duplicates(subset=[merge_key])
    merged = pd.merge(pheno, geno, on=merge_key, how="inner")
    print(f"Merged shape (direct): {merged.shape}")
else:
    # Wide genotype format - build embeddings
    print("No direct key. Building genotype embeddings from wide genotype matrix...")
    geno_cols = list(geno_head.columns)
    geno_id_col = None
    for k in ["Genotype", "genotype", "Variety", "variety", "ID", "id"]:
        if k in pheno.columns:
            geno_id_col = k
            break
    if geno_id_col is None:
        raise ValueError("Could not find genotype identifier column in phenotype file.")

    pheno_ids = set(str(v) for v in pheno[geno_id_col].astype(str).unique())
    geno_cols = [c for c in geno_cols if str(c) in pheno_ids]
    
    # Load full genotype data and transpose
    geno = pd.read_csv(GENO_PATH)
    geno_subset = geno[geno_cols].T
    geno_subset.index.name = 'Genotype'
    geno_subset = geno_subset.reset_index()
    geno_subset['Genotype'] = geno_subset['Genotype'].astype(str)
    
    # Merge with phenotype
    pheno[geno_id_col] = pheno[geno_id_col].astype(str)
    merged = pd.merge(pheno, geno_subset, left_on=geno_id_col, right_on='Genotype', how='inner')
    print(f"Merged shape (with genotype embeddings): {merged.shape}")

# 2. Data Cleaning
print("2. Cleaning data...")
clean = merged.copy()
clean = clean.dropna(axis=1, how='all')

# Convert non-numeric columns
non_numeric_cols = [c for c in clean.columns if not np.issubdtype(clean[c].dropna().infer_objects().dtype, np.number)]
for c in non_numeric_cols:
    try:
        clean[c] = pd.to_numeric(clean[c], errors='ignore')
    except Exception:
        pass

# Keep identifier merge key separately
encoded = clean.drop(columns=[merge_key]) if merge_key in clean.columns else clean.copy()

# Handle missing values
for c in encoded.columns:
    if np.issubdtype(encoded[c].dropna().infer_objects().dtype, np.number):
        if encoded[c].isna().any():
            encoded[c] = encoded[c].fillna(encoded[c].median())
    else:
        if encoded[c].isna().any():
            encoded[c] = encoded[c].fillna(encoded[c].mode().iloc[0])

# One-hot encode categoricals
categorical_cols = [c for c in encoded.columns if not np.issubdtype(encoded[c].dtype, np.number)]
if categorical_cols:
    ohe = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
    ohe_arr = ohe.fit_transform(encoded[categorical_cols])
    ohe_cols = [f"{col}__{cat}" for col, cats in zip(categorical_cols, ohe.categories_) for cat in cats]
    encoded = pd.concat([
        encoded.drop(columns=categorical_cols).reset_index(drop=True),
        pd.DataFrame(ohe_arr, columns=ohe_cols)
    ], axis=1)

# Restore identifier
if merge_key in clean.columns:
    encoded.insert(0, merge_key, clean[merge_key].values)

print(f"Cleaned shape: {encoded.shape}")

# 3. Target Detection
print("3. Detecting target column...")
pheno_cols = [c for c in pheno.columns if c != merge_key]
exclude_keywords = {"id", "name", "variety", "genotype", "line", "accession"}
pheno_candidate_cols = [c for c in pheno_cols if all(k not in c.lower() for k in exclude_keywords)]

target_col = None
for c in pheno_candidate_cols:
    s = merged[c]
    if np.issubdtype(s.dropna().infer_objects().dtype, np.number) and s.nunique(dropna=True) > 5:
        target_col = c
        break

if target_col is None and pheno_candidate_cols:
    target_col = pheno_candidate_cols[0]

if target_col is None:
    raise ValueError("Could not infer a target column from phenotype data.")

# Determine task type
s = merged[target_col]
if np.issubdtype(s.dropna().infer_objects().dtype, np.number):
    if s.nunique() <= 10:
        task_type = "classification"
        y = pd.qcut(s.rank(method="first"), q=min(4, max(2, s.nunique())), labels=False)
    else:
        task_type = "regression"
        y = s.astype(float)
else:
    task_type = "classification"
    y = s.astype(str)

print(f"Target column: {target_col} | Task: {task_type}")

# Build feature matrix
X = encoded.copy()
if merge_key in X.columns:
    X = X.drop(columns=[merge_key])
if target_col in X.columns:
    X = X.drop(columns=[target_col])

feature_cols = [c for c in X.columns if np.issubdtype(X[c].dtype, np.number)]
X = X[feature_cols]

print(f"Feature matrix shape: {X.shape}")

# 4. PCA Preprocessing
print("4. Applying PCA preprocessing...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X.values)

n_components = min(4, X_scaled.shape[1])
if n_components < 2:
    n_components = min(2, X_scaled.shape[1])

pca = PCA(n_components=n_components, random_state=42)
X_pca = pca.fit_transform(X_scaled)

print(f"Qubit features shape: {X_pca.shape}")

# 5. Fast Quantum Model Training
print("5. Training fast quantum model...")
# Prepare labels
if task_type == "classification":
    if not np.issubdtype(pd.Series(y).dtype, np.number):
        y_labels, y_uniques = pd.factorize(y)
    else:
        y_labels = y.astype(int).values
        y_uniques = np.unique(y_labels)
else:
    y_labels = y.values.astype(float)
    y_uniques = None

# Fast pipeline: 2-qubit + Nystroem approximation
scaler_fast = StandardScaler()
X_scaled_fast = scaler_fast.fit_transform(X.values)
pca_fast = PCA(n_components=min(2, X_scaled_fast.shape[1]), random_state=42)
X_pca_fast = pca_fast.fit_transform(X_scaled_fast)
num_qubits_fast = X_pca_fast.shape[1]

# Quantum kernel circuit
try:
    dev_fast = qml.device("lightning.qubit", wires=num_qubits_fast, shots=None)
except Exception:
    dev_fast = qml.device("default.qubit", wires=num_qubits_fast, shots=None)

@qml.qnode(dev_fast)
def kernel_circuit_fast(x1, x2):
    for i in range(num_qubits_fast):
        qml.Hadamard(wires=i)
    for i in range(num_qubits_fast):
        qml.RY(x1[i], wires=i)
    if num_qubits_fast >= 2:
        for i in range(num_qubits_fast - 1):
            qml.CNOT(wires=[i, i+1])
    qml.adjoint(qml.RY)(x2[0], wires=0)
    if num_qubits_fast > 1:
        qml.adjoint(qml.RY)(x2[1], wires=1)
    return qml.probs(wires=range(num_qubits_fast))

@lru_cache(maxsize=200000)
def _kpair_fast(a_bytes, b_bytes):
    a = pnp.frombuffer(a_bytes, dtype=float)
    b = pnp.frombuffer(b_bytes, dtype=float)
    probs = kernel_circuit_fast(a, b)
    return float(probs[0])

def quantum_kernel_callable(A, B):
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    G = np.zeros((A.shape[0], B.shape[0]))
    for i, a in enumerate(A):
        ab = a.astype(float).tobytes()
        for j, b in enumerate(B):
            G[i, j] = _kpair_fast(ab, b.astype(float).tobytes())
    return G

# Nystroem approximation
n_components = 100
n_landmarks = 30

try:
    feature_map = Nystroem(kernel=quantum_kernel_callable, n_components=n_components, 
                          random_state=42, n_landmarks=n_landmarks)
    # Fit on small sample, transform full data
    landmark_idx = np.random.choice(len(X_pca_fast), size=min(n_landmarks, len(X_pca_fast)), replace=False)
    feature_map.fit(X_pca_fast[landmark_idx])
    Z = feature_map.transform(X_pca_fast)
    print("Quantum Nystroem kernel applied successfully")
except Exception as e:
    print(f"Quantum Nystroem failed, falling back to classical RBF: {e}")
    from sklearn.kernel_approximation import RBFSampler
    feature_map = RBFSampler(n_components=n_components, random_state=42)
    Z = feature_map.fit_transform(X_pca_fast)

# Train model
if task_type == "classification":
    clf = LogisticRegression(max_iter=2000, solver='saga', n_jobs=-1)
    clf.fit(Z, y_labels)
    full_preds = clf.predict(Z)
    model = clf
else:
    reg = Ridge(alpha=1.0)
    reg.fit(Z, y_labels)
    full_preds = reg.predict(Z)
    model = reg

print("Fast model training completed")

# 6. Multi-trait Configuration
print("6. Setting up multi-trait configuration...")
TRAIT_CONFIG = [
    {"name": "length", "weight": 1.0, "goal": "max"},
    {"name": "max_width", "weight": 0.8, "goal": "max"},
    {"name": "root_fill", "weight": 0.6, "goal": "max"},
    {"name": "length_width_ratio", "weight": 0.4, "goal": "max"}
]

# Multi-trait models
multi_models = {}
train_stats = {}

for trait in [cfg["name"] for cfg in TRAIT_CONFIG]:
    if trait in merged.columns:
        trait_y = merged[trait].astype(float).values
        trait_scaler = StandardScaler()
        trait_X_scaled = trait_scaler.fit_transform(X.values)
        trait_pca = PCA(n_components=min(2, trait_X_scaled.shape[1]), random_state=42)
        trait_X_pca = trait_pca.fit_transform(trait_X_scaled)
        
        try:
            trait_feature_map = Nystroem(kernel=quantum_kernel_callable, n_components=n_components, 
                                       random_state=42, n_landmarks=n_landmarks)
            trait_feature_map.fit(trait_X_pca[landmark_idx])
            trait_Z = trait_feature_map.transform(trait_X_pca)
        except Exception:
            trait_feature_map = RBFSampler(n_components=n_components, random_state=42)
            trait_Z = trait_feature_map.fit_transform(trait_X_pca)
        
        trait_model = Ridge(alpha=1.0)
        trait_model.fit(trait_Z, trait_y)
        
        multi_models[trait] = trait_model
        train_stats[trait] = {
            "mean": float(np.mean(trait_y)),
            "std": float(np.std(trait_y))
        }

print(f"Trained {len(multi_models)} multi-trait models")

# 7. Save All Models
print("7. Saving all models...")
MODEL_SAVE_DIR = os.path.join(WORKDIR, "Modeltrain", "models")
os.makedirs(MODEL_SAVE_DIR, exist_ok=True)

# Save scalers and transformers
joblib.dump(scaler, os.path.join(MODEL_SAVE_DIR, "scaler.pkl"))
joblib.dump(pca, os.path.join(MODEL_SAVE_DIR, "pca.pkl"))
joblib.dump(scaler_fast, os.path.join(MODEL_SAVE_DIR, "scaler_fast.pkl"))
joblib.dump(pca_fast, os.path.join(MODEL_SAVE_DIR, "pca_fast.pkl"))
joblib.dump(feature_map, os.path.join(MODEL_SAVE_DIR, "feature_map.pkl"))

# Save models
joblib.dump(model, os.path.join(MODEL_SAVE_DIR, "model.pkl"))
joblib.dump(multi_models, os.path.join(MODEL_SAVE_DIR, "multi_models.pkl"))
joblib.dump(train_stats, os.path.join(MODEL_SAVE_DIR, "train_stats.pkl"))

# Save configuration
config = {
    "merge_key": merge_key,
    "target_col": target_col,
    "task_type": task_type,
    "feature_pipeline": "pca",
    "trait_config": TRAIT_CONFIG
}

with open(os.path.join(MODEL_SAVE_DIR, "config.json"), "w") as f:
    json.dump(config, f, indent=2)

print(f"Saved all models and config to: {MODEL_SAVE_DIR}")
print("Files saved:")
for f in os.listdir(MODEL_SAVE_DIR):
    print(f"  - {f}")

# 8. Generate Predictions
print("8. Generating predictions...")
out = encoded[[merge_key]].copy()
out["prediction"] = full_preds

if task_type == "classification" and y_uniques is not None and len(y_uniques) > 0:
    try:
        out["prediction"] = out["prediction"].astype(int)
        out["prediction_label"] = [y_uniques[i] if 0 <= i < len(y_uniques) else i for i in out["prediction"].values]
    except Exception:
        pass

OUTPUT_PRED_PATH = os.path.join(WORKDIR, "Modeltrain", "qml_predictions.csv")
out.to_csv(OUTPUT_PRED_PATH, index=False)
print(f"Saved predictions to: {OUTPUT_PRED_PATH}")

print("Pipeline completed successfully!")
