"""
Data Preprocessing for Behavioral Biometrics
Extracts features from keystroke and mouse data stored in MongoDB
"""

import json
import numpy as np
import pandas as pd
from pymongo import MongoClient
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

class BehavioralDataProcessor:
    """Process behavioral data and extract features"""
    
    def __init__(self, db_name='behavioral_diary'):
        """Initialize MongoDB connection"""
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client[db_name]
        self.behavioral_data = self.db['behavioral_data']
        self.users = self.db['users']
    
    def get_user_behavioral_data(self, username):
        """Get all behavioral data for a specific user"""
        # Find user by username
        user = self.users.find_one({'username': username})
        if not user:
            raise ValueError(f"User {username} not found")
        
        user_id = user['_id']
        
        # Get all behavioral data for this user
        data = list(self.behavioral_data.find({'user_id': user_id}))
        
        print(f"✅ Found {len(data)} behavioral sessions for user: {username}")
        return data
    
    def extract_keystroke_features(self, keystroke_data_json):
        """Extract features from keystroke data"""
        if not keystroke_data_json:
            return None
        
        try:
            keystrokes = json.loads(keystroke_data_json)
            
            if len(keystrokes) < 10:  # Need minimum data
                return None
            
            # Extract timing features
            hold_times = []
            intervals = []
            
            for event in keystrokes:
                if event.get('holdTime') is not None and event['holdTime'] > 0:
                    hold_times.append(event['holdTime'])
                if event.get('interval') is not None and event['interval'] > 0:
                    intervals.append(event['interval'])
            
            if not hold_times or not intervals:
                return None
            
            # Calculate statistical features
            features = {
                # Hold time features
                'mean_hold_time': np.mean(hold_times),
                'std_hold_time': np.std(hold_times),
                'median_hold_time': np.median(hold_times),
                'min_hold_time': np.min(hold_times),
                'max_hold_time': np.max(hold_times),
                'q25_hold_time': np.percentile(hold_times, 25),
                'q75_hold_time': np.percentile(hold_times, 75),
                
                # Interval features
                'mean_interval': np.mean(intervals),
                'std_interval': np.std(intervals),
                'median_interval': np.median(intervals),
                'min_interval': np.min(intervals),
                'max_interval': np.max(intervals),
                'q25_interval': np.percentile(intervals, 25),
                'q75_interval': np.percentile(intervals, 25),
                
                # Derived features
                'typing_speed': len(keystrokes) / (sum(hold_times) + sum(intervals)) * 1000,  # keys per second
                'total_keystrokes': len(keystrokes),
                'hold_interval_ratio': np.mean(hold_times) / np.mean(intervals) if np.mean(intervals) > 0 else 0,
            }
            
            return features
            
        except Exception as e:
            print(f"Error extracting keystroke features: {e}")
            return None
    
    def extract_mouse_features(self, mouse_data_json):
        """Extract features from mouse movement data"""
        if not mouse_data_json:
            return None
        
        try:
            mouse_events = json.loads(mouse_data_json)
            
            if len(mouse_events) < 10:
                return None
            
            # Calculate movement speeds and distances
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
            
            if not speeds:
                return None
            
            features = {
                'mean_mouse_speed': np.mean(speeds),
                'std_mouse_speed': np.std(speeds),
                'max_mouse_speed': np.max(speeds),
                'mean_mouse_distance': np.mean(distances),
                'total_mouse_events': len(mouse_events),
            }
            
            return features
            
        except Exception as e:
            print(f"Error extracting mouse features: {e}")
            return None
    
    def process_all_sessions(self, username):
        """Process all behavioral sessions and create feature matrix"""
        behavioral_data = self.get_user_behavioral_data(username)
        
        all_features = []
        session_ids = []
        
        for session in behavioral_data:
            # Extract keystroke features
            keystroke_features = self.extract_keystroke_features(
                session.get('keystroke_data')
            )
            
            # Extract mouse features (optional)
            mouse_features = self.extract_mouse_features(
                session.get('mouse_data')
            )
            
            if keystroke_features:
                # Combine features
                combined_features = keystroke_features.copy()
                if mouse_features:
                    combined_features.update(mouse_features)
                
                all_features.append(combined_features)
                session_ids.append(session.get('session_id'))
        
        # Create DataFrame
        df = pd.DataFrame(all_features)
        df['session_id'] = session_ids
        
        print(f"\n✅ Extracted features from {len(df)} sessions")
        print(f"📊 Feature dimensions: {df.shape[1] - 1} features")  # -1 for session_id
        
        return df
    
    def visualize_features(self, df, username):
        """Visualize extracted features"""
        # Remove session_id for visualization
        feature_df = df.drop(columns=['session_id'], errors='ignore')
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(f'Behavioral Features for {username}', fontsize=16, fontweight='bold')
        
        # 1. Hold time distribution
        ax1 = axes[0, 0]
        ax1.hist(feature_df['mean_hold_time'], bins=15, color='skyblue', edgecolor='black')
        ax1.set_xlabel('Mean Hold Time (ms)')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Distribution of Mean Hold Times')
        ax1.grid(alpha=0.3)
        
        # 2. Interval distribution
        ax2 = axes[0, 1]
        ax2.hist(feature_df['mean_interval'], bins=15, color='lightcoral', edgecolor='black')
        ax2.set_xlabel('Mean Interval (ms)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Distribution of Mean Intervals')
        ax2.grid(alpha=0.3)
        
        # 3. Typing speed over sessions
        ax3 = axes[1, 0]
        ax3.plot(range(len(feature_df)), feature_df['typing_speed'], 
                marker='o', linestyle='-', color='green', linewidth=2)
        ax3.set_xlabel('Session Number')
        ax3.set_ylabel('Typing Speed (keys/sec)')
        ax3.set_title('Typing Speed Across Sessions')
        ax3.grid(alpha=0.3)
        
        # 4. Feature correlation heatmap (top features)
        ax4 = axes[1, 1]
        key_features = ['mean_hold_time', 'std_hold_time', 'mean_interval', 
                       'std_interval', 'typing_speed', 'total_keystrokes']
        corr_features = [f for f in key_features if f in feature_df.columns]
        corr_matrix = feature_df[corr_features].corr()
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   ax=ax4, cbar_kws={'label': 'Correlation'})
        ax4.set_title('Feature Correlation Matrix')
        
        plt.tight_layout()
        
        # Save figure
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'feature_visualization_{username}_{timestamp}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"\n📊 Visualization saved as: {filename}")
        
        plt.show()
        
        return filename
    
    def save_features(self, df, username):
        """Save extracted features to CSV"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'behavioral_features_{username}_{timestamp}.csv'
        df.to_csv(filename, index=False)
        print(f"\n💾 Features saved to: {filename}")
        return filename
    
    def get_feature_statistics(self, df):
        """Get statistical summary of features"""
        feature_df = df.drop(columns=['session_id'], errors='ignore')
        
        print("\n" + "="*60)
        print("📊 FEATURE STATISTICS")
        print("="*60)
        
        stats = feature_df.describe()
        print(stats)
        
        print("\n" + "="*60)
        print("📈 KEY INSIGHTS")
        print("="*60)
        
        print(f"Average Typing Speed: {feature_df['typing_speed'].mean():.2f} keys/sec")
        print(f"Average Hold Time: {feature_df['mean_hold_time'].mean():.2f} ms")
        print(f"Average Interval: {feature_df['mean_interval'].mean():.2f} ms")
        print(f"Typing Consistency (std): {feature_df['typing_speed'].std():.2f}")
        
        return stats


def main():
    """Main function to run data preprocessing"""
    print("="*60)
    print("🔬 BEHAVIORAL BIOMETRICS - DATA PREPROCESSING")
    print("="*60)
    
    # Initialize processor
    processor = BehavioralDataProcessor()
    
    # Get username from user
    username = input("\nEnter your username: ").strip()
    
    print(f"\n🔍 Processing behavioral data for: {username}")
    print("-"*60)
    
    # Process all sessions
    features_df = processor.process_all_sessions(username)
    
    if len(features_df) == 0:
        print("❌ No behavioral data found!")
        return
    
    # Get statistics
    processor.get_feature_statistics(features_df)
    
    # Save features
    csv_file = processor.save_features(features_df, username)
    
    # Visualize features
    print("\n📊 Generating visualizations...")
    viz_file = processor.visualize_features(features_df, username)
    
    print("\n" + "="*60)
    print("✅ DATA PREPROCESSING COMPLETE!")
    print("="*60)
    print(f"📁 Feature file: {csv_file}")
    print(f"📊 Visualization: {viz_file}")
    print(f"📈 Total sessions processed: {len(features_df)}")
    print(f"🎯 Ready for ML model training!")
    print("="*60)


if __name__ == "__main__":
    main()
