#!/usr/bin/env python3
"""
Advanced Facial and Hand Tracking System Launcher
Run this script to start the comprehensive tracking application.
"""

import sys
import os
import traceback

def check_dependencies():
    """Check if all required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    try:
        import cv2
        print(f"✅ OpenCV {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV not found: {e}")
        print("   Install with: pip install opencv-python")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy not found: {e}")
        print("   Install with: pip install numpy")
        return False
    
    try:
        from PIL import Image, ImageTk
        print("✅ PIL/Pillow")
    except ImportError as e:
        print(f"❌ PIL/Pillow not found: {e}")
        print("   Install with: pip install Pillow")
        return False
    
    return True

def check_files():
    """Check if all required files exist"""
    print("\n🔍 Checking required files...")
    
    required_files = [
        "facial_hand_tracker/main.py",
        "facial_hand_tracker/gesture_recognition.py",
        "facial_hand_tracker/popup_manager.py",
        "facial_hand_tracker/config.py"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - NOT FOUND")
            return False
    
    return True

def test_components():
    """Test if components can be imported and instantiated"""
    print("\n🔍 Testing components...")
    
    try:
        sys.path.append('facial_hand_tracker')
        
        # Test imports
        from main import FacialHandTracker
        print("✅ Main application imported")
        
        from gesture_recognition import GestureRecognizer
        print("✅ Gesture recognition imported")
        
        from popup_manager import PopupManager
        print("✅ Popup manager imported")
        
        from config import Config
        print("✅ Configuration imported")
        
        # Test instantiation
        config = Config()
        print("✅ Configuration created")
        
        recognizer = GestureRecognizer()
        print("✅ Gesture recognizer created")
        
        popup_manager = PopupManager()
        print("✅ Popup manager created")
        popup_manager.cleanup()
        
        return True
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Main launcher function"""
    print("🎯 Advanced Facial & Hand Tracking System")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install missing packages.")
        print("Run: pip install -r facial_hand_tracker/requirements.txt")
        return False
    
    # Check files
    if not check_files():
        print("\n❌ File check failed. Please ensure all files are present.")
        return False
    
    # Test components
    if not test_components():
        print("\n❌ Component test failed. Please check the error messages above.")
        return False
    
    print("\n🚀 All checks passed! Starting tracking system...")
    print("📱 A comprehensive UI will open with:")
    print("   • Real-time camera feed")
    print("   • Facial landmark detection")
    print("   • Hand gesture recognition")
    print("   • Interactive popup system")
    print("   • Configurable settings")
    print("💡 Press 'q' in camera window to exit")
    print("-" * 50)
    
    # Import and run the tracker
    try:
        sys.path.append('facial_hand_tracker')
        from main import FacialHandTracker
        
        app = FacialHandTracker()
        app.root.mainloop()
        
        return True
        
    except Exception as e:
        print(f"❌ Error running tracker: {e}")
        print("💡 Make sure your webcam is connected and accessible")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Application failed to start. Please check the error messages above.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⚠️ Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        sys.exit(1)
