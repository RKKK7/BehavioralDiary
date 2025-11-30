# 🚀 ML PHASE QUICK START (Days 13-16)

## ✅ Prerequisites

Before starting:
- [x] 14+ diary entries collected
- [x] MongoDB running with behavioral data
- [x] Backend and frontend working

---

## ⚡ Quick Commands

### Day 13: Data Preprocessing

```bash
cd ml
pip install -r ml_requirements.txt
python preprocess_data.py
```

**Input when prompted:** Your username

**Output:** 
- `behavioral_features_USERNAME_TIMESTAMP.csv`
- `feature_visualization_USERNAME_TIMESTAMP.png`

⏱️ **Time:** 5-10 minutes

---

### Day 14-15: Model Training

```bash
python train_model.py
```

**Input when prompted:**
1. Path to CSV file (from Day 13)
2. Your username
3. Model type: Choose 1 (One-Class SVM)
4. Hyperparameter tuning: Type 'y' or 'n'

**Output:**
- `behavioral_model_USERNAME_TIMESTAMP.pkl`
- `model_results_USERNAME_TIMESTAMP.png`

⏱️ **Time:** 10-15 minutes

---

### Day 16: Test & Integration

```bash
# Test the model
python model_predictor.py
```

**Input:** Path to .pkl model file

**Then integrate with backend:**

1. Copy model to backend:
```bash
cp behavioral_model_*.pkl ../backend/
```

2. Update `backend/routes.py`:
   - Add code from `routes_ml_integration.py`
   - Update MODEL_PATH to your actual filename

3. Restart backend:
```bash
cd ../backend
python app.py
```

Look for: `✅ ML Model loaded successfully!`

⏱️ **Time:** 20-30 minutes

---

## 📊 What to Expect

### Data Preprocessing Output:
```
✅ Found 14 behavioral sessions
✅ Extracted features from 14 sessions
📊 Feature dimensions: 17 features
💾 Features saved to: behavioral_features_username_20250104_123456.csv
```

### Model Training Output:
```
🤖 Training One-Class SVM...
📊 Training Results:
   Inliers: 13/14 (92.9%)
   Accuracy: 92.86%
🎯 Recommended threshold: -0.1234
💾 Model saved to: behavioral_model_username_20250104_123456.pkl
```

### Model Test Output:
```
✅ Model loaded successfully!
📊 Prediction Results:
   Is Authentic: True
   Confidence: 87.3%
   Authentication Level: HIGH (green)
```

---

## 🎯 Success Indicators

Your ML phase is successful if:

✅ **Preprocessing:** 14+ sessions processed, features extracted
✅ **Training:** Accuracy 80%+, model saves successfully
✅ **Testing:** Your typing shows 80%+ confidence
✅ **Integration:** Backend loads model without errors

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| No data found | Check username spelling, verify MongoDB |
| Import errors | Run `pip install -r ml_requirements.txt` |
| Low accuracy | Collect more data, adjust hyperparameters |
| Model path error | Update MODEL_PATH in routes.py |

---

## 📁 Files Created

After ML phase, you'll have:

```
ml/
├── behavioral_features_*.csv   ← Your feature data
├── behavioral_model_*.pkl      ← Trained model (IMPORTANT!)
├── feature_visualization_*.png ← Feature plots
├── model_results_*.png         ← Training results
```

**Keep the .pkl file - you need it for testing!**

---

## ⏭️ Next Steps

After ML integration:

1. **Test authentication** - Write new entry, check confidence
2. **Adversarial testing** - Get friends to try logging in
3. **Document results** - Take screenshots, record metrics
4. **Create demo** - Show it catching imposters!

---

## 📚 Need More Details?

See `ML_USAGE_GUIDE.md` for complete documentation.

---

**Ready? Start with Day 13:**

```bash
cd ml
python preprocess_data.py
```

**Good luck! 🚀**
