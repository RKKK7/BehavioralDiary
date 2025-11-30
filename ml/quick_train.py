"""
Quick Script to Train and Save Model
This is a simplified version that ensures the .pkl file is saved
"""

import numpy as np
import pandas as pd
import pickle
from datetime import datetime
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

print("="*60)
print("🚀 QUICK MODEL TRAINING - ISOLATION FOREST")
print("="*60)

# Load data
csv_file = "behavioral_features_S RAVI KUMAR_20251124_195959.csv"
print(f"\n📂 Loading: {csv_file}")

df = pd.read_csv(csv_file)
feature_df = df.drop(columns=['session_id'], errors='ignore')
X = feature_df.values
feature_names = feature_df.columns.tolist()

print(f"✅ Loaded {len(X)} samples with {len(feature_names)} features")

# Scale features
print("\n📊 Scaling features...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train model
print("\n🌲 Training Isolation Forest...")
model = IsolationForest(
    contamination=0.1,
    n_estimators=100,
    random_state=42
)
model.fit(X_scaled)

# Evaluate
predictions = model.predict(X_scaled)
decision_scores = model.decision_function(X_scaled)

inliers = np.sum(predictions == 1)
outliers = np.sum(predictions == -1)
accuracy = inliers / len(predictions) * 100

print(f"\n📊 Results:")
print(f"   Inliers: {inliers}/{len(X)} ({accuracy:.1f}%)")
print(f"   Outliers: {outliers}/{len(X)}")
print(f"   Mean Score: {np.mean(decision_scores):.4f}")

# Save model
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
model_filename = f'behavioral_model_S_RAVI_KUMAR_{timestamp}.pkl'

model_data = {
    'model': model,
    'scaler': scaler,
    'feature_names': feature_names,
    'username': 'S RAVI KUMAR',
    'model_type': 'IsolationForest',
    'timestamp': timestamp,
    'accuracy': accuracy
}

print(f"\n💾 Saving model to: {model_filename}")

with open(model_filename, 'wb') as f:
    pickle.dump(model_data, f)

print(f"✅ Model saved successfully!")

# Verify file exists
import os
if os.path.exists(model_filename):
    file_size = os.path.getsize(model_filename)
    print(f"✅ File verified: {file_size} bytes")
    print(f"\n📁 Full path: {os.path.abspath(model_filename)}")
else:
    print("❌ ERROR: File not created!")

print("\n" + "="*60)
print("✅ COMPLETE!")
print("="*60)
print(f"\nYour model file: {model_filename}")
print(f"Accuracy: {accuracy:.1f}%")
print("\nNext step: Run 'python model_predictor.py'")
print("="*60)
