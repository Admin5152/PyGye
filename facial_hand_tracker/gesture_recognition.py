import cv2
import numpy as np
from collections import deque
import time

class GestureRecognizer:
    def __init__(self):
        """Initialize the gesture recognizer"""
        self.gesture_history = deque(maxlen=10)
        self.last_gesture_time = 0
        self.gesture_cooldown = 1.0  # seconds
        
        # Gesture definitions
        self.gestures = {
            'open_palm': self.detect_open_palm,
            'closed_fist': self.detect_closed_fist,
            'pointing': self.detect_pointing,
            'peace_sign': self.detect_peace_sign,
            'thumbs_up': self.detect_thumbs_up,
            'ok_sign': self.detect_ok_sign
        }
        
        # Gesture confidence thresholds
        self.confidence_thresholds = {
            'open_palm': 0.7,
            'closed_fist': 0.7,
            'pointing': 0.8,
            'peace_sign': 0.8,
            'thumbs_up': 0.8,
            'ok_sign': 0.8
        }
    
    def detect_gesture(self, hand_contour, frame):
        """Main gesture detection function"""
        try:
            if hand_contour is None or len(hand_contour) < 5:
                return None, 0.0
            
            # Get hand features
            features = self.extract_hand_features(hand_contour)
            
            # Try to detect each gesture
            best_gesture = None
            best_confidence = 0.0
            
            for gesture_name, detector_func in self.gestures.items():
                try:
                    confidence = detector_func(features, hand_contour)
                    if confidence > best_confidence and confidence > self.confidence_thresholds[gesture_name]:
                        best_gesture = gesture_name
                        best_confidence = confidence
                except Exception as e:
                    print(f"❌ Error in {gesture_name} detection: {e}")
                    continue
            
            # Add to history if gesture detected
            if best_gesture:
                current_time = time.time()
                # Check cooldown to prevent spam
                if current_time - self.last_gesture_time > self.gesture_cooldown:
                    self.gesture_history.append({
                        'gesture': best_gesture,
                        'confidence': best_confidence,
                        'time': current_time
                    })
                    self.last_gesture_time = current_time
            
            return best_gesture, best_confidence
            
        except Exception as e:
            print(f"❌ Error in gesture detection: {e}")
            return None, 0.0
    
    def extract_hand_features(self, contour):
        """Extract features from hand contour for gesture recognition"""
        try:
            features = {}
            
            # Basic contour properties
            features['area'] = cv2.contourArea(contour)
            features['perimeter'] = cv2.arcLength(contour, True)
            
            # Calculate convexity safely
            try:
                hull = cv2.convexHull(contour)
                hull_area = cv2.contourArea(hull)
                features['convexity'] = features['area'] / hull_area if hull_area > 0 else 0
            except:
                features['convexity'] = 0
            
            # Bounding rectangle
            try:
                x, y, w, h = cv2.boundingRect(contour)
                features['aspect_ratio'] = w / h if h > 0 else 0
                features['bounding_area'] = w * h
            except:
                features['aspect_ratio'] = 0
                features['bounding_area'] = 0
            
            # Convex hull and defects
            try:
                hull = cv2.convexHull(contour, returnPoints=False)
                if len(hull) > 3:
                    defects = cv2.convexityDefects(contour, hull)
                    if defects is not None:
                        features['defect_count'] = len(defects)
                        features['avg_defect_depth'] = np.mean([d[0][3] for d in defects]) if len(defects) > 0 else 0
                    else:
                        features['defect_count'] = 0
                        features['avg_defect_depth'] = 0
                else:
                    features['defect_count'] = 0
                    features['avg_defect_depth'] = 0
            except:
                features['defect_count'] = 0
                features['avg_defect_depth'] = 0
            
            # Contour approximation
            try:
                epsilon = 0.02 * features['perimeter']
                approx = cv2.approxPolyDP(contour, epsilon, True)
                features['approx_vertices'] = len(approx)
            except:
                features['approx_vertices'] = 0
            
            return features
            
        except Exception as e:
            print(f"❌ Error extracting hand features: {e}")
            # Return default features
            return {
                'area': 0, 'perimeter': 0, 'convexity': 0,
                'aspect_ratio': 0, 'bounding_area': 0,
                'defect_count': 0, 'avg_defect_depth': 0,
                'approx_vertices': 0
            }
    
    def detect_open_palm(self, features, contour):
        """Detect open palm gesture"""
        try:
            # Open palm characteristics:
            # - High convexity (close to 1.0)
            # - Multiple convexity defects (finger separations)
            # - Relatively high aspect ratio
            # - Many approximation vertices
            
            score = 0.0
            
            # Convexity check
            if features['convexity'] > 0.8:
                score += 0.3
            
            # Defect count check (finger separations)
            if features['defect_count'] >= 3:
                score += 0.3
            elif features['defect_count'] >= 2:
                score += 0.2
            
            # Aspect ratio check
            if 0.8 < features['aspect_ratio'] < 1.5:
                score += 0.2
            
            # Vertex count check
            if features['approx_vertices'] >= 8:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in open palm detection: {e}")
            return 0.0
    
    def detect_closed_fist(self, features, contour):
        """Detect closed fist gesture"""
        try:
            # Closed fist characteristics:
            # - Lower convexity
            # - Fewer convexity defects
            # - Lower aspect ratio
            # - Fewer approximation vertices
            
            score = 0.0
            
            # Convexity check
            if features['convexity'] < 0.7:
                score += 0.3
            
            # Defect count check
            if features['defect_count'] <= 1:
                score += 0.3
            
            # Aspect ratio check
            if features['aspect_ratio'] < 1.2:
                score += 0.2
            
            # Vertex count check
            if features['approx_vertices'] <= 6:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in closed fist detection: {e}")
            return 0.0
    
    def detect_pointing(self, features, contour):
        """Detect pointing gesture (index finger extended)"""
        try:
            # Pointing characteristics:
            # - Medium convexity
            # - 1-2 convexity defects
            # - Higher aspect ratio
            # - Elongated shape
            
            score = 0.0
            
            # Convexity check
            if 0.6 < features['convexity'] < 0.9:
                score += 0.3
            
            # Defect count check
            if 1 <= features['defect_count'] <= 2:
                score += 0.3
            
            # Aspect ratio check (elongated)
            if features['aspect_ratio'] > 1.3:
                score += 0.2
            
            # Area to bounding area ratio
            if features['bounding_area'] > 0 and features['area'] / features['bounding_area'] < 0.7:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in pointing detection: {e}")
            return 0.0
    
    def detect_peace_sign(self, features, contour):
        """Detect peace sign (V-sign) gesture"""
        try:
            # Peace sign characteristics:
            # - Medium convexity
            # - 2-3 convexity defects
            # - Medium aspect ratio
            # - Distinctive finger separation
            
            score = 0.0
            
            # Convexity check
            if 0.7 < features['convexity'] < 0.9:
                score += 0.3
            
            # Defect count check
            if 2 <= features['defect_count'] <= 3:
                score += 0.3
            
            # Aspect ratio check
            if 1.0 < features['aspect_ratio'] < 1.4:
                score += 0.2
            
            # Vertex count check
            if 6 <= features['approx_vertices'] <= 10:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in peace sign detection: {e}")
            return 0.0
    
    def detect_thumbs_up(self, features, contour):
        """Detect thumbs up gesture"""
        try:
            # Thumbs up characteristics:
            # - Lower convexity
            # - 1-2 convexity defects
            # - Lower aspect ratio
            # - Compact shape
            
            score = 0.0
            
            # Convexity check
            if features['convexity'] < 0.8:
                score += 0.3
            
            # Defect count check
            if 1 <= features['defect_count'] <= 2:
                score += 0.3
            
            # Aspect ratio check
            if features['aspect_ratio'] < 1.3:
                score += 0.2
            
            # Area to bounding area ratio
            if features['bounding_area'] > 0 and features['area'] / features['bounding_area'] > 0.6:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in thumbs up detection: {e}")
            return 0.0
    
    def detect_ok_sign(self, features, contour):
        """Detect OK sign (thumb and index finger circle)"""
        try:
            # OK sign characteristics:
            # - Medium convexity
            # - 1-2 convexity defects
            # - Circular shape
            # - Medium aspect ratio
            
            score = 0.0
            
            # Convexity check
            if 0.7 < features['convexity'] < 0.9:
                score += 0.3
            
            # Defect count check
            if 1 <= features['defect_count'] <= 2:
                score += 0.3
            
            # Aspect ratio check (close to circular)
            if 0.8 < features['aspect_ratio'] < 1.2:
                score += 0.2
            
            # Area to bounding area ratio
            if features['bounding_area'] > 0 and 0.6 < features['area'] / features['bounding_area'] < 0.8:
                score += 0.2
            
            return score
            
        except Exception as e:
            print(f"❌ Error in OK sign detection: {e}")
            return 0.0
    
    def get_gesture_history(self):
        """Get recent gesture history"""
        try:
            return list(self.gesture_history)
        except Exception as e:
            print(f"❌ Error getting gesture history: {e}")
            return []
    
    def clear_history(self):
        """Clear gesture history"""
        try:
            self.gesture_history.clear()
            self.last_gesture_time = 0
        except Exception as e:
            print(f"❌ Error clearing gesture history: {e}")
    
    def get_most_common_gesture(self, window=5):
        """Get the most common gesture in the recent window"""
        try:
            if len(self.gesture_history) == 0:
                return None
            
            recent_gestures = list(self.gesture_history)[-window:]
            gesture_counts = {}
            
            for entry in recent_gestures:
                gesture = entry['gesture']
                gesture_counts[gesture] = gesture_counts.get(gesture, 0) + 1
            
            if gesture_counts:
                return max(gesture_counts, key=gesture_counts.get)
            
            return None
            
        except Exception as e:
            print(f"❌ Error getting most common gesture: {e}")
            return None
    
    def set_confidence_threshold(self, gesture_type, threshold):
        """Set confidence threshold for a specific gesture"""
        try:
            if gesture_type in self.confidence_thresholds:
                self.confidence_thresholds[gesture_type] = max(0.0, min(1.0, threshold))
                return True
            return False
        except Exception as e:
            print(f"❌ Error setting confidence threshold: {e}")
            return False
    
    def get_confidence_threshold(self, gesture_type):
        """Get confidence threshold for a specific gesture"""
        try:
            return self.confidence_thresholds.get(gesture_type, 0.8)
        except Exception as e:
            print(f"❌ Error getting confidence threshold: {e}")
            return 0.8
