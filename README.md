# 🎯 Advanced Facial & Hand Tracking System

A comprehensive Python application that tracks facial movements, hand gestures, and provides real-time detection feedback with a beautiful user interface, built using OpenCV cascades for reliable detection.

## ✨ Features

### 🎭 Facial Movement Tracking
- **Real-time Face Detection** - Tracks faces using OpenCV Haar cascades
- **Eye Detection** - Monitors left and right eyes within detected faces
- **Mouth Detection** - Tracks lip movements and expressions
- **Head Movement** - Basic head direction detection
- **Facial Expressions** - Simple expression recognition

### ✋ Hand Gesture Recognition
- **Dual Hand Tracking** - Supports both left and right hand detection
- **Advanced Gesture Recognition** - 6 different hand poses:
  - ✋ **Open Palm** - All fingers extended
  - 👊 **Closed Fist** - All fingers closed
  - ☝️ **Pointing** - Index finger extended (triggers "ONE DETECTED!" popup)
  - ✌️ **Peace Sign** - V-sign gesture
  - 👍 **Thumbs Up** - Thumb extended upward
  - 👌 **OK Sign** - Thumb and index finger circle
- **Skin Color Detection** - Advanced hand detection using HSV color space
- **Gesture Confidence Scoring** - Reliable detection with configurable thresholds

### 🎨 Interactive Popup System
- **Beautiful Animated Popups** - Color-coded popups for each gesture
- **Sound Notifications** - System sound integration
- **Customizable Messages** - Configurable popup content
- **Auto-dismiss** - Popups automatically close after 5 seconds
- **Gesture-specific Popups** - Different popups for different gestures

### ⚙️ Advanced Configuration
- **Real-time Settings** - Adjust detection confidence and sensitivity
- **Camera Controls** - Resolution and FPS selection
- **Gesture Mapping** - Customize popup messages and actions
- **Export/Import** - Save and load custom configurations
- **Validation** - Configuration validation and error checking

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r facial_hand_tracker/requirements.txt
```

### 2. Test the System
```bash
cd facial_hand_tracker
python test_system.py
```

### 3. Run the Application
```bash
# From project root
python run_advanced_tracker.py

# Or from the tracker directory
cd facial_hand_tracker
python main.py
```

## 🎮 How to Use

### Basic Operation
1. **Start the application** - A comprehensive UI will open with three panels
2. **Show your face** - Position yourself in front of the camera
3. **Use hand gestures** - Try different hand poses to see detection
4. **Watch for popups** - Gesture detection triggers beautiful popup notifications
5. **Adjust settings** - Use the left panel to customize detection parameters
6. **Exit** - Press 'q' in the camera window or use the quit button

### Gesture Guide
| Gesture | Description | Popup Message |
|---------|-------------|---------------|
| ☝️ **Pointing** | Index finger extended | "ONE DETECTED!" |
| ✋ **Open Palm** | All fingers extended | "OPEN PALM DETECTED!" |
| 👊 **Fist** | All fingers closed | "FIST DETECTED!" |
| ✌️ **Peace Sign** | V-sign gesture | "PEACE SIGN DETECTED!" |
| 👍 **Thumbs Up** | Thumb extended | "THUMBS UP DETECTED!" |
| 👌 **OK Sign** | Thumb-index circle | "OK SIGN DETECTED!" |

### UI Layout
- **Left Panel**: Camera controls, detection settings, and instructions
- **Center Panel**: Live camera feed with detection overlays
- **Right Panel**: Real-time detection status and gesture history

## 🔧 Technical Details

### Dependencies
- **OpenCV** - Computer vision and webcam handling
- **NumPy** - Numerical computations and array operations
- **PIL (Pillow)** - Image processing for UI display
- **Tkinter** - User interface (built into Python)

### Detection Methods
- **Face Detection**: Haar cascade classifier (`haarcascade_frontalface_default.xml`)
- **Eye Detection**: Haar cascade classifier (`haarcascade_eye.xml`)
- **Mouth Detection**: Haar cascade classifier (`haarcascade_smile.xml`)
- **Hand Detection**: Skin color detection in HSV space + contour analysis

### Performance Features
- **Multi-threading** - UI and video processing run separately
- **Configurable FPS** - 15, 30, or 60 FPS options
- **Resolution Options** - 640x480, 1280x720, 1920x1080
- **Real-time Processing** - Optimized for smooth performance

### Architecture
- **Modular Design** - Separate modules for different functionalities
- **Configuration Management** - JSON-based configuration system
- **Error Handling** - Comprehensive error handling and user feedback
- **Resource Management** - Proper cleanup and memory management

## 📁 Project Structure

```
PyGye/
├── facial_hand_tracker/
│   ├── main.py                 # Main application file
│   ├── gesture_recognition.py  # Hand gesture detection engine
│   ├── popup_manager.py        # Popup system and UI management
│   ├── config.py              # Configuration management
│   ├── test_system.py         # Component testing script
│   ├── requirements.txt        # Python dependencies
│   └── README.md              # Detailed documentation
├── run_advanced_tracker.py     # Easy launcher script
└── README.md                  # This file
```

## ⚙️ Configuration

### Detection Settings
- **Detection Confidence**: 0.1 - 1.0 (default: 0.7)
- **Gesture Sensitivity**: 0.1 - 2.0 (default: 1.0)
- **Face Detection Scale**: 1.1 (default)
- **Eye Detection Scale**: 1.1 (default)
- **Mouth Detection Scale**: 1.1 (default)

### Camera Settings
- **Resolution**: 640x480, 1280x720, 1920x1080
- **FPS**: 15, 30, 60
- **Auto-adjust**: Enable/disable automatic camera adjustment

### Gesture Customization
Each gesture can be customized with:
- **Action**: Type of response (popup, sound, etc.)
- **Message**: Custom popup message
- **Sound**: Enable/disable sound notifications
- **Color**: Custom popup color scheme

## 🐛 Troubleshooting

### Common Issues

1. **Camera not accessible**
   - Ensure webcam is connected and not in use by other applications
   - Check webcam permissions in your OS
   - Try different camera indices (0, 1, 2)

2. **Dependencies missing**
   - Run: `pip install -r facial_hand_tracker/requirements.txt`
   - Ensure Python 3.7+ is installed
   - Check for PIL/Pillow installation

3. **Performance issues**
   - Lower resolution or FPS settings
   - Close other applications using the webcam
   - Ensure good lighting conditions
   - Check if your webcam supports selected settings

4. **Detection accuracy**
   - Adjust detection confidence and sensitivity
   - Ensure good lighting and clear background
   - Position face and hands clearly in camera view
   - Check camera focus and positioning

5. **Import errors**
   - Run the test script: `python facial_hand_tracker/test_system.py`
   - Ensure all files are in the correct directory structure
   - Check Python path and working directory

### Performance Tips

- **Good lighting** improves detection accuracy significantly
- **Clear background** reduces false detections
- **Stable hand position** for better gesture recognition
- **Face clearly visible** for optimal facial tracking
- **Adjust settings** based on your environment and needs

### Testing and Debugging

1. **Run component test first:**
   ```bash
   cd facial_hand_tracker
   python test_system.py
   ```

2. **Check system requirements:**
   - Python 3.7 or higher
   - Webcam access
   - Sufficient RAM (2GB+)
   - Good lighting conditions

3. **Common error messages:**
   - "Camera cannot be opened" → Check webcam connection and permissions
   - "Cascade failed to load" → Reinstall OpenCV
   - "Import error" → Check file paths and dependencies

## 🔮 Advanced Features

### Gesture Sequence Recognition
- Tracks gesture history for pattern recognition
- Configurable gesture cooldown to prevent spam
- Most common gesture detection in time windows

### Fine Pattern Detection
- Micro-movement tracking
- Subtle gesture recognition
- Customizable sensitivity settings

### Custom Gesture Training
- Extensible gesture recognition system
- Easy addition of new gesture types
- Configurable confidence thresholds

## 📝 Development

### Adding New Gestures
1. Add gesture detection function to `GestureRecognizer`
2. Update gesture configuration in `Config`
3. Add popup configuration in `PopupManager`
4. Test and adjust confidence thresholds

### Customizing Popups
1. Modify `popup_config` in `PopupManager`
2. Add new gesture types and messages
3. Customize colors and icons
4. Adjust animation and timing

### Extending Detection
1. Add new cascade files for additional features
2. Implement new detection algorithms
3. Integrate with external libraries
4. Add machine learning models

## 🧪 Testing

### Component Testing
```bash
cd facial_hand_tracker
python test_system.py
```

### Manual Testing
1. **Camera Test**: Verify webcam access and frame capture
2. **Detection Test**: Check face, eye, and mouth detection
3. **Gesture Test**: Test all hand gestures and popups
4. **UI Test**: Verify all controls and settings work
5. **Performance Test**: Check FPS and responsiveness

### Test Results
- ✅ **All tests passed**: System is ready to run
- ⚠️ **Some tests failed**: Check error messages and fix issues
- ❌ **Critical failures**: Review dependencies and file structure

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the system!

### Development Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run tests: `python test_system.py`
4. Make changes and test thoroughly
5. Submit pull request with detailed description

---

**Happy Tracking! 🎯✨**

*Built with ❤️ using OpenCV and Python*

## 🚨 Quick Troubleshooting

If you encounter issues:

1. **Run the test script first:**
   ```bash
   python facial_hand_tracker/test_system.py
   ```

2. **Check dependencies:**
   ```bash
   pip install -r facial_hand_tracker/requirements.txt
   ```

3. **Verify file structure:**
   - Ensure all files are in the `facial_hand_tracker/` directory
   - Check that you're running from the project root

4. **Common solutions:**
   - Restart your computer (fixes webcam permission issues)
   - Update OpenCV: `pip install --upgrade opencv-python`
   - Check webcam in other applications first
   - Ensure good lighting conditions
