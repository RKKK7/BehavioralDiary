from pymongo import MongoClient
from datetime import datetime
import bcrypt
from bson import ObjectId

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['behavioral_diary']

# Collections
users_collection = db['users']
entries_collection = db['diary_entries']
behavioral_data_collection = db['behavioral_data']

# Create indexes for better performance
users_collection.create_index('username', unique=True)
users_collection.create_index('email', unique=True)
entries_collection.create_index('user_id')
behavioral_data_collection.create_index('user_id')


class User:
    """User model for authentication"""
    
    @staticmethod
    def create(username, email, password):
        """Create a new user"""
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_data = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'created_at': datetime.utcnow()
        }
        
        result = users_collection.insert_one(user_data)
        user_data['_id'] = result.inserted_id
        return user_data
    
    @staticmethod
    def find_by_username(username):
        """Find user by username"""
        return users_collection.find_one({'username': username})
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        return users_collection.find_one({'email': email})
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        return users_collection.find_one({'_id': user_id})
    
    @staticmethod
    def check_password(user, password):
        """Check if password matches"""
        return bcrypt.checkpw(password.encode('utf-8'), user['password_hash'])
    
    @staticmethod
    def to_dict(user):
        """Convert user to dictionary"""
        return {
            'id': str(user['_id']),
            'username': user['username'],
            'email': user['email'],
            'created_at': user['created_at'].isoformat()
        }


class DiaryEntry:
    """Diary entry model"""
    
    @staticmethod
    def create(user_id, title, content):
        """Create a new diary entry"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        entry_data = {
            'user_id': user_id,
            'title': title,
            'content': content,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = entries_collection.insert_one(entry_data)
        entry_data['_id'] = result.inserted_id
        return entry_data
    
    @staticmethod
    def find_by_user(user_id):
        """Find all entries for a user"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        entries = list(entries_collection.find({'user_id': user_id}).sort('created_at', -1))
        return entries
    
    @staticmethod
    def find_by_id(entry_id, user_id):
        """Find entry by ID and user ID"""
        if isinstance(entry_id, str):
            entry_id = ObjectId(entry_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return entries_collection.find_one({'_id': entry_id, 'user_id': user_id})
    
    @staticmethod
    def delete(entry_id, user_id):
        """Delete an entry"""
        if isinstance(entry_id, str):
            entry_id = ObjectId(entry_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        result = entries_collection.delete_one({'_id': entry_id, 'user_id': user_id})
        return result.deleted_count > 0
    
    @staticmethod
    def to_dict(entry):
        """Convert entry to dictionary"""
        return {
            'id': str(entry['_id']),
            'user_id': str(entry['user_id']),
            'title': entry['title'],
            'content': entry['content'],
            'created_at': entry['created_at'].isoformat(),
            'updated_at': entry['updated_at'].isoformat()
        }


class BehavioralData:
    """Store behavioral biometric data"""
    
    @staticmethod
    def create(user_id, session_id, keystroke_data, mouse_data, entry_id=None, session_duration=None):
        """Create behavioral data record"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if entry_id and isinstance(entry_id, str):
            entry_id = ObjectId(entry_id)
        
        behavioral_data = {
            'user_id': user_id,
            'session_id': session_id,
            'keystroke_data': keystroke_data,
            'mouse_data': mouse_data,
            'entry_id': entry_id,
            'timestamp': datetime.utcnow(),
            'session_duration': session_duration
        }
        
        result = behavioral_data_collection.insert_one(behavioral_data)
        behavioral_data['_id'] = result.inserted_id
        return behavioral_data
    
    @staticmethod
    def find_by_user(user_id):
        """Find all behavioral data for a user"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        data = list(behavioral_data_collection.find({'user_id': user_id}))
        return data
    
    @staticmethod
    def count_by_user(user_id):
        """Count behavioral data records for a user"""
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        return behavioral_data_collection.count_documents({'user_id': user_id})
    
    @staticmethod
    def to_dict(data):
        """Convert behavioral data to dictionary"""
        return {
            'id': str(data['_id']),
            'user_id': str(data['user_id']),
            'session_id': data['session_id'],
            'keystroke_data': data['keystroke_data'],
            'mouse_data': data['mouse_data'],
            'entry_id': str(data['entry_id']) if data.get('entry_id') else None,
            'timestamp': data['timestamp'].isoformat(),
            'session_duration': data['session_duration']
        }

