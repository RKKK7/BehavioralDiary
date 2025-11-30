"""
Machine Learning Model Training for Behavioral Authentication
Trains One-Class SVM to recognize legitimate user patterns
"""

import numpy as np
import pandas as pd
import pickle
import json
from datetime import datetime
from sklearn.svm import OneClassSVM
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
import matplotlib.pyplot as plt
import seaborn as sns


class BehavioralAuthModel:
    """Train and evaluate behavioral authentication model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.username = None
        self.model_type = None
    
    def load_features(self, csv_file):
        """Load preprocessed features from CSV"""
        print(f"📂 Loading features from: {csv_file}")
        
        df = pd.read_csv(csv_file)
        
        # Remove non-feature columns
        feature_df = df.drop(columns=['session_id'], errors='ignore')
        
        self.feature_names = feature_df.columns.tolist()
        
        print(f"✅ Loaded {len(df)} samples with {len(self.feature_names)} features")
        
        return feature_df.values, df
    
    def train_one_class_svm(self, X, kernel='rbf', nu=0.1, gamma='scale'):
        """
        Train One-Class SVM model
        
        Parameters:
        - kernel: 'rbf', 'linear', 'poly', 'sigmoid'
        - nu: Upper bound on fraction of outliers (0.05 to 0.5)
        - gamma: Kernel coefficient
        """
        print(f"\n🤖 Training One-Class SVM...")
        print(f"   Kernel: {kernel}")
        print(f"   Nu: {nu}")
        print(f"   Gamma: {gamma}")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        model = OneClassSVM(kernel=kernel, nu=nu, gamma=gamma)
        model.fit(X_scaled)
        
        self.model = model
        self.model_type = 'OneClassSVM'
        
        # Evaluate on training data
        predictions = model.predict(X_scaled)
        decision_scores = model.decision_function(X_scaled)
        
        # Count inliers (1) and outliers (-1)
        inliers = np.sum(predictions == 1)
        outliers = np.sum(predictions == -1)
        
        print(f"\n📊 Training Results:")
        print(f"   Inliers: {inliers}/{len(X)} ({inliers/len(X)*100:.1f}%)")
        print(f"   Outliers: {outliers}/{len(X)} ({outliers/len(X)*100:.1f}%)")
        print(f"   Mean decision score: {np.mean(decision_scores):.4f}")
        
        return model, predictions, decision_scores
    
    def train_isolation_forest(self, X, contamination=0.1, n_estimators=100):
        """
        Train Isolation Forest model
        
        Parameters:
        - contamination: Expected proportion of outliers (0.05 to 0.5)
        - n_estimators: Number of trees
        """
        print(f"\n🌲 Training Isolation Forest...")
        print(f"   Contamination: {contamination}")
        print(f"   N_estimators: {n_estimators}")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        model = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            random_state=42
        )
        model.fit(X_scaled)
        
        self.model = model
        self.model_type = 'IsolationForest'
        
        # Evaluate on training data
        predictions = model.predict(X_scaled)
        decision_scores = model.decision_function(X_scaled)
        
        # Count inliers (1) and outliers (-1)
        inliers = np.sum(predictions == 1)
        outliers = np.sum(predictions == -1)
        
        print(f"\n📊 Training Results:")
        print(f"   Inliers: {inliers}/{len(X)} ({inliers/len(X)*100:.1f}%)")
        print(f"   Outliers: {outliers}/{len(X)} ({outliers/len(X)*100:.1f}%)")
        print(f"   Mean anomaly score: {np.mean(decision_scores):.4f}")
        
        return model, predictions, decision_scores
    
    def evaluate_model(self, X, predictions, decision_scores):
        """Evaluate model performance"""
        print("\n" + "="*60)
        print("📈 MODEL EVALUATION")
        print("="*60)
        
        # Scale features for evaluation
        X_scaled = self.scaler.transform(X)
        
        # Calculate statistics
        accuracy = np.sum(predictions == 1) / len(predictions) * 100
        
        print(f"\nAccuracy on training data: {accuracy:.2f}%")
        print(f"Decision scores range: [{np.min(decision_scores):.4f}, {np.max(decision_scores):.4f}]")
        print(f"Mean decision score: {np.mean(decision_scores):.4f}")
        print(f"Std decision score: {np.std(decision_scores):.4f}")
        
        # Determine threshold for authentication
        threshold = np.percentile(decision_scores, 10)  # 10th percentile
        print(f"\n🎯 Recommended authentication threshold: {threshold:.4f}")
        print(f"   (Scores below this = potential imposter)")
        
        return {
            'accuracy': accuracy,
            'threshold': threshold,
            'mean_score': np.mean(decision_scores),
            'std_score': np.std(decision_scores),
            'min_score': np.min(decision_scores),
            'max_score': np.max(decision_scores)
        }
    
    def visualize_results(self, decision_scores, username):
        """Visualize model results"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle(f'Model Results for {username}', fontsize=16, fontweight='bold')
        
        # 1. Decision score distribution
        ax1 = axes[0]
        ax1.hist(decision_scores, bins=20, color='steelblue', edgecolor='black', alpha=0.7)
        ax1.axvline(np.mean(decision_scores), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {np.mean(decision_scores):.3f}')
        threshold = np.percentile(decision_scores, 10)
        ax1.axvline(threshold, color='orange', linestyle='--', 
                   linewidth=2, label=f'Threshold (10%): {threshold:.3f}')
        ax1.set_xlabel('Decision Score')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Distribution of Decision Scores')
        ax1.legend()
        ax1.grid(alpha=0.3)
        
        # 2. Decision scores over sessions
        ax2 = axes[1]
        session_nums = range(1, len(decision_scores) + 1)
        colors = ['green' if score >= threshold else 'red' for score in decision_scores]
        ax2.scatter(session_nums, decision_scores, c=colors, s=100, alpha=0.6)
        ax2.axhline(threshold, color='orange', linestyle='--', linewidth=2, label='Threshold')
        ax2.set_xlabel('Session Number')
        ax2.set_ylabel('Decision Score')
        ax2.set_title('Decision Scores Across Sessions')
        ax2.legend()
        ax2.grid(alpha=0.3)
        
        plt.tight_layout()
        
        # Save figure
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'model_results_{username}_{timestamp}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"\n📊 Results visualization saved as: {filename}")
        
        plt.show()
        
        return filename
    
    def save_model(self, username):
        """Save trained model and scaler"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_filename = f'behavioral_model_{username}_{timestamp}.pkl'
        
        # Save model, scaler, and metadata
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'username': username,
            'model_type': self.model_type,
            'timestamp': timestamp
        }
        
        with open(model_filename, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"\n💾 Model saved to: {model_filename}")
        return model_filename
    
    def test_authentication(self, new_data):
        """Test authentication with new behavioral data"""
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        # Scale the new data
        new_data_scaled = self.scaler.transform(new_data.reshape(1, -1))
        
        # Predict
        prediction = self.model.predict(new_data_scaled)[0]
        decision_score = self.model.decision_function(new_data_scaled)[0]
        
        # Convert to confidence (0-100%)
        # Higher decision score = more confident it's the legitimate user
        confidence = self._score_to_confidence(decision_score)
        
        is_authentic = prediction == 1
        
        return {
            'is_authentic': is_authentic,
            'confidence': confidence,
            'decision_score': decision_score
        }
    
    def _score_to_confidence(self, score):
        """Convert decision score to confidence percentage"""
        # This is a simple mapping - can be improved
        # Positive scores = high confidence, negative = low confidence
        
        if score > 0:
            confidence = min(50 + score * 50, 100)  # Map positive scores to 50-100%
        else:
            confidence = max(50 + score * 50, 0)    # Map negative scores to 0-50%
        
        return confidence


def hyperparameter_tuning(X):
    """Find best hyperparameters for One-Class SVM"""
    print("\n🔧 Hyperparameter Tuning...")
    print("-"*60)
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Test different nu values
    nu_values = [0.05, 0.1, 0.15, 0.2]
    kernel_types = ['rbf', 'linear', 'poly']
    
    best_score = -np.inf
    best_params = {}
    
    results = []
    
    for kernel in kernel_types:
        for nu in nu_values:
            try:
                model = OneClassSVM(kernel=kernel, nu=nu, gamma='scale')
                model.fit(X_scaled)
                
                predictions = model.predict(X_scaled)
                decision_scores = model.decision_function(X_scaled)
                
                # Score based on mean decision score (higher is better)
                score = np.mean(decision_scores)
                inlier_rate = np.sum(predictions == 1) / len(predictions)
                
                results.append({
                    'kernel': kernel,
                    'nu': nu,
                    'score': score,
                    'inlier_rate': inlier_rate
                })
                
                print(f"Kernel: {kernel:6s} | Nu: {nu:.2f} | Score: {score:7.4f} | Inliers: {inlier_rate*100:.1f}%")
                
                if score > best_score:
                    best_score = score
                    best_params = {'kernel': kernel, 'nu': nu}
            
            except Exception as e:
                print(f"Failed with kernel={kernel}, nu={nu}: {e}")
    
    print("\n" + "="*60)
    print(f"🏆 Best Parameters: {best_params}")
    print(f"   Best Score: {best_score:.4f}")
    print("="*60)
    
    return best_params


def main():
    """Main function to run model training"""
    print("="*60)
    print("🤖 BEHAVIORAL AUTHENTICATION - MODEL TRAINING")
    print("="*60)
    
    # Get CSV filename
    csv_file = input("\nEnter the path to your features CSV file: ").strip()
    username = input("Enter your username: ").strip()
    
    # Initialize model trainer
    trainer = BehavioralAuthModel()
    trainer.username = username
    
    # Load features
    X, df = trainer.load_features(csv_file)
    
    print(f"\n📊 Training data shape: {X.shape}")
    print(f"   Samples: {X.shape[0]}")
    print(f"   Features: {X.shape[1]}")
    
    # Ask user for model type
    print("\n🤖 Select Model Type:")
    print("   1. One-Class SVM (Recommended)")
    print("   2. Isolation Forest")
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == '1':
        # Ask if user wants hyperparameter tuning
        tune = input("\n🔧 Perform hyperparameter tuning? (y/n): ").strip().lower()
        
        if tune == 'y':
            best_params = hyperparameter_tuning(X)
            model, predictions, decision_scores = trainer.train_one_class_svm(
                X, kernel=best_params['kernel'], nu=best_params['nu']
            )
        else:
            # Use default parameters
            model, predictions, decision_scores = trainer.train_one_class_svm(X)
    
    else:
        # Isolation Forest
        model, predictions, decision_scores = trainer.train_isolation_forest(X)
    
    # Evaluate model
    metrics = trainer.evaluate_model(X, predictions, decision_scores)
    
    # Visualize results
    viz_file = trainer.visualize_results(decision_scores, username)
    
    # Save model
    model_file = trainer.save_model(username)
    
    # Test on a sample
    print("\n" + "="*60)
    print("🧪 TESTING AUTHENTICATION")
    print("="*60)
    
    # Test with first sample from training data
    sample = X[0]
    result = trainer.test_authentication(sample)
    
    print(f"\nTest Sample (from training data):")
    print(f"   Is Authentic: {result['is_authentic']}")
    print(f"   Confidence: {result['confidence']:.1f}%")
    print(f"   Decision Score: {result['decision_score']:.4f}")
    
    print("\n" + "="*60)
    print("✅ MODEL TRAINING COMPLETE!")
    print("="*60)
    print(f"📁 Model file: {model_file}")
    print(f"📊 Visualization: {viz_file}")
    print(f"🎯 Model Type: {trainer.model_type}")
    print(f"📈 Training Accuracy: {metrics['accuracy']:.2f}%")
    print(f"🔒 Authentication Threshold: {metrics['threshold']:.4f}")
    print("="*60)
    
    print("\n💡 Next Steps:")
    print("   1. Integrate model with backend (see integrate_model.py)")
    print("   2. Test with real-time typing")
    print("   3. Conduct adversarial testing with friends!")


if __name__ == "__main__":
    main()
