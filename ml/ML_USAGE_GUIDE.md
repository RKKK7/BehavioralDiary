# 🤖 Machine Learning Implementation Guide

## 📋 Overview

This guide covers Days 13-16: Training and integrating the ML model for behavioral authentication.

---

## 📦 Step 1: Install ML Dependencies

```bash
cd ml
pip install -r ml_requirements.txt
```

**Packages installed:**
- numpy - Numerical computing
- pandas - Data manipulation
- scikit-learn - Machine learning algorithms
- matplotlib - Visualization
- seaborn - Statistical visualization

---

## 📊 Step 2: Data Preprocessing (Day 13)

### Run the preprocessing script:

```bash
python preprocess_data.py
```

**What it does:**
1. Connects to MongoDB
2. Retrieves all your behavioral sessions
3. Extracts features from keystroke and mouse data
4. Creates feature matrix (14+ samples × ~17 features)
5. Generates visualizations
6. Saves features to CSV file

**Input:** Your username
**Output:** 
- `behavioral_features_USERNAME_TIMESTAMP.csv`
- `feature_visualization_USERNAME_TIMESTAMP.png`

### Features Extracted:

**Keystroke Features:**
- Mean/Std/Median hold time
- Min/Max hold time
- 25th/75th percentile hold time
- Mean/Std/Median interval
- Min/Max interval
- 25th/75th percentile interval
- Typing speed (keys/sec)
- Total keystrokes
- Hold-interval ratio

**Mouse Features (if available):**
- Mean/Std mouse speed
- Max mouse speed
- Mean mouse distance
- Total mouse events

### Expected Output:

```
✅ Found 14 behavioral sessions for user: yourname
✅ Extracted features from 14 sessions
📊 Feature dimensions: 17 features
💾 Features saved to: behavioral_features_yourname_20250104_123456.csv
📊 Visualization saved as: feature_visualization_yourname_20250104_123456.png
```

---

## 🤖 Step 3: Model Training (Day 14-15)

### Run the training script:

```bash
python train_model.py
```

**What it does:**
1. Loads features from CSV
2. Trains One-Class SVM model
3. Evaluates model performance
4. Performs hyperparameter tuning (optional)
5. Visualizes results
6. Saves trained model

**Interactive prompts:**
- Path to CSV file (from Step 2)
- Your username
- Model type (One-Class SVM or Isolation Forest)
- Hyperparameter tuning (yes/no)

### Model Options:

#### Option 1: One-Class SVM (Recommended)
- **Best for:** Learning user-specific patterns
- **How it works:** Learns boundary of "normal" behavior
- **Hyperparameters:**
  - kernel: rbf (default), linear, poly
  - nu: 0.05 to 0.2 (fraction of outliers expected)
  - gamma: scale (default)

#### Option 2: Isolation Forest
- **Best for:** Anomaly detection
- **How it works:** Isolates anomalies using random forests
- **Hyperparameters:**
  - contamination: 0.05 to 0.2
  - n_estimators: 100 (default)

### Expected Output:

```
🤖 Training One-Class SVM...
   Kernel: rbf
   Nu: 0.1
   Gamma: scale

📊 Training Results:
   Inliers: 13/14 (92.9%)
   Outliers: 1/14 (7.1%)
   Mean decision score: 0.0234

📈 MODEL EVALUATION
Accuracy on training data: 92.86%
Decision scores range: [-0.3421, 0.4567]
🎯 Recommended authentication threshold: -0.1234

💾 Model saved to: behavioral_model_yourname_20250104_123456.pkl
📊 Results visualization saved
```

### Understanding the Results:

- **Inliers:** Samples recognized as legitimate user
- **Outliers:** Samples flagged as potential anomalies
- **Decision Score:** Higher = more confident it's you
- **Threshold:** Score below this = potential imposter
- **Accuracy:** % of training samples correctly classified

**Good Results:**
- Accuracy: 80-95%
- Most samples recognized as inliers (85%+)
- Clear decision score separation

**If Accuracy is Low (<70%):**
- Collect more data (write more entries)
- Adjust hyperparameters (lower nu value)
- Check if data quality is good

---

## 🧪 Step 4: Test the Model (Day 16)

### Run the predictor test:

```bash
python model_predictor.py
```

**What it does:**
1. Loads your trained model
2. Tests with sample keystroke data
3. Shows prediction results
4. Demonstrates confidence scoring

**Input:** Path to your trained model (.pkl file)

### Expected Output:

```
✅ Model loaded successfully!
   Type: OneClassSVM
   User: yourname
   Features: 17

📊 Prediction Results:
   User: yourname
   Is Authentic: True
   Confidence: 87.3%
   Decision Score: 0.2456
   Authentication Level: HIGH (green)
```

---

## 🔗 Step 5: Backend Integration (Day 16)

### Update your backend to use the ML model:

1. **Copy model file to backend:**
```bash
cp behavioral_model_yourname_*.pkl ../backend/
```

2. **Update routes.py:**

Open `backend/routes.py` and add the code from `routes_ml_integration.py`:

- Import the BehavioralAuthenticator at the top
- Add the `/authenticate-behavior` endpoint
- Add the `/login-with-behavior` endpoint
- Update MODEL_PATH with your actual model filename

3. **Restart backend server:**
```bash
cd ../backend
python app.py
```

You should see:
```
✅ ML Model loaded successfully!
```

---

## 🎨 Step 6: Frontend Updates (Optional Enhancement)

To show real-time confidence, update `frontend/js/diary.js`:

```javascript
// After saving entry, call authentication endpoint
async function checkBehavioralAuth() {
    const behavioralData = behavioralTracker.getData();
    
    const response = await apiFetch(API_ENDPOINTS.authenticateBehavior, {
        method: 'POST',
        body: JSON.stringify({
            keystroke_data: behavioralData.keystroke_data,
            mouse_data: behavioralData.mouse_data
        })
    });
    
    const result = await response.json();
    
    // Display confidence
    document.getElementById('auth-confidence').textContent = 
        `Authentication Confidence: ${result.confidence.toFixed(1)}%`;
    
    // Color code based on confidence
    if (result.confidence >= 80) {
        // Green - high confidence
    } else if (result.confidence >= 60) {
        // Yellow - medium confidence
    } else {
        // Red - low confidence, potential alert
    }
}
```

---

## 📈 Expected Performance Metrics

### Training Phase:
- **Training Accuracy:** 85-95%
- **Decision Score Range:** -0.5 to 0.5
- **Threshold:** ~-0.1 to 0.1

### Testing Phase (Your typing):
- **Confidence:** 80-95%
- **Is Authentic:** True
- **Decision Score:** Positive (0.1 to 0.5)

### Testing Phase (Imposter):
- **Confidence:** 30-60%
- **Is Authentic:** False
- **Decision Score:** Negative (-0.5 to 0.0)

---

## 🔧 Troubleshooting

### Problem: "No behavioral data found"
**Solution:** 
- Check if you've written 14+ entries
- Verify MongoDB is running
- Check username spelling

### Problem: Low accuracy (<70%)
**Solution:**
- Collect more data (20+ entries)
- Try different hyperparameters (lower nu)
- Ensure typing was natural

### Problem: Model can't differentiate imposters
**Solution:**
- Collect more diverse training data
- Adjust authentication threshold
- Try Isolation Forest instead

### Problem: "Module not found" errors
**Solution:**
```bash
pip install -r ml_requirements.txt
```

### Problem: Model file path error in backend
**Solution:**
- Update MODEL_PATH in routes.py
- Use absolute path or correct relative path
- Verify file exists

---

## 📊 Model Files Explained

### 1. behavioral_model_USERNAME_TIMESTAMP.pkl
**Contains:**
- Trained ML model
- Feature scaler
- Feature names
- Metadata (username, model type, timestamp)

**Size:** ~50-200 KB

**Use:** Load this in backend for predictions

### 2. behavioral_features_USERNAME_TIMESTAMP.csv
**Contains:**
- Extracted features from all sessions
- One row per session
- Columns for each feature

**Use:** Input for model training

### 3. Visualization PNG files
**Contains:**
- Feature distributions
- Decision score plots
- Correlation matrices

**Use:** Documentation and analysis

---

## 🎯 Next Steps After ML Integration

Once ML model is integrated:

1. **Test with your typing:** Write new entry, check confidence
2. **Adversarial testing:** Get friends to try logging in
3. **Collect metrics:** Track detection rates
4. **Create demo video:** Show it catching imposters
5. **Document results:** Write final report

---

## 🏆 Success Criteria

Your ML implementation is successful if:

✅ Model trains with 80%+ accuracy
✅ Your typing shows 80%+ confidence
✅ Imposter typing shows <60% confidence
✅ Backend integration works
✅ Real-time predictions working
✅ Can demonstrate detection in video

---

## 💡 Advanced Enhancements (Optional)

### 1. Adaptive Learning
- Periodically retrain with new data
- Update model as your typing evolves

### 2. Multiple Models
- Train ensemble (SVM + Isolation Forest)
- Combine predictions for better accuracy

### 3. Deep Learning
- Use LSTM for sequence modeling
- Learn temporal patterns in typing

### 4. More Features
- Add digraph analysis (specific key pairs)
- Include time-of-day patterns
- Error correction patterns

---

## 📚 Files Summary

### Generated During ML Phase:
```
ml/
├── preprocess_data.py          ← Step 1: Run this first
├── train_model.py              ← Step 2: Train model
├── model_predictor.py          ← Step 3: Test model
├── ml_requirements.txt         ← Dependencies
├── behavioral_features_*.csv   ← Generated: Features
├── behavioral_model_*.pkl      ← Generated: Trained model
└── *.png                       ← Generated: Visualizations
```

### Backend Integration:
```
backend/
├── routes_ml_integration.py    ← Code to add to routes.py
└── behavioral_model_*.pkl      ← Copy your trained model here
```

---

## 🎊 You're Ready!

With these scripts, you can:
1. ✅ Extract features from your behavioral data
2. ✅ Train a machine learning model
3. ✅ Test model predictions
4. ✅ Integrate with your backend
5. ✅ Perform real-time authentication

**Start with Day 13: Run `python preprocess_data.py`!**

**Questions?** Check the troubleshooting section or ask for help!

---

**Good luck with your ML training! 🚀🤖**
