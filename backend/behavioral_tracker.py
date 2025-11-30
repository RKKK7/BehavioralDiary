import json
import statistics
from datetime import datetime

class BehavioralProcessor:
    """Process and extract features from behavioral data"""
    
    @staticmethod
    def extract_keystroke_features(keystroke_data_json):
        """
        Extract meaningful features from keystroke data
        
        Returns:
            dict: Extracted features
        """
        if not keystroke_data_json:
            return None
        
        try:
            keystroke_data = json.loads(keystroke_data_json)
            
            if not keystroke_data or len(keystroke_data) < 5:
                return None
            
            # Extract timing features
            key_hold_times = [event.get('holdTime', 0) for event in keystroke_data if event.get('holdTime')]
            key_intervals = [event.get('interval', 0) for event in keystroke_data if event.get('interval')]
            
            features = {
                'total_keystrokes': len(keystroke_data),
                'avg_hold_time': statistics.mean(key_hold_times) if key_hold_times else 0,
                'std_hold_time': statistics.stdev(key_hold_times) if len(key_hold_times) > 1 else 0,
                'avg_interval': statistics.mean(key_intervals) if key_intervals else 0,
                'std_interval': statistics.stdev(key_intervals) if len(key_intervals) > 1 else 0,
                'min_hold_time': min(key_hold_times) if key_hold_times else 0,
                'max_hold_time': max(key_hold_times) if key_hold_times else 0,
                'min_interval': min(key_intervals) if key_intervals else 0,
                'max_interval': max(key_intervals) if key_intervals else 0,
            }
            
            return features
            
        except (json.JSONDecodeError, Exception) as e:
            print(f"Error extracting keystroke features: {e}")
            return None
    
    @staticmethod
    def extract_mouse_features(mouse_data_json):
        """
        Extract meaningful features from mouse movement data
        
        Returns:
            dict: Extracted features
        """
        if not mouse_data_json:
            return None
        
        try:
            mouse_data = json.loads(mouse_data_json)
            
            if not mouse_data or len(mouse_data) < 10:
                return None
            
            # Calculate mouse movement speed and patterns
            speeds = []
            for i in range(1, len(mouse_data)):
                prev = mouse_data[i-1]
                curr = mouse_data[i]
                
                dx = curr.get('x', 0) - prev.get('x', 0)
                dy = curr.get('y', 0) - prev.get('y', 0)
                dt = curr.get('timestamp', 0) - prev.get('timestamp', 0)
                
                if dt > 0:
                    distance = (dx**2 + dy**2)**0.5
                    speed = distance / dt
                    speeds.append(speed)
            
            features = {
                'total_movements': len(mouse_data),
                'avg_speed': statistics.mean(speeds) if speeds else 0,
                'std_speed': statistics.stdev(speeds) if len(speeds) > 1 else 0,
                'max_speed': max(speeds) if speeds else 0,
            }
            
            return features
            
        except (json.JSONDecodeError, Exception) as e:
            print(f"Error extracting mouse features: {e}")
            return None
    
    @staticmethod
    def validate_behavioral_data(keystroke_data, mouse_data):
        """
        Validate if we have enough behavioral data
        
        Returns:
            bool: True if data is sufficient
        """
        keystroke_count = 0
        mouse_count = 0
        
        if keystroke_data:
            try:
                keystroke_count = len(json.loads(keystroke_data))
            except:
                pass
        
        if mouse_data:
            try:
                mouse_count = len(json.loads(mouse_data))
            except:
                pass
        
        # Need at least 10 keystrokes to be meaningful
        return keystroke_count >= 10
