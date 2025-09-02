#!/usr/bin/env python3
"""
Advanced Facial and Hand Tracking Application
Main application using OpenCV cascades for detection
"""

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import os
import sys
from collections import deque

# Import our custom modules
try:
    from gesture_recognition import GestureRecognizer
    from popup_manager import PopupManager
    from config import Config
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all modules are in the same directory")
    sys.exit(1)

class FacialHandTracker:
    def __init__(self):
        """Initialize the main tracking application"""
        try:
            self.config = Config()
            self.gesture_recognizer = GestureRecognizer()
            self.popup_manager = PopupManager()
        except Exception as e:
            print(f"❌ Error initializing components: {e}")
            sys.exit(1)
        
        # Camera setup
        self.cap = None
        self.camera_index = 0
        self.resolution = (1280, 720)
        self.fps = 30
        
        # Detection state
        self.detections = {
            'face': False,
            'eyes': False,
            'mouth': False,
            'left_hand': False,
            'right_hand': False,
            'gesture': None,
            'head_direction': 'center',
            'expression': 'neutral'
        }
        
        # Performance tracking
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        # Gesture cooldown to prevent spam
        self.last_gesture_time = 0
        self.gesture_cooldown = 3.0  # 3 seconds between popups
        self.last_gesture_type = None
        
        # Load OpenCV cascades
        self.load_cascades()
        
        # Initialize camera
        self.initialize_camera()
        
        # UI elements
        self.root = None
        self.video_label = None
        self.status_label = None
        self.detection_labels = {}
        
        # Threading
        self.running = False
        self.video_thread = None
        
        # Create UI
        self.create_ui()
        
    def load_cascades(self):
        """Load OpenCV cascade classifiers for detection"""
        try:
            # Face detection cascade
            face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(face_cascade_path)
            if self.face_cascade.empty():
                raise RuntimeError("Could not load face cascade")
            
            # Eye detection cascade
            eye_cascade_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
            self.eye_cascade = cv2.CascadeClassifier(eye_cascade_path)
            if self.eye_cascade.empty():
                raise RuntimeError("Could not load eye cascade")
            
            # Mouth detection cascade
            mouth_cascade_path = cv2.data.haarcascades + 'haarcascade_smile.xml'
            self.mouth_cascade = cv2.CascadeClassifier(mouth_cascade_path)
            if self.mouth_cascade.empty():
                raise RuntimeError("Could not load mouth cascade")
            
            print("✅ All cascades loaded successfully")
            
        except Exception as e:
            print(f"❌ Error loading cascades: {e}")
            sys.exit(1)
    
    def initialize_camera(self):
        """Initialize the camera with specified settings"""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                raise RuntimeError(f"Could not open camera at index {self.camera_index}")
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Test camera
            ret, test_frame = self.cap.read()
            if not ret:
                raise RuntimeError("Could not read from camera")
            
            print(f"✅ Camera initialized: {self.resolution[0]}x{self.resolution[1]} @ {self.fps}fps")
            
        except Exception as e:
            print(f"❌ Camera initialization failed: {e}")
            sys.exit(1)
    
    def create_ui(self):
        """Create the main user interface"""
        try:
            self.root = tk.Tk()
            self.root.title("Advanced Facial & Hand Tracking System")
            self.root.geometry("1400x900")
            self.root.configure(bg='#2c3e50')
            
            # Configure grid weights
            self.root.grid_columnconfigure(1, weight=1)
            self.root.grid_rowconfigure(0, weight=1)
            
            # Create left panel (controls and status)
            self.create_left_panel()
            
            # Create center panel (video feed)
            self.create_center_panel()
            
            # Create right panel (detection info)
            self.create_right_panel()
            
            # Bind keyboard shortcuts
            self.root.bind('<Escape>', lambda e: self.quit_application())
            self.root.bind('<space>', lambda e: self.toggle_pause())
            
            # Start video processing
            self.start_video_processing()
            
        except Exception as e:
            print(f"❌ Error creating UI: {e}")
            sys.exit(1)
    
    def create_left_panel(self):
        """Create the left control panel"""
        left_frame = ttk.Frame(self.root, padding="10")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Title
        title_label = ttk.Label(left_frame, text="🎯 Tracking System", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Camera controls
        camera_frame = ttk.LabelFrame(left_frame, text="📷 Camera Controls", padding="10")
        camera_frame.pack(fill='x', pady=(0, 15))
        
        # Resolution selector
        ttk.Label(camera_frame, text="Resolution:").pack(anchor='w')
        self.resolution_var = tk.StringVar(value=f"{self.resolution[0]}x{self.resolution[1]}")
        resolution_combo = ttk.Combobox(camera_frame, textvariable=self.resolution_var,
                                       values=["640x480", "1280x720", "1920x1080"],
                                       state="readonly", width=15)
        resolution_combo.pack(fill='x', pady=(0, 10))
        resolution_combo.bind('<<ComboboxSelected>>', self.change_resolution)
        
        # FPS selector
        ttk.Label(camera_frame, text="FPS:").pack(anchor='w')
        self.fps_var = tk.StringVar(value=str(self.fps))
        fps_combo = ttk.Combobox(camera_frame, textvariable=self.fps_var,
                                values=["15", "30", "60"], state="readonly", width=15)
        fps_combo.pack(fill='x', pady=(0, 10))
        fps_combo.bind('<<ComboboxSelected>>', self.change_fps)
        
        # Detection settings
        detection_frame = ttk.LabelFrame(left_frame, text="⚙️ Detection Settings", padding="10")
        detection_frame.pack(fill='x', pady=(0, 15))
        
        # Confidence slider
        ttk.Label(detection_frame, text="Detection Confidence:").pack(anchor='w')
        self.confidence_var = tk.DoubleVar(value=self.config.detection_confidence)
        confidence_scale = ttk.Scale(detection_frame, from_=0.1, to=1.0, 
                                   variable=self.confidence_var, orient='horizontal')
        confidence_scale.pack(fill='x', pady=(0, 5))
        
        # Sensitivity slider
        ttk.Label(detection_frame, text="Gesture Sensitivity:").pack(anchor='w')
        self.sensitivity_var = tk.DoubleVar(value=self.config.gesture_sensitivity)
        sensitivity_scale = ttk.Scale(detection_frame, from_=0.1, to=2.0,
                                    variable=self.sensitivity_var, orient='horizontal')
        sensitivity_scale.pack(fill='x', pady=(0, 5))
        
        # Gesture cooldown slider
        ttk.Label(detection_frame, text="Gesture Cooldown (seconds):").pack(anchor='w')
        self.cooldown_var = tk.DoubleVar(value=self.gesture_cooldown)
        cooldown_scale = ttk.Scale(detection_frame, from_=1.0, to=10.0,
                                  variable=self.cooldown_var, orient='horizontal')
        cooldown_scale.pack(fill='x', pady=(0, 5))
        
        # Enable/disable gesture popups
        self.popup_enabled_var = tk.BooleanVar(value=self.config.get('gesture_popup_enabled', True))
        popup_check = tk.Checkbutton(detection_frame, text="Enable Gesture Popups", 
                                    variable=self.popup_enabled_var, 
                                    font=('Arial', 10))
        popup_check.pack(anchor='w', pady=(5, 0))
        
        # Debug mode toggle
        self.debug_mode_var = tk.BooleanVar(value=False)
        debug_check = tk.Checkbutton(detection_frame, text="Debug Mode (Show Detection Process)", 
                                    variable=self.debug_mode_var, 
                                    font=('Arial', 10))
        debug_check.pack(anchor='w', pady=(5, 0))
        
        # Apply settings button
        apply_btn = ttk.Button(detection_frame, text="Apply Settings", 
                              command=self.apply_settings)
        apply_btn.pack(fill='x', pady=(10, 0))
        
        # Control buttons
        control_frame = ttk.Frame(left_frame)
        control_frame.pack(fill='x', pady=(0, 15))
        
        self.pause_btn = ttk.Button(control_frame, text="⏸️ Pause", 
                                   command=self.toggle_pause)
        self.pause_btn.pack(fill='x', pady=(0, 5))
        
        quit_btn = ttk.Button(control_frame, text="❌ Quit", 
                             command=self.quit_application)
        quit_btn.pack(fill='x')
        
        # Instructions
        instructions_frame = ttk.LabelFrame(left_frame, text="📖 Instructions", padding="10")
        instructions_frame.pack(fill='x')
        
        instructions = [
            "• Show your face to the camera",
            "• Use hand gestures for interaction",
            "• Press SPACE to pause/resume",
            "• Press ESC to quit",
            "• Adjust settings as needed"
        ]
        
        for instruction in instructions:
            ttk.Label(instructions_frame, text=instruction).pack(anchor='w', pady=1)
    
    def create_center_panel(self):
        """Create the center video panel"""
        center_frame = ttk.Frame(self.root, padding="10")
        center_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # Video display
        video_frame = ttk.LabelFrame(center_frame, text="📹 Live Camera Feed", padding="10")
        video_frame.pack(fill='both', expand=True)
        
        # Video label (will be updated with camera feed)
        self.video_label = ttk.Label(video_frame, text="Initializing camera...", 
                                    font=('Arial', 14))
        self.video_label.pack(expand=True)
        
        # FPS counter
        self.fps_label = ttk.Label(video_frame, text="FPS: 0", 
                                  font=('Arial', 10))
        self.fps_label.pack(anchor='se', pady=(5, 0))
    
    def create_right_panel(self):
        """Create the right detection info panel"""
        right_frame = ttk.Frame(self.root, padding="10")
        right_frame.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        
        # Detection status
        status_frame = ttk.LabelFrame(right_frame, text="📊 Detection Status", padding="10")
        status_frame.pack(fill='x', pady=(0, 15))
        
        # Create detection labels
        detection_items = [
            ('face', '👤 Face'),
            ('eyes', '👁️ Eyes'),
            ('mouth', '👄 Mouth'),
            ('left_hand', '✋ Left Hand'),
            ('right_hand', '✋ Right Hand'),
            ('gesture', '🎯 Gesture'),
            ('head_direction', '🧭 Head Direction'),
            ('expression', '😊 Expression')
        ]
        
        for key, text in detection_items:
            frame = ttk.Frame(status_frame)
            frame.pack(fill='x', pady=2)
            
            ttk.Label(frame, text=text, width=15).pack(side='left')
            label = ttk.Label(frame, text="Not Detected")
            label.pack(side='right')
            self.detection_labels[key] = label
        
        # Gesture history
        history_frame = ttk.LabelFrame(right_frame, text="📝 Gesture History", padding="10")
        history_frame.pack(fill='both', expand=True)
        
        # Gesture listbox
        self.gesture_history = tk.Listbox(history_frame, height=10, 
                                        font=('Arial', 10))
        self.gesture_history.pack(fill='both', expand=True)
        
        # Clear history button
        clear_btn = ttk.Button(history_frame, text="Clear History", 
                              command=self.clear_gesture_history)
        clear_btn.pack(fill='x', pady=(10, 0))
    
    def start_video_processing(self):
        """Start the video processing thread"""
        self.running = True
        self.video_thread = threading.Thread(target=self.video_processing_loop, daemon=True)
        self.video_thread.start()
    
    def video_processing_loop(self):
        """Main video processing loop"""
        while self.running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    # Process frame
                    processed_frame = self.process_frame(frame)
                    
                    # Update UI (must be done in main thread)
                    self.root.after(0, self.update_video_display, processed_frame)
                    
                    # Update FPS
                    self.update_fps()
                    
                    # Small delay for smooth performance
                    time.sleep(1/self.fps)
                else:
                    time.sleep(0.1)
            else:
                time.sleep(0.1)
    
    def process_frame(self, frame):
        """Process a single frame for detections"""
        try:
            # Convert to grayscale for cascade detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            # Update face detection
            self.detections['face'] = len(faces) > 0
            
            # Process each detected face
            for (x, y, w, h) in faces:
                # Draw face rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # ROI for eyes and mouth detection
                roi_gray = gray[y:y+h, x:x+w]
                roi_color = frame[y:y+h, x:x+w]
                
                # Detect eyes
                eyes = self.eye_cascade.detectMultiScale(
                    roi_gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(20, 20)
                )
                
                self.detections['eyes'] = len(eyes) > 0
                
                # Draw eyes
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (255, 0, 0), 2)
                
                # Detect mouth
                mouths = self.mouth_cascade.detectMultiScale(
                    roi_gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(30, 20)
                )
                
                self.detections['mouth'] = len(mouths) > 0
                
                # Draw mouth and detect expression
                for (mx, my, mw, mh) in mouths:
                    cv2.rectangle(roi_color, (mx, my), (mx+mw, my+mh), (0, 0, 255), 2)
                    
                    # Analyze mouth shape for expression detection
                    if len(mouths) > 0:
                        expression = self.detect_expression(roi_gray, mx, my, mw, mh)
                        self.detections['expression'] = expression
            
            # Detect hands using skin color detection
            self.detect_hands(frame, gray)
            
            # Process gestures
            self.process_gestures(frame)
            
            # Add detection overlays
            self.add_detection_overlays(frame)
            
            return frame
            
        except Exception as e:
            print(f"❌ Error processing frame: {e}")
            return frame
    
    def detect_expression(self, roi_gray, mx, my, mw, mh):
        """Detect facial expression based on mouth shape"""
        try:
            # Extract mouth region
            mouth_roi = roi_gray[my:my+mh, mx:mx+mw]
            
            if mouth_roi.size == 0:
                return "neutral"
            
            # Resize for consistent analysis
            mouth_roi = cv2.resize(mouth_roi, (50, 30))
            
            # Apply edge detection to find mouth contours
            edges = cv2.Canny(mouth_roi, 50, 150)
            
            # Find contours in the mouth region
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return "neutral"
            
            # Get the largest contour (should be the mouth)
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Calculate mouth curvature
            # For a smile: the bottom of the mouth curves upward
            # For a frown: the bottom of the mouth curves downward
            
            # Get the bounding rectangle
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            # Calculate the center line of the mouth
            center_y = y + h // 2
            
            # Sample points along the bottom edge of the mouth
            bottom_points = []
            for i in range(0, w, 5):  # Sample every 5 pixels
                if i < mouth_roi.shape[1]:
                    # Find the bottommost point in this column
                    col = mouth_roi[:, i] if i < mouth_roi.shape[1] else mouth_roi[:, -1]
                    if col.size > 0:
                        # Find the last non-zero pixel (bottom edge)
                        bottom_idx = np.where(col > 0)[0]
                        if len(bottom_idx) > 0:
                            bottom_points.append(bottom_idx[-1])
            
            if len(bottom_points) < 3:
                return "neutral"
            
            # Calculate curvature: positive = smile, negative = frown
            # Compare center points to edge points
            center_points = bottom_points[len(bottom_points)//4:3*len(bottom_points)//4]
            edge_points = bottom_points[:len(bottom_points)//4] + bottom_points[3*len(bottom_points)//4:]
            
            if len(center_points) == 0 or len(edge_points) == 0:
                return "neutral"
            
            center_avg = np.mean(center_points)
            edge_avg = np.mean(edge_points)
            
            # Calculate curvature score
            curvature = center_avg - edge_avg
            
            # Thresholds for expression detection
            if curvature > 3:  # Center is higher than edges = smile
                return "happy"
            elif curvature < -3:  # Center is lower than edges = frown
                return "sad"
            else:
                return "neutral"
                
        except Exception as e:
            print(f"❌ Error detecting expression: {e}")
            return "neutral"
    
    def detect_hands(self, frame, gray):
        """Detect hands using improved skin color detection and shape analysis"""
        try:
            # Convert to HSV for skin color detection
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Improved skin color range - more restrictive to avoid objects
            lower_skin = np.array([0, 30, 80], dtype=np.uint8)   # Increased saturation and value minimums
            upper_skin = np.array([25, 255, 255], dtype=np.uint8) # Reduced hue range
            
            # Create skin mask
            skin_mask = cv2.inRange(hsv, lower_skin, upper_skin)
            
            # Apply more aggressive morphological operations to clean up noise
            kernel = np.ones((5, 5), np.uint8)  # Larger kernel
            skin_mask = cv2.morphologyEx(skin_mask, cv2.MORPH_CLOSE, kernel)  # Close gaps
            skin_mask = cv2.erode(skin_mask, kernel, iterations=1)  # Remove small noise
            skin_mask = cv2.dilate(skin_mask, kernel, iterations=2)  # Expand hand regions
            
            # Find contours
            contours, _ = cv2.findContours(skin_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Improved filtering for actual hands
            hand_contours = []
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Increased minimum area threshold to avoid small objects
                if area < 3000:  # Increased from 1000 to 3000
                    continue
                
                # Maximum area threshold to avoid large background regions
                if area > 50000:  # Maximum reasonable hand size
                    continue
                
                # Calculate contour properties
                perimeter = cv2.arcLength(contour, True)
                if perimeter == 0:
                    continue
                
                # Approximate contour to polygon
                epsilon = 0.02 * perimeter
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # Check if it looks like a hand (convex hull analysis)
                hull = cv2.convexHull(contour)
                hull_area = cv2.contourArea(hull)
                
                if hull_area == 0:
                    continue
                
                solidity = float(area) / hull_area
                
                # More restrictive solidity check for hand-like shapes
                if solidity < 0.4 or solidity > 0.9:  # Hand should be moderately solid
                    continue
                
                # Check aspect ratio - hands are typically taller than wide
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(h) / w if w > 0 else 0
                
                # Hands typically have aspect ratio between 0.8 and 2.5
                if aspect_ratio < 0.8 or aspect_ratio > 2.5:
                    continue
                
                # Check for finger-like protrusions (convexity defects)
                try:
                    defects = cv2.convexityDefects(contour, cv2.convexHull(contour, returnPoints=False))
                    if defects is not None:
                        # Count significant defects (potential fingers)
                        defect_count = 0
                        for i in range(defects.shape[0]):
                            s, e, f, d = defects[i, 0]
                            if d > 1000:  # Minimum defect depth
                                defect_count += 1
                        
                        # Hands typically have 3-5 significant defects (fingers)
                        if defect_count < 2 or defect_count > 6:
                            continue
                except:
                    # If convexity defects fail, continue with other checks
                    pass
                
                # Additional check: ensure the contour is not too circular (objects are often circular)
                # Calculate circularity
                circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
                
                # Hands are not very circular, objects often are
                if circularity > 0.7:  # Too circular = likely an object
                    continue
                
                # If all checks pass, this looks like a hand
                hand_contours.append(contour)
            
            # Process detected hands with better logic
            if len(hand_contours) >= 1:
                self.detections['left_hand'] = True
                # Draw left hand with better color
                cv2.drawContours(frame, [hand_contours[0]], -1, (0, 255, 255), 3)
                
                # Add hand label
                x, y, w, h = cv2.boundingRect(hand_contours[0])
                cv2.putText(frame, "Hand", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            else:
                self.detections['left_hand'] = False
                
            if len(hand_contours) >= 2:
                self.detections['right_hand'] = True
                # Draw right hand
                cv2.drawContours(frame, [hand_contours[1]], -1, (255, 255, 0), 3)
                
                # Add hand label
                x, y, w, h = cv2.boundingRect(hand_contours[1])
                cv2.putText(frame, "Hand", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            else:
                self.detections['right_hand'] = False
            
            # Debug visualization
            if hasattr(self, 'debug_mode_var') and self.debug_mode_var.get():
                # Show skin mask in corner for debugging
                mask_resized = cv2.resize(skin_mask, (160, 120))
                mask_colored = cv2.cvtColor(mask_resized, cv2.COLOR_GRAY2BGR)
                
                # Overlay mask in top-right corner
                h, w = mask_colored.shape[:2]
                frame[10:10+h, frame.shape[1]-w-10:frame.shape[1]-10] = mask_colored
                
                # Add debug info
                cv2.putText(frame, f"Contours: {len(contours)}", (10, frame.shape[0]-60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, f"Hands: {len(hand_contours)}", (10, frame.shape[0]-40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, "Debug Mode", (frame.shape[1]-120, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                
        except Exception as e:
            print(f"❌ Error detecting hands: {e}")
            self.detections['left_hand'] = False
            self.detections['right_hand'] = False
    
    def process_gestures(self, frame):
        """Process detected hands for gestures"""
        try:
            if not (self.detections['left_hand'] or self.detections['right_hand']):
                self.detections['gesture'] = None
                return
            
            # Get current time for cooldown check
            current_time = time.time()
            
            # Only process gestures if enough time has passed since last popup
            if current_time - self.last_gesture_time < self.gesture_cooldown:
                # Debug: show remaining cooldown time
                remaining = self.gesture_cooldown - (current_time - self.last_gesture_time)
                if remaining > 0:
                    self.detections['gesture'] = f"Cooldown: {remaining:.1f}s"
                return
            
            # Use the gesture recognizer to detect gestures
            if self.detections['left_hand']:
                # For now, we'll use a simple approach
                # In a full implementation, you'd pass the hand contour to the recognizer
                
                # Only trigger popup if it's a new gesture type or enough time has passed
                new_gesture = 'pointing'
                
                if (new_gesture != self.last_gesture_type or 
                    current_time - self.last_gesture_time > self.gesture_cooldown):
                    
                    # Update detection state
                    self.detections['gesture'] = new_gesture
                    
                    # Trigger popup only if cooldown has passed
                    if current_time - self.last_gesture_time >= self.gesture_cooldown:
                        # Only show popup if enabled in settings
                        if hasattr(self.config, 'gesture_popup_enabled') and self.config.gesture_popup_enabled:
                            self.popup_manager.show_gesture_popup("pointing")
                            print(f"🎯 Gesture detected: {new_gesture} (cooldown: {self.gesture_cooldown}s)")
                        else:
                            print(f"🎯 Gesture detected: {new_gesture} (popups disabled)")
                        
                        self.last_gesture_time = current_time
                        self.last_gesture_type = new_gesture
                    
        except Exception as e:
            print(f"❌ Error processing gestures: {e}")
            self.detections['gesture'] = None
    
    def add_detection_overlays(self, frame):
        """Add detection information overlays to the frame"""
        try:
            y_offset = 30
            
            # Add detection labels
            for detection, value in self.detections.items():
                if detection == 'gesture' and value:
                    cv2.putText(frame, f"Gesture: {value}", (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    y_offset += 40
                elif detection == 'expression' and value:
                    # Show specific expression type
                    expression_color = (0, 255, 0) if value == "neutral" else (0, 255, 255) if value == "happy" else (0, 0, 255)
                    cv2.putText(frame, f"Expression: {value.title()}", (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, expression_color, 2)
                    y_offset += 30
                elif value and detection != 'gesture' and detection != 'expression':
                    cv2.putText(frame, f"{detection.title()}: Detected", (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    y_offset += 30
                    
        except Exception as e:
            print(f"❌ Error adding overlays: {e}")
    
    def update_video_display(self, frame):
        """Update the video display in the UI"""
        try:
            if frame is not None:
                # Convert frame to PhotoImage for tkinter
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                
                # Convert to PhotoImage
                from PIL import Image, ImageTk
                frame_pil = Image.fromarray(frame_resized)
                frame_tk = ImageTk.PhotoImage(frame_pil)
                
                # Update video label
                self.video_label.configure(image=frame_tk, text="")
                self.video_label.image = frame_tk
                
                # Update detection labels
                self.update_detection_labels()
                
        except Exception as e:
            print(f"❌ Error updating video display: {e}")
    
    def update_detection_labels(self):
        """Update the detection status labels"""
        try:
            for key, label in self.detection_labels.items():
                value = self.detections.get(key, False)
                if key == 'gesture':
                    text = value if value else "None"
                elif key == 'expression':
                    text = value.title() if value else "None"
                else:
                    text = "Detected" if value else "Not Detected"
                
                label.configure(text=text)
                
        except Exception as e:
            print(f"❌ Error updating detection labels: {e}")
    
    def update_fps(self):
        """Update FPS counter"""
        try:
            self.fps_counter += 1
            current_time = time.time()
            
            if current_time - self.fps_start_time >= 1.0:
                self.current_fps = self.fps_counter
                self.fps_counter = 0
                self.fps_start_time = current_time
                
                # Update FPS label in main thread
                self.root.after(0, self.fps_label.configure, 
                              {'text': f"FPS: {self.current_fps}"})
                
        except Exception as e:
            print(f"❌ Error updating FPS: {e}")
    
    def change_resolution(self, event=None):
        """Change camera resolution"""
        try:
            resolution_str = self.resolution_var.get()
            width, height = map(int, resolution_str.split('x'))
            self.resolution = (width, height)
            
            if self.cap and self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
                
        except Exception as e:
            print(f"❌ Error changing resolution: {e}")
    
    def change_fps(self, event=None):
        """Change camera FPS"""
        try:
            self.fps = int(self.fps_var.get())
            if self.cap and self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_FPS, self.fps)
                
        except Exception as e:
            print(f"❌ Error changing FPS: {e}")
    
    def apply_settings(self):
        """Apply detection settings"""
        try:
            self.config.detection_confidence = self.confidence_var.get()
            self.config.gesture_sensitivity = self.sensitivity_var.get()
            
            # Update gesture cooldown
            new_cooldown = self.cooldown_var.get()
            if new_cooldown != self.gesture_cooldown:
                self.gesture_cooldown = new_cooldown
                print(f"🎯 Gesture cooldown updated to {new_cooldown} seconds")
            
            # Update gesture popup enabled status
            self.config.gesture_popup_enabled = self.popup_enabled_var.get()
            print(f"🎯 Gesture popups enabled: {self.config.gesture_popup_enabled}")
            
            self.config.save_config()
            
            # Show confirmation
            messagebox.showinfo("Settings Applied", "Detection settings have been updated!")
            
        except Exception as e:
            print(f"❌ Error applying settings: {e}")
            messagebox.showerror("Error", f"Failed to apply settings: {e}")
    
    def toggle_pause(self):
        """Toggle pause/resume of video processing"""
        try:
            if self.running:
                self.running = False
                self.pause_btn.configure(text="▶️ Resume")
            else:
                self.running = True
                self.pause_btn.configure(text="⏸️ Pause")
                self.start_video_processing()
                
        except Exception as e:
            print(f"❌ Error toggling pause: {e}")
    
    def clear_gesture_history(self):
        """Clear the gesture history listbox"""
        try:
            self.gesture_history.delete(0, tk.END)
        except Exception as e:
            print(f"❌ Error clearing gesture history: {e}")
    
    def quit_application(self):
        """Quit the application"""
        try:
            self.running = False
            if self.cap:
                self.cap.release()
            if hasattr(self, 'popup_manager'):
                self.popup_manager.cleanup()
            if self.root:
                self.root.quit()
        except Exception as e:
            print(f"❌ Error quitting application: {e}")
            sys.exit(1)

def main():
    """Main entry point"""
    try:
        # Import PIL for image processing
        from PIL import Image, ImageTk
        
        app = FacialHandTracker()
        app.root.mainloop()
        
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install PIL: pip install Pillow")
    except Exception as e:
        print(f"❌ Application error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
