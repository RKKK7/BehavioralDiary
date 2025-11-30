"""
Model Predictor for Real-time Behavioral Authentication
Loads trained model and makes predictions on live data
"""

import pickle
import json
import numpy as np
from datetime import datetime


class BehavioralAuthenticator:
    """Real-time behavioral authentication using trained model"""
    
    def __init__(self, model_path):
        """Load trained model from file"""
        print(f"📂 Loading model from: {model_path}")
        
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.username = model_data['username']
        self.model_type = model_data['model_type']
        
        print(f"✅ Model loaded successfully!")
        print(f"   Type: {self.model_type}")
        print(f"   User: {self.username}")
        print(f"   Features: {len(self.feature_names)}")
    
    def extract_features_from_json(self, keystroke_data_json, mouse_data_json=None):
        """
        Extract features from raw behavioral data (same as preprocessing)
        """
        features = {}
        
        # Extract keystroke features
        if keystroke_data_json:
            try:
                keystrokes = json.loads(keystroke_data_json) if isinstance(keystroke_data_json, str) else keystroke_data_json
                
                if len(keystrokes) >= 10:
                    hold_times = []
                    intervals = []
                    
                    for event in keystrokes:
                        if event.get('holdTime') is not None and event['holdTime'] > 0:
                            hold_times.append(event['holdTime'])
                        if event.get('interval') is not None and event['interval'] > 0:
                            intervals.append(event['interval'])
                    
                    if hold_times and intervals:
                        features.update({
                            'mean_hold_time': np.mean(hold_times),
                            'std_hold_time': np.std(hold_times),
                            'median_hold_time': np.median(hold_times),
                            'min_hold_time': np.min(hold_times),
                            'max_hold_time': np.max(hold_times),
                            'q25_hold_time': np.percentile(hold_times, 25),
                            'q75_hold_time': np.percentile(hold_times, 75),
                            'mean_interval': np.mean(intervals),
                            'std_interval': np.std(intervals),
                            'median_interval': np.median(intervals),
                            'min_interval': np.min(intervals),
                            'max_interval': np.max(intervals),
                            'q25_interval': np.percentile(intervals, 25),
                            'q75_interval': np.percentile(intervals, 75),
                            'typing_speed': len(keystrokes) / (sum(hold_times) + sum(intervals)) * 1000,
                            'total_keystrokes': len(keystrokes),
                            'hold_interval_ratio': np.mean(hold_times) / np.mean(intervals) if np.mean(intervals) > 0 else 0,
                        })
            except Exception as e:
                print(f"Error extracting keystroke features: {e}")
        
        # Extract mouse features (optional)
        if mouse_data_json:
            try:
                mouse_events = json.loads(mouse_data_json) if isinstance(mouse_data_json, str) else mouse_data_json
                
                if len(mouse_events) >= 10:
                    speeds = []
                    distances = []
                    
                    for i in range(1, len(mouse_events)):
                        prev = mouse_events[i-1]
                        curr = mouse_events[i]
                        
                        dx = curr.get('x', 0) - prev.get('x', 0)
                        dy = curr.get('y', 0) - prev.get('y', 0)
                        dt = curr.get('timestamp', 0) - prev.get('timestamp', 0)
                        
                        distance = np.sqrt(dx**2 + dy**2)
                        distances.append(distance)
                        
                        if dt > 0:
                            speed = distance / dt
                            speeds.append(speed)
                    
                    if speeds:
                        features.update({
                            'mean_mouse_speed': np.mean(speeds),
                            'std_mouse_speed': np.std(speeds),
                            'max_mouse_speed': np.max(speeds),
                            'mean_mouse_distance': np.mean(distances),
                            'total_mouse_events': len(mouse_events),
                        })
            except Exception as e:
                print(f"Error extracting mouse features: {e}")
        
        return features
    
    def predict(self, keystroke_data, mouse_data=None):
        """
        Predict if the behavioral data is from the legitimate user
        
        Returns:
            dict: {
                'is_authentic': bool,
                'confidence': float (0-100),
                'decision_score': float,
                'timestamp': str
            }
        """
        # Extract features
        features_dict = self.extract_features_from_json(keystroke_data, mouse_data)
        
        if not features_dict:
            return {
                'is_authentic': False,
                'confidence': 0,
                'decision_score': 0,
                'error': 'Insufficient data for prediction',
                'timestamp': datetime.now().isoformat()
            }
        
        # Create feature vector in correct order
        feature_vector = []
        for feature_name in self.feature_names:
            feature_vector.append(features_dict.get(feature_name, 0))
        
        feature_array = np.array(feature_vector).reshape(1, -1)
        
        # Scale features
        feature_scaled = self.scaler.transform(feature_array)
        
        # Predict
        prediction = self.model.predict(feature_scaled)[0]
        decision_score = self.model.decision_function(feature_scaled)[0]
        
        # Convert to confidence percentage
        confidence = self._score_to_confidence(decision_score)
        
        # Determine if authentic
        is_authentic = prediction == 1 and confidence >= 50
        
        result = {
            'is_authentic': bool(is_authentic),
            'confidence': float(confidence),
            'decision_score': float(decision_score),
            'timestamp': datetime.now().isoformat(),
            'user': self.username
        }
        
        return result
    
    def _score_to_confidence(self, score):
        """Convert decision score to confidence percentage (0-100)"""
        # Map decision score to 0-100% confidence
        # Adjust these parameters based on your model's score range
        
        if score > 0:
            # Positive scores indicate inlier (legitimate user)
            confidence = min(50 + score * 100, 100)
        else:
            # Negative scores indicate outlier (potential imposter)
            confidence = max(50 + score * 100, 0)
        
        return confidence
    
    def get_authentication_level(self, confidence):
        """Get authentication level based on confidence"""
        if confidence >= 80:
            return "HIGH", "green"
        elif confidence >= 60:
            return "MEDIUM", "yellow"
        else:
            return "LOW", "red"


def test_predictor():
    """Test the predictor with sample data"""
    print("="*60)
    print("🧪 TESTING BEHAVIORAL AUTHENTICATOR")
    print("="*60)
    
    # Load model
    model_path = input("\nEnter path to your trained model (.pkl file): ").strip()
    
    authenticator = BehavioralAuthenticator(model_path)
    
    # Test with sample keystroke data
    sample_keystroke_data = json.dumps([
        {'key': 'a', 'holdTime': 85, 'interval': 120, 'timestamp': 1000},
        {'key': 'b', 'holdTime': 90, 'interval': 110, 'timestamp': 1210},
        {'key': 'c', 'holdTime': 88, 'interval': 115, 'timestamp': 1415},
        {'key': 'd', 'holdTime': 92, 'interval': 125, 'timestamp': 1632},
        {'key': 'e', 'holdTime': 87, 'interval': 118, 'timestamp': 1875},
        {'key': 'f', 'holdTime': 89, 'interval': 112, 'timestamp': 2076},
        {'key': 'g', 'holdTime': 91, 'interval': 122, 'timestamp': 2299},
        {'key': 'h', 'holdTime': 86, 'interval': 117, 'timestamp': 2538},
        {'key': 'i', 'holdTime': 93, 'interval': 119, 'timestamp': 2774},
        {'key': 'j', 'holdTime': 88, 'interval': 121, 'timestamp': 3014},
    ])
    
    print("\n🔍 Testing with sample keystroke data...")
    
    result = authenticator.predict(sample_keystroke_data)
    
    print("\n📊 Prediction Results:")
    print(f"   User: {result['user']}")
    print(f"   Is Authentic: {result['is_authentic']}")
    print(f"   Confidence: {result['confidence']:.1f}%")
    print(f"   Decision Score: {result['decision_score']:.4f}")
    
    level, color = authenticator.get_authentication_level(result['confidence'])
    print(f"   Authentication Level: {level} ({color})")
    
    print("\n" + "="*60)
    print("✅ PREDICTOR TEST COMPLETE!")
    print("="*60)


if __name__ == "__main__":
    test_predictor()
