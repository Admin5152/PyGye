import json
import os
from typing import Dict, Any
import time

class Config:
    def __init__(self, config_file='config.json'):
        """Initialize configuration with default values"""
        try:
            # Ensure config file path is absolute
            if not os.path.isabs(config_file):
                config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), config_file)
            
            self.config_file = config_file
            self.default_config = {
                # Detection settings
                'detection_confidence': 0.7,
                'gesture_sensitivity': 1.0,
                'face_detection_scale': 1.1,
                'face_detection_neighbors': 5,
                'eye_detection_scale': 1.1,
                'eye_detection_neighbors': 5,
                'mouth_detection_scale': 1.1,
                'mouth_detection_neighbors': 5,
                
                # Camera settings
                'camera_index': 0,
                'default_resolution': [1280, 720],
                'default_fps': 30,
                'camera_auto_adjust': True,
                
                # Gesture recognition
                'gesture_cooldown': 1.0,
                'gesture_history_size': 10,
                'min_gesture_confidence': 0.7,
                
                # UI settings
                'ui_theme': 'dark',
                'popup_duration': 5.0,
                'show_fps': True,
                'show_landmarks': True,
                'show_bounding_boxes': True,
                'gesture_popup_enabled': True,  # Enable/disable gesture popups
                
                # Gesture mappings
                'gesture_actions': {
                    'pointing': {
                        'action': 'popup',
                        'message': 'ONE DETECTED!',
                        'sound': True,
                        'color': '#e74c3c'
                    },
                    'open_palm': {
                        'action': 'popup',
                        'message': 'OPEN PALM DETECTED!',
                        'sound': True,
                        'color': '#3498db'
                    },
                    'closed_fist': {
                        'action': 'popup',
                        'message': 'FIST DETECTED!',
                        'sound': True,
                        'color': '#9b59b6'
                    },
                    'peace_sign': {
                        'action': 'popup',
                        'message': 'PEACE SIGN DETECTED!',
                        'sound': True,
                        'color': '#2ecc71'
                    },
                    'thumbs_up': {
                        'action': 'popup',
                        'message': 'THUMBS UP DETECTED!',
                        'sound': True,
                        'color': '#f39c12'
                    },
                    'ok_sign': {
                        'action': 'popup',
                        'message': 'OK SIGN DETECTED!',
                        'sound': True,
                        'color': '#1abc9c'
                    }
                },
                
                # Advanced detection settings
                'skin_color_ranges': {
                    'lower': [0, 20, 70],
                    'upper': [20, 255, 255]
                },
                'hand_detection': {
                    'min_area': 1000,
                    'max_area': 50000,
                    'convexity_threshold': 0.3,
                    'aspect_ratio_range': [0.5, 2.0]
                },
                'face_detection': {
                    'min_face_size': [30, 30],
                    'max_face_size': [0, 0],  # 0 means no limit
                    'detection_interval': 0.1
                }
            }
            
            # Load configuration
            self.config = self.load_config()
            
            # Apply configuration to instance attributes
            self.apply_config()
            
        except Exception as e:
            print(f"❌ Error initializing configuration: {e}")
            # Use default config if initialization fails
            self.config = self.default_config.copy()
            self.apply_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults (new options will be added)
                    config = self.merge_configs(self.default_config, loaded_config)
                    print(f"✅ Configuration loaded from {self.config_file}")
                    return config
            else:
                print(f"📝 No configuration file found. Creating default config: {self.config_file}")
                self.save_config(self.default_config)
                return self.default_config.copy()
                
        except Exception as e:
            print(f"⚠️ Error loading configuration: {e}")
            print("📝 Using default configuration")
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration to file"""
        try:
            if config is None:
                config = self.config
            
            # Ensure directory exists
            config_dir = os.path.dirname(self.config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Configuration saved to {self.config_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
            return False
    
    def merge_configs(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user configuration with defaults"""
        try:
            merged = default.copy()
            
            def merge_dict(d1, d2):
                for key, value in d2.items():
                    if key in d1 and isinstance(d1[key], dict) and isinstance(value, dict):
                        merge_dict(d1[key], value)
                    else:
                        d1[key] = value
            
            merge_dict(merged, user)
            return merged
            
        except Exception as e:
            print(f"❌ Error merging configurations: {e}")
            return default.copy()
    
    def apply_config(self):
        """Apply configuration values to instance attributes"""
        try:
            for key, value in self.config.items():
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    # Create attribute if it doesn't exist
                    setattr(self, key, value)
        except Exception as e:
            print(f"❌ Error applying configuration: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        try:
            return self.config.get(key, default)
        except Exception as e:
            print(f"❌ Error getting configuration value: {e}")
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value"""
        try:
            self.config[key] = value
            setattr(self, key, value)
            return True
        except Exception as e:
            print(f"❌ Error setting configuration value: {e}")
            return False
    
    def update(self, updates: Dict[str, Any]) -> bool:
        """Update multiple configuration values"""
        try:
            for key, value in updates.items():
                self.set(key, value)
            return True
        except Exception as e:
            print(f"❌ Error updating configuration: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to default values"""
        try:
            self.config = self.default_config.copy()
            self.apply_config()
            self.save_config()
            print("✅ Configuration reset to defaults")
            return True
        except Exception as e:
            print(f"❌ Error resetting configuration: {e}")
            return False
    
    def get_gesture_config(self, gesture_type: str) -> Dict[str, Any]:
        """Get configuration for a specific gesture"""
        try:
            return self.config.get('gesture_actions', {}).get(gesture_type, {})
        except Exception as e:
            print(f"❌ Error getting gesture configuration: {e}")
            return {}
    
    def set_gesture_config(self, gesture_type: str, config: Dict[str, Any]) -> bool:
        """Set configuration for a specific gesture"""
        try:
            if 'gesture_actions' not in self.config:
                self.config['gesture_actions'] = {}
            
            self.config['gesture_actions'][gesture_type] = config
            return True
        except Exception as e:
            print(f"❌ Error setting gesture configuration: {e}")
            return False
    
    def get_camera_config(self) -> Dict[str, Any]:
        """Get camera-related configuration"""
        try:
            return {
                'index': self.config.get('camera_index', 0),
                'resolution': self.config.get('default_resolution', [1280, 720]),
                'fps': self.config.get('default_fps', 30),
                'auto_adjust': self.config.get('camera_auto_adjust', True)
            }
        except Exception as e:
            print(f"❌ Error getting camera configuration: {e}")
            return {
                'index': 0,
                'resolution': [1280, 720],
                'fps': 30,
                'auto_adjust': True
            }
    
    def get_detection_config(self) -> Dict[str, Any]:
        """Get detection-related configuration"""
        try:
            return {
                'confidence': self.config.get('detection_confidence', 0.7),
                'sensitivity': self.config.get('gesture_sensitivity', 1.0),
                'face_scale': self.config.get('face_detection_scale', 1.1),
                'face_neighbors': self.config.get('face_detection_neighbors', 5),
                'eye_scale': self.config.get('eye_detection_scale', 1.1),
                'eye_neighbors': self.config.get('eye_detection_neighbors', 5),
                'mouth_scale': self.config.get('mouth_detection_scale', 1.1),
                'mouth_neighbors': self.config.get('mouth_detection_scale', 5)
            }
        except Exception as e:
            print(f"❌ Error getting detection configuration: {e}")
            return {
                'confidence': 0.7,
                'sensitivity': 1.0,
                'face_scale': 1.1,
                'face_neighbors': 5,
                'eye_scale': 1.1,
                'eye_neighbors': 5,
                'mouth_scale': 1.1,
                'mouth_neighbors': 5
            }
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI-related configuration"""
        try:
            return {
                'theme': self.config.get('ui_theme', 'dark'),
                'popup_duration': self.config.get('popup_duration', 5.0),
                'show_fps': self.config.get('show_fps', True),
                'show_landmarks': self.config.get('show_landmarks', True),
                'show_bounding_boxes': self.config.get('show_bounding_boxes', True)
            }
        except Exception as e:
            print(f"❌ Error getting UI configuration: {e}")
            return {
                'theme': 'dark',
                'popup_duration': 5.0,
                'show_fps': True,
                'show_landmarks': True,
                'show_bounding_boxes': True
            }
    
    def export_config(self, filename: str = None) -> bool:
        """Export configuration to a file"""
        try:
            if filename is None:
                filename = f"config_export_{int(time.time())}.json"
            
            # Ensure filename is absolute
            if not os.path.isabs(filename):
                filename = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Configuration exported to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error exporting configuration: {e}")
            return False
    
    def import_config(self, filename: str) -> bool:
        """Import configuration from a file"""
        try:
            # Ensure filename is absolute
            if not os.path.isabs(filename):
                filename = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
            
            if not os.path.exists(filename):
                print(f"❌ Configuration file not found: {filename}")
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            # Merge with current config
            self.config = self.merge_configs(self.config, imported_config)
            self.apply_config()
            self.save_config()
            
            print(f"✅ Configuration imported from {filename}")
            return True
        except Exception as e:
            print(f"❌ Error importing configuration: {e}")
            return False
    
    def validate_config(self) -> Dict[str, Any]:
        """Validate configuration and return any issues"""
        try:
            issues = []
            
            # Check required values
            required_keys = ['detection_confidence', 'gesture_sensitivity', 'camera_index']
            for key in required_keys:
                if key not in self.config:
                    issues.append(f"Missing required configuration key: {key}")
            
            # Validate ranges
            if 'detection_confidence' in self.config:
                conf = self.config['detection_confidence']
                if not (0.0 <= conf <= 1.0):
                    issues.append(f"detection_confidence must be between 0.0 and 1.0, got {conf}")
            
            if 'gesture_sensitivity' in self.config:
                sens = self.config['gesture_sensitivity']
                if not (0.1 <= sens <= 2.0):
                    issues.append(f"gesture_sensitivity must be between 0.1 and 2.0, got {sens}")
            
            # Check gesture actions
            if 'gesture_actions' in self.config:
                for gesture, action in self.config['gesture_actions'].items():
                    if 'action' not in action:
                        issues.append(f"Gesture {gesture} missing 'action' field")
                    if 'message' not in action:
                        issues.append(f"Gesture {gesture} missing 'message' field")
            
            return {
                'valid': len(issues) == 0,
                'issues': issues
            }
            
        except Exception as e:
            print(f"❌ Error validating configuration: {e}")
            return {
                'valid': False,
                'issues': [f"Validation error: {e}"]
            }

# Example usage
if __name__ == "__main__":
    try:
        # Test configuration
        config = Config('test_config.json')
        
        # Test getting values
        print(f"Detection confidence: {config.get('detection_confidence')}")
        print(f"Gesture sensitivity: {config.get('gesture_sensitivity')}")
        
        # Test setting values
        config.set('detection_confidence', 0.8)
        print(f"Updated confidence: {config.get('detection_confidence')}")
        
        # Test gesture config
        gesture_config = config.get_gesture_config('pointing')
        print(f"Pointing gesture config: {gesture_config}")
        
        # Validate config
        validation = config.validate_config()
        print(f"Config valid: {validation['valid']}")
        if not validation['valid']:
            print("Issues:", validation['issues'])
        
        # Save config
        config.save_config()
        
        print("Configuration test completed!")
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        import traceback
        traceback.print_exc()
