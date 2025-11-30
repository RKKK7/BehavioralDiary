from flask import Blueprint, request, jsonify, session
from models import User, DiaryEntry, BehavioralData
from behavioral_tracker import BehavioralProcessor
import uuid
from datetime import datetime
import os
import sys

# ML Model Integration
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ml'))

try:
    from model_predictor import BehavioralAuthenticator
    MODEL_PATH = 'behavioral_model_S_RAVI_KUMAR_20251124_204219.pkl'
    
    if os.path.exists(MODEL_PATH):
        authenticator = BehavioralAuthenticator(MODEL_PATH)
        print("✅ ML Model loaded successfully!")
    else:
        print(f"⚠️  Model file not found: {MODEL_PATH}")
        authenticator = None
except Exception as e:
    print(f"⚠️  ML authentication not available: {e}")
    authenticator = None

api = Blueprint('api', __name__)

# ==================== AUTHENTICATION ROUTES ====================

@api.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        if User.find_by_username(data['username']):
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.find_by_email(data['email']):
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create new user
        user = User.create(
            username=data['username'],
            email=data['email'],
            password=data['password']
        )
        
        # Set session
        session['user_id'] = str(user['_id'])
        session['username'] = user['username']
        
        return jsonify({
            'message': 'User registered successfully',
            'user': User.to_dict(user)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Missing username or password'}), 400
        
        # Find user
        user = User.find_by_username(data['username'])
        
        if not user or not User.check_password(user, data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Set session
        session['user_id'] = str(user['_id'])
        session['username'] = user['username']
        
        return jsonify({
            'message': 'Login successful',
            'user': User.to_dict(user)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200


@api.route('/check-auth', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        user = User.find_by_id(session['user_id'])
        if user:
            return jsonify({
                'authenticated': True,
                'user': User.to_dict(user)
            }), 200
    
    return jsonify({'authenticated': False}), 200


# ==================== DIARY ENTRY ROUTES ====================

@api.route('/entries', methods=['GET'])
def get_entries():
    """Get all diary entries for logged-in user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        entries = DiaryEntry.find_by_user(session['user_id'])
        return jsonify({
            'entries': [DiaryEntry.to_dict(entry) for entry in entries]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/entries', methods=['POST'])
def create_entry():
    """Create a new diary entry"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('title') or not data.get('content'):
            return jsonify({'error': 'Missing title or content'}), 400
        
        # Create new entry
        entry = DiaryEntry.create(
            user_id=session['user_id'],
            title=data['title'],
            content=data['content']
        )
        
        return jsonify({
            'message': 'Entry created successfully',
            'entry': DiaryEntry.to_dict(entry)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/entries/<entry_id>', methods=['GET'])
def get_entry(entry_id):
    """Get a specific diary entry"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        entry = DiaryEntry.find_by_id(entry_id, session['user_id'])
        
        if not entry:
            return jsonify({'error': 'Entry not found'}), 404
        
        return jsonify({'entry': DiaryEntry.to_dict(entry)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/entries/<entry_id>', methods=['DELETE'])
def delete_entry(entry_id):
    """Delete a diary entry"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        success = DiaryEntry.delete(entry_id, session['user_id'])
        
        if not success:
            return jsonify({'error': 'Entry not found'}), 404
        
        return jsonify({'message': 'Entry deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== BEHAVIORAL DATA ROUTES ====================

@api.route('/behavioral-data', methods=['POST'])
def save_behavioral_data():
    """Save behavioral data captured during diary writing"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        
        # Validate that we have some behavioral data
        if not data.get('keystroke_data') and not data.get('mouse_data'):
            return jsonify({'error': 'No behavioral data provided'}), 400
        
        # Create behavioral data record
        behavioral_data = BehavioralData.create(
            user_id=session['user_id'],
            session_id=data.get('session_id', str(uuid.uuid4())),
            keystroke_data=data.get('keystroke_data'),
            mouse_data=data.get('mouse_data'),
            entry_id=data.get('entry_id'),
            session_duration=data.get('session_duration')
        )
        
        return jsonify({
            'message': 'Behavioral data saved successfully',
            'data_id': str(behavioral_data['_id'])
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api.route('/behavioral-data/stats', methods=['GET'])
def get_behavioral_stats():
    """Get statistics about collected behavioral data"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get all behavioral data for user
        data_records = BehavioralData.find_by_user(session['user_id'])
        
        total_sessions = len(data_records)
        total_keystrokes = 0
        
        for record in data_records:
            if record.get('keystroke_data'):
                import json
                try:
                    keystrokes = json.loads(record['keystroke_data'])
                    total_keystrokes += len(keystrokes)
                except:
                    pass
        
        return jsonify({
            'total_sessions': total_sessions,
            'total_keystrokes': total_keystrokes,
            'data_sufficient': total_sessions >= 14  # 14 entries over 7 days (2 per day)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== ML AUTHENTICATION ROUTES ====================

@api.route('/authenticate-behavior', methods=['POST'])
def authenticate_behavior():
    """Authenticate based on behavioral biometrics"""
    if authenticator is None:
        return jsonify({
            'error': 'ML authentication not available',
            'authenticated': True,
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
            'authenticated': True,
            'confidence': 100,
            'method': 'password_only'
        }), 200


# ==================== UTILITY ROUTES ====================

@api.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Server is running'}), 200