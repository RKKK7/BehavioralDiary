"""
Updated routes.py with ML-based behavioral authentication
Add this code to your existing routes.py file
"""

# Add this import at the top of routes.py
import os
import sys

# Add ML predictor path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ml'))

try:
    from model_predictor import BehavioralAuthenticator
    ML_AVAILABLE = True
    
    # Load the trained model (update this path to your model file)
    MODEL_PATH = '../ml/behavioral_model_YOUR_USERNAME_TIMESTAMP.pkl'
    
    if os.path.exists(MODEL_PATH):
        authenticator = BehavioralAuthenticator(MODEL_PATH)
        print("✅ ML Model loaded successfully!")
    else:
        print("⚠️  ML Model not found. Authentication will use password only.")
        authenticator = None
except ImportError:
    ML_AVAILABLE = False
    authenticator = None
    print("⚠️  ML modules not available. Install required packages.")


# ==================== ML-BASED AUTHENTICATION ROUTE ====================

@api.route('/authenticate-behavior', methods=['POST'])
def authenticate_behavior():
    """
    Authenticate user based on behavioral biometrics
    
    Request body:
    {
        "keystroke_data": "...",  // JSON string
        "mouse_data": "..."       // JSON string (optional)
    }
    """
    if not ML_AVAILABLE or authenticator is None:
        return jsonify({
            'error': 'ML authentication not available',
            'authenticated': True,  # Fallback to password-only auth
            'confidence': 100,
            'method': 'password_only'
        }), 200
    
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        
        keystroke_data = data.get('keystroke_data')
        mouse_data = data.get('mouse_data')
        
        if not keystroke_data:
            return jsonify({'error': 'No keystroke data provided'}), 400
        
        # Get prediction from ML model
        result = authenticator.predict(keystroke_data, mouse_data)
        
        # Log the authentication attempt
        print(f"🔐 Authentication attempt:")
        print(f"   User: {session.get('username')}")
        print(f"   Confidence: {result['confidence']:.1f}%")
        print(f"   Authentic: {result['is_authentic']}")
        
        return jsonify({
            'authenticated': result['is_authentic'],
            'confidence': result['confidence'],
            'decision_score': result['decision_score'],
            'timestamp': result['timestamp'],
            'method': 'behavioral_biometrics'
        }), 200
        
    except Exception as e:
        print(f"Error in behavioral authentication: {e}")
        return jsonify({
            'error': str(e),
            'authenticated': True,  # Fallback
            'confidence': 100,
            'method': 'password_only'
        }), 200


# ==================== ENHANCED LOGIN WITH BEHAVIOR CHECK ====================

@api.route('/login-with-behavior', methods=['POST'])
def login_with_behavior():
    """
    Enhanced login that includes behavioral authentication
    
    Request body:
    {
        "username": "...",
        "password": "...",
        "keystroke_data": "...",  // Captured during password typing
        "mouse_data": "..."       // Optional
    }
    """
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        keystroke_data = data.get('keystroke_data')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # First, validate password
        user = User.find_by_username(username)
        
        if not user or not User.check_password(user, password):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Password correct, set session
        session['user_id'] = str(user['_id'])
        session['username'] = user['username']
        
        # Now check behavioral biometrics (if available)
        if ML_AVAILABLE and authenticator and keystroke_data:
            try:
                behavior_result = authenticator.predict(keystroke_data, data.get('mouse_data'))
                
                return jsonify({
                    'message': 'Login successful',
                    'user': User.to_dict(user),
                    'behavioral_auth': {
                        'confidence': behavior_result['confidence'],
                        'is_authentic': behavior_result['is_authentic'],
                        'warning': not behavior_result['is_authentic']
                    }
                }), 200
            except Exception as e:
                print(f"Behavioral auth failed during login: {e}")
        
        # Fallback: password-only login
        return jsonify({
            'message': 'Login successful',
            'user': User.to_dict(user),
            'behavioral_auth': {
                'confidence': 100,
                'is_authentic': True,
                'method': 'password_only'
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== GET AUTHENTICATION STATUS ====================

@api.route('/auth-status', methods=['GET'])
def get_auth_status():
    """Get current authentication status including ML availability"""
    if 'user_id' not in session:
        return jsonify({
            'authenticated': False,
            'ml_available': ML_AVAILABLE
        }), 200
    
    user = User.find_by_id(session['user_id'])
    if not user:
        return jsonify({
            'authenticated': False,
            'ml_available': ML_AVAILABLE
        }), 200
    
    return jsonify({
        'authenticated': True,
        'user': User.to_dict(user),
        'ml_available': ML_AVAILABLE,
        'model_loaded': authenticator is not None
    }), 200
