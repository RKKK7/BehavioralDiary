from flask import Flask, session
from flask_cors import CORS
from routes import api
import os
from datetime import timedelta

def create_app():
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production-12345'
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
    
    # Initialize CORS
    CORS(app, supports_credentials=True, origins=['http://localhost:3000', 'http://127.0.0.1:3000', 'http://localhost:5500', 'http://127.0.0.1:5500'])
    
    # Register blueprints
    app.register_blueprint(api, url_prefix='/api')
    
    # Make session permanent
    @app.before_request
    def make_session_permanent():
        session.permanent = True
    
    # Test MongoDB connection
    try:
        from models import client
        client.server_info()  # Test connection
        print("✅ MongoDB connection successful!")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        print("Make sure MongoDB is running on localhost:27017")
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("=" * 50)
    print("🚀 Behavioral Diary Backend Server Starting...")
    print("=" * 50)
    print("📍 Server running at: http://localhost:5000")
    print("📊 API endpoints available at: http://localhost:5000/api")
    print("💾 Database: MongoDB (localhost:27017)")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
