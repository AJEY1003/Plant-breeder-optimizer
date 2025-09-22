#!/usr/bin/env python3
"""
Simple QML pipeline - just get the basic models working
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
import joblib
import json

# Set working directory
WORKDIR = r"D:\sprintathon"
os.chdir(WORKDIR)

print("Starting Simple QML Pipeline...")

# 1. Data Loading
print("1. Loading data...")
GENO_PATH = os.path.join(WORKDIR, "Modeltrain", "geno_GWASpoly.csv")
PHENO_PATH = os.path.join(WORKDIR, "Modeltrain", "pheno_GWASpoly.csv")

geno_head = pd.read_csv(GENO_PATH, nrows=5)
pheno = pd.read_csv(PHENO_PATH)
print(f"Loaded: {geno_head.shape} {pheno.shape}")

# 2. Simple merge
print("2. Merging data...")
# Find merge key
common_cols = [c for c in geno_head.columns if c in set(pheno.columns)]
preferred_keys = ["Genotype", "genotype", "Variety", "variety"]
merge_key = None
for key in preferred_keys:
    if key in common_cols:
        merge_key = key
        break

if merge_key is None and len(common_cols) > 0:
    merge_key = common_cols[0]

print(f"Merge key: {merge_key}")

# Wide format - build simple embeddings
geno_id_col = "Genotype" if "Genotype" in pheno.columns else "genotype"
pheno_ids = set(str(v) for v in pheno[geno_id_col].astype(str).unique())
geno_cols = [c for c in geno_head.columns if str(c) in pheno_ids]

# Load full data
geno = pd.read_csv(GENO_PATH)
geno_subset = geno[geno_cols].T
geno_subset.index.name = 'Genotype'
geno_subset = geno_subset.reset_index()
geno_subset['Genotype'] = geno_subset['Genotype'].astype(str)

# Merge
pheno[geno_id_col] = pheno[geno_id_col].astype(str)
merged = pd.merge(pheno, geno_subset, left_on=geno_id_col, right_on='Genotype', how='inner')
print(f"Merged shape: {merged.shape}")

# 3. Simple cleaning
print("3. Cleaning data...")
clean = merged.copy()
clean = clean.dropna(axis=1, how='all')

# Convert to numeric
for c in clean.columns:
    if c != 'Genotype':
        try:
            clean[c] = pd.to_numeric(clean[c], errors='coerce')
        except:
            pass

# Fill missing values
for c in clean.columns:
    if c != 'Genotype' and clean[c].dtype in ['float64', 'int64']:
        clean[c] = clean[c].fillna(clean[c].median())

print(f"Cleaned shape: {clean.shape}")

# 4. Target detection
print("4. Detecting target...")
pheno_cols = [c for c in pheno.columns if c != merge_key]
target_col = None
for c in pheno_cols:
    if c in clean.columns and clean[c].dtype in ['float64', 'int64'] and clean[c].nunique() > 5:
        target_col = c
        break

if target_col is None and pheno_cols:
    target_col = pheno_cols[0]

print(f"Target: {target_col}")

# Determine task type
if target_col and target_col in clean.columns:
    s = clean[target_col]
    if s.nunique() <= 10:
        task_type = "classification"
    else:
        task_type = "regression"
else:
    task_type = "regression"

print(f"Task type: {task_type}")

# 5. Build features
print("5. Building features...")
X = clean.drop(columns=['Genotype', target_col] if target_col in clean.columns else ['Genotype'])
X = X.select_dtypes(include=[np.number])

print(f"Feature shape: {X.shape}")

# 6. PCA preprocessing
print("6. PCA preprocessing...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X.values)

pca = PCA(n_components=min(4, X_scaled.shape[1]), random_state=42)
X_pca = pca.fit_transform(X_scaled)

print(f"PCA shape: {X_pca.shape}")

# 7. Simple model training
print("7. Training model...")
if target_col and target_col in clean.columns:
    y = clean[target_col].values
    if task_type == "classification":
        from sklearn.linear_model import LogisticRegression
        model = LogisticRegression(max_iter=1000, random_state=42)
    else:
        model = Ridge(alpha=1.0, random_state=42)
    
    model.fit(X_pca, y)
    predictions = model.predict(X_pca)
    print(f"Model trained, predictions shape: {predictions.shape}")
else:
    print("No target column found, skipping model training")
    model = None
    predictions = None

# 8. Save everything
print("8. Saving models...")
MODEL_SAVE_DIR = os.path.join(WORKDIR, "Modeltrain", "models")
os.makedirs(MODEL_SAVE_DIR, exist_ok=True)

# Save components
joblib.dump(scaler, os.path.join(MODEL_SAVE_DIR, "scaler.pkl"))
joblib.dump(pca, os.path.join(MODEL_SAVE_DIR, "pca.pkl"))
if model is not None:
    joblib.dump(model, os.path.join(MODEL_SAVE_DIR, "model.pkl"))

# Save config
config = {
    "merge_key": merge_key,
    "target_col": target_col,
    "task_type": task_type,
    "feature_pipeline": "pca",
    "trait_config": []
}

with open(os.path.join(MODEL_SAVE_DIR, "config.json"), "w") as f:
    json.dump(config, f, indent=2)

print(f"Saved to: {MODEL_SAVE_DIR}")
print("Files saved:")
for f in os.listdir(MODEL_SAVE_DIR):
    print(f"  - {f}")

# 9. Save predictions
if predictions is not None:
    print("9. Saving predictions...")
    out = clean[['Genotype']].copy()
    out['prediction'] = predictions
    out.to_csv(os.path.join(WORKDIR, "Modeltrain", "qml_predictions.csv"), index=False)
    print("Predictions saved!")

print("Pipeline completed successfully!")
