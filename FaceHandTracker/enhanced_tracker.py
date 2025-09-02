import cv2
import mediapipe as mp
import numpy as np
import time
from collections import deque
import threading
import tkinter as tk
from tkinter import ttk
import queue

class GestureTracker:
    def __init__(self):
        # Initialize MediaPipe
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize face and hand detection
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.hands = self.mp_hands.Hands(
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
            max_num_hands=2
        )
        
        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam")
        
        # Set webcam properties for smooth performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Detection state
        self.detections = {
            'face': False,
            'eyes': False,
            'mouth': False,
            'left_hand': False,
            'right_hand': False,
            'gesture': None
        }
        
        # Smoothing for detections
        self.detection_history = deque(maxlen=5)
        
        # UI queue for thread communication
        self.ui_queue = queue.Queue()
        
        # Initialize UI in separate thread
        self.ui_thread = threading.Thread(target=self.create_ui, daemon=True)
        self.ui_thread.start()
        
    def create_ui(self):
        """Create the main UI window"""
        self.root = tk.Tk()
        self.root.title("Gesture & Facial Tracking System")
        self.root.geometry("400x600")
        self.root.configure(bg='#2c3e50')
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#ecf0f1')
        style.configure('Status.TLabel', font=('Arial', 12), foreground='#bdc3c7')
        style.configure('Detection.TLabel', font=('Arial', 14, 'bold'), foreground='#2ecc71')
        
        # Main title
        title_label = ttk.Label(self.root, text="Gesture Tracker", style='Title.TLabel')
        title_label.pack(pady=20)
        
        # Status frame
        status_frame = ttk.Frame(self.root)
        status_frame.pack(pady=20, padx=20, fill='x')
        
        # Detection labels
        self.face_label = ttk.Label(status_frame, text="Face: Not Detected", style='Status.TLabel')
        self.face_label.pack(anchor='w', pady=5)
        
        self.eyes_label = ttk.Label(status_frame, text="Eyes: Not Detected", style='Status.TLabel')
        self.eyes_label.pack(anchor='w', pady=5)
        
        self.mouth_label = ttk.Label(status_frame, text="Mouth: Not Detected", style='Status.TLabel')
        self.mouth_label.pack(anchor='w', pady=5)
        
        self.left_hand_label = ttk.Label(status_frame, text="Left Hand: Not Detected", style='Status.TLabel')
        self.left_hand_label.pack(anchor='w', pady=5)
        
        self.right_hand_label = ttk.Label(status_frame, text="Right Hand: Not Detected", style='Status.TLabel')
        self.right_hand_label.pack(anchor='w', pady=5)
        
        # Gesture display
        gesture_frame = ttk.Frame(self.root)
        gesture_frame.pack(pady=20, padx=20, fill='x')
        
        ttk.Label(gesture_frame, text="Current Gesture:", style='Title.TLabel').pack()
        self.gesture_label = ttk.Label(gesture_frame, text="None", style='Detection.TLabel')
        self.gesture_label.pack(pady=10)
        
        # Instructions
        instructions_frame = ttk.Frame(self.root)
        instructions_frame.pack(pady=20, padx=20, fill='x')
        
        ttk.Label(instructions_frame, text="Instructions:", style='Title.TLabel').pack()
        instructions = [
            "• Show your face to the camera",
            "• Raise one finger to show '1'",
            "• Raise two fingers to show '2'",
            "• Make a fist to show 'Fist'",
            "• Show open palm for 'Open'",
            "• Press 'q' in camera window to exit"
        ]
        
        for instruction in instructions:
            ttk.Label(instructions_frame, text=instruction, style='Status.TLabel').pack(anchor='w', pady=2)
        
        # Start UI update loop
        self.update_ui()
        
    def update_ui(self):
        """Update UI elements with current detection data"""
        try:
            while not self.ui_queue.empty():
                data = self.ui_queue.get_nowait()
                if 'face' in data:
                    self.face_label.config(text=f"Face: {'Detected' if data['face'] else 'Not Detected'}")
                if 'eyes' in data:
                    self.eyes_label.config(text=f"Eyes: {'Detected' if data['eyes'] else 'Not Detected'}")
                if 'mouth' in data:
                    self.mouth_label.config(text=f"Mouth: {'Detected' if data['mouth'] else 'Not Detected'}")
                if 'left_hand' in data:
                    self.left_hand_label.config(text=f"Left Hand: {'Detected' if data['left_hand'] else 'Not Detected'}")
                if 'right_hand' in data:
                    self.right_hand_label.config(text=f"Right Hand: {'Detected' if data['right_hand'] else 'Not Detected'}")
                if 'gesture' in data:
                    self.gesture_label.config(text=data['gesture'] or "None")
        except queue.Empty:
            pass
        
        self.root.after(100, self.update_ui)
    
    def detect_hand_gesture(self, hand_landmarks):
        """Detect hand gestures based on finger positions"""
        if not hand_landmarks:
            return None
            
        # Get key landmark points
        landmarks = hand_landmarks.landmark
        
        # Finger tip IDs
        finger_tips = [4, 8, 12, 16, 20]  # thumb, index, middle, ring, pinky
        finger_mids = [3, 7, 11, 15, 19]  # finger middle joints
        
        # Check if fingers are extended
        extended_fingers = []
        for tip, mid in zip(finger_tips, finger_mids):
            if landmarks[tip].y < landmarks[mid].y:
                extended_fingers.append(True)
            else:
                extended_fingers.append(False)
        
        # Gesture recognition
        if extended_fingers == [True, True, False, False, False]:  # Index and thumb
            return "1"
        elif extended_fingers == [True, True, True, False, False]:  # Index, middle, thumb
            return "2"
        elif extended_fingers == [False, False, False, False, False]:  # All fingers closed
            return "Fist"
        elif extended_fingers == [True, True, True, True, True]:  # All fingers open
            return "Open"
        elif extended_fingers == [True, False, False, False, False]:  # Only thumb
            return "Thumbs Up"
        
        return None
    
    def process_frame(self, frame):
        """Process a single frame for detections"""
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process face mesh
        face_results = self.face_mesh.process(rgb_frame)
        
        # Process hands
        hand_results = self.hands.process(rgb_frame)
        
        # Update detections
        self.detections['face'] = face_results.multi_face_landmarks is not None
        self.detections['eyes'] = False
        self.detections['mouth'] = False
        
        if self.detections['face']:
            # Check for eyes and mouth using face landmarks
            face_landmarks = face_results.multi_face_landmarks[0]
            # Eye landmarks (simplified check)
            left_eye = face_landmarks.landmark[33]
            right_eye = face_landmarks.landmark[133]
            mouth = face_landmarks.landmark[13]
            
            # Simple visibility check
            if left_eye.z < 0.5 and right_eye.z < 0.5:
                self.detections['eyes'] = True
            if mouth.z < 0.5:
                self.detections['mouth'] = True
        
        # Hand detection
        self.detections['left_hand'] = False
        self.detections['right_hand'] = False
        self.detections['gesture'] = None
        
        if hand_results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
                # Determine if left or right hand
                handedness = hand_results.multi_handedness[i]
                is_left = handedness.classification[0].label == "Left"
                
                if is_left:
                    self.detections['left_hand'] = True
                    gesture = self.detect_hand_gesture(hand_landmarks)
                    if gesture:
                        self.detections['gesture'] = gesture
                else:
                    self.detections['right_hand'] = True
                    gesture = self.detect_hand_gesture(hand_landmarks)
                    if gesture:
                        self.detections['gesture'] = gesture
        
        # Send detection data to UI
        self.ui_queue.put(self.detections.copy())
        
        return frame, face_results, hand_results
    
    def draw_detections(self, frame, face_results, hand_results):
        """Draw detection overlays on the frame"""
        # Draw face mesh
        if face_results.multi_face_landmarks:
            for face_landmarks in face_results.multi_face_landmarks:
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
                )
        
        # Draw hands
        if hand_results.multi_hand_landmarks:
            for hand_landmarks in hand_results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
        
        # Draw detection labels on frame
        y_offset = 30
        for detection, value in self.detections.items():
            if detection == 'gesture':
                if value:
                    cv2.putText(frame, f"Gesture: {value}", (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    y_offset += 40
            elif value:
                cv2.putText(frame, f"{detection.title()}: Detected", (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                y_offset += 30
        
        return frame
    
    def run(self):
        """Main tracking loop"""
        print("Starting gesture tracking system...")
        print("Press 'q' to exit")
        
        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("Failed to grab frame")
                    break
                
                # Process frame
                frame, face_results, hand_results = self.process_frame(frame)
                
                # Draw detections
                frame = self.draw_detections(frame, face_results, hand_results)
                
                # Display frame
                cv2.imshow('Gesture & Facial Tracking', frame)
                
                # Check for exit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                # Small delay for smooth performance
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("Interrupted by user")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        cv2.destroyAllWindows()
        if hasattr(self, 'root'):
            self.root.quit()

if __name__ == "__main__":
    try:
        tracker = GestureTracker()
        tracker.run()
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have a webcam connected and all dependencies installed.")
