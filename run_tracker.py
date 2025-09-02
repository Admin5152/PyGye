#!/usr/bin/env python3
"""
Gesture Tracker Launcher
Run this script to start the enhanced facial and hand tracking system.
"""

import sys
import os

def main():
    print("🎯 Gesture & Facial Tracking System")
    print("=" * 40)
    
    # Check if required files exist
    tracker_path = "FaceHandTracker/enhanced_tracker.py"
    if not os.path.exists(tracker_path):
        print(f"❌ Error: {tracker_path} not found!")
        print("Please make sure you're running this from the project root directory.")
        return
    
    # Check dependencies
    try:
        import cv2
        import mediapipe
        import numpy
        print("✅ All dependencies are available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return
    
    print("🚀 Starting gesture tracker...")
    print("📱 A separate UI window will open showing detection status")
    print("📷 Camera window will show real-time tracking")
    print("💡 Press 'q' in camera window to exit")
    print("-" * 40)
    
    # Import and run the tracker
    try:
        sys.path.append('FaceHandTracker')
        from enhanced_tracker import GestureTracker
        
        tracker = GestureTracker()
        tracker.run()
        
    except Exception as e:
        print(f"❌ Error running tracker: {e}")
        print("💡 Make sure your webcam is connected and accessible")

if __name__ == "__main__":
    main()
