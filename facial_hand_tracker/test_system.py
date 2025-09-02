#!/usr/bin/env python3
"""
Test script for the Facial and Hand Tracking System
Run this to verify all components work correctly
"""

import sys
import os
import traceback

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        import cv2
        print(f"✅ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy version: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        from PIL import Image, ImageTk
        print(f"✅ PIL/Pillow imported successfully")
    except ImportError as e:
        print(f"❌ PIL/Pillow import failed: {e}")
        return False
    
    try:
        import tkinter as tk
        print("✅ Tkinter imported successfully")
    except ImportError as e:
        print(f"❌ Tkinter import failed: {e}")
        return False
    
    return True

def test_custom_modules():
    """Test if our custom modules can be imported"""
    print("\n🔍 Testing custom modules...")
    
    try:
        from gesture_recognition import GestureRecognizer
        print("✅ GestureRecognizer imported successfully")
    except ImportError as e:
        print(f"❌ GestureRecognizer import failed: {e}")
        return False
    
    try:
        from popup_manager import PopupManager
        print("✅ PopupManager imported successfully")
    except ImportError as e:
        print(f"❌ PopupManager import failed: {e}")
        return False
    
    try:
        from config import Config
        print("✅ Config imported successfully")
    except ImportError as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    return True

def test_camera():
    """Test if camera can be accessed"""
    print("\n🔍 Testing camera access...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("✅ Camera accessible and can read frames")
                cap.release()
                return True
            else:
                print("❌ Camera opened but cannot read frames")
                cap.release()
                return False
        else:
            print("❌ Camera cannot be opened")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def test_cascades():
    """Test if OpenCV cascades can be loaded"""
    print("\n🔍 Testing cascade loading...")
    
    try:
        import cv2
        
        # Test face cascade
        face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(face_cascade_path)
        if face_cascade.empty():
            print("❌ Face cascade failed to load")
            return False
        print("✅ Face cascade loaded successfully")
        
        # Test eye cascade
        eye_cascade_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
        eye_cascade = cv2.CascadeClassifier(eye_cascade_path)
        if eye_cascade.empty():
            print("❌ Eye cascade failed to load")
            return False
        print("✅ Eye cascade loaded successfully")
        
        # Test mouth cascade
        mouth_cascade_path = cv2.data.haarcascades + 'haarcascade_smile.xml'
        mouth_cascade = cv2.CascadeClassifier(mouth_cascade_path)
        if mouth_cascade.empty():
            print("❌ Mouth cascade failed to load")
            return False
        print("✅ Mouth cascade loaded successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Cascade test failed: {e}")
        return False

def test_components():
    """Test if components can be instantiated"""
    print("\n🔍 Testing component instantiation...")
    
    try:
        from config import Config
        config = Config()
        print("✅ Config component created successfully")
    except Exception as e:
        print(f"❌ Config component creation failed: {e}")
        return False
    
    try:
        from gesture_recognition import GestureRecognizer
        recognizer = GestureRecognizer()
        print("✅ GestureRecognizer component created successfully")
    except Exception as e:
        print(f"❌ GestureRecognizer component creation failed: {e}")
        return False
    
    try:
        from popup_manager import PopupManager
        popup_manager = PopupManager()
        print("✅ PopupManager component created successfully")
        popup_manager.cleanup()
    except Exception as e:
        print(f"❌ PopupManager component creation failed: {e}")
        return False
    
    return True

def main():
    """Main test function"""
    print("🎯 Facial and Hand Tracking System - Component Test")
    print("=" * 60)
    
    tests = [
        ("Module Imports", test_imports),
        ("Custom Modules", test_custom_modules),
        ("Camera Access", test_camera),
        ("Cascade Loading", test_cascades),
        ("Component Creation", test_components)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to run.")
        print("\n🚀 You can now run the main application with:")
        print("   python main.py")
        print("   or")
        print("   python ../run_advanced_tracker.py")
        return True
    else:
        print("⚠️ Some tests failed. Please fix the issues before running the main application.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
