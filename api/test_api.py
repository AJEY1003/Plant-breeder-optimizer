#!/usr/bin/env python3
"""
Test script to verify the API is working with models
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("🧪 Testing QML Breeding API...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.json()}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Test artifacts endpoint
    try:
        response = requests.get(f"{BASE_URL}/artifacts")
        artifacts = response.json()
        print(f"✅ Artifacts: Model loaded = {artifacts['model_loaded']}")
        print(f"   Model dir: {artifacts['model_dir']}")
    except Exception as e:
        print(f"❌ Artifacts check failed: {e}")
    
    # Test predictions endpoint
    try:
        response = requests.get(f"{BASE_URL}/predictions?top_k=5")
        predictions = response.json()
        print(f"✅ Predictions: Got {len(predictions)} predictions")
        if predictions:
            print(f"   Sample: {predictions[0]}")
    except Exception as e:
        print(f"❌ Predictions failed: {e}")
    
    # Test multi-trait predictions
    try:
        response = requests.get(f"{BASE_URL}/predictions/multi?top_k=3")
        multi_pred = response.json()
        print(f"✅ Multi-trait predictions: Got {len(multi_pred['rows'])} results")
        print(f"   Traits: {multi_pred['traits']}")
    except Exception as e:
        print(f"❌ Multi-trait predictions failed: {e}")
    
    # Test best partners
    try:
        response = requests.get(f"{BASE_URL}/best_partners?seed=143934&top_k=3")
        partners = response.json()
        print(f"✅ Best partners: Got {len(partners['results'])} partners for seed {partners['seed']}")
        print(f"   Model loaded: {partners['model_loaded']}")
    except Exception as e:
        print(f"❌ Best partners failed: {e}")
    
    # Test multi-trait best partners
    try:
        response = requests.get(f"{BASE_URL}/best_partners_multi?seed=143934&top_k=3")
        multi_partners = response.json()
        print(f"✅ Multi-trait best partners: Got {len(multi_partners['results'])} partners")
        print(f"   Model loaded: {multi_partners['model_loaded']}")
    except Exception as e:
        print(f"❌ Multi-trait best partners failed: {e}")
    
    print("\n🎉 API testing completed!")

if __name__ == "__main__":
    test_endpoints()
