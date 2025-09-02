import cv2
import sys
import os

def load_cascade(cascade_path, name):
    """Load a cascade classifier with error handling"""
    cascade = cv2.CascadeClassifier(cascade_path)
    if cascade.empty():
        print(f"Error: Could not load {name} cascade from {cascade_path}")
        return None
    print(f"Successfully loaded {name} cascade")
    return cascade

# Load Haar cascades with error handling
face_cascade = load_cascade(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml', 'face')
eye_cascade = load_cascade(cv2.data.haarcascades + 'haarcascade_eye.xml', 'eye')

# Check if required cascades are loaded
if face_cascade is None or eye_cascade is None:
    print("Error: Required cascade files could not be loaded. Exiting.")
    sys.exit(1)

# Try to load hand cascade (optional)
hand_cascade = None
hand_cascade_path = 'palm.xml'
if os.path.exists(hand_cascade_path):
    hand_cascade = load_cascade(hand_cascade_path, 'hand')
    if hand_cascade is None:
        print("Warning: Hand detection will be disabled")
else:
    print(f"Warning: {hand_cascade_path} not found. Hand detection will be disabled.")

# Open webcam
cap = cv2.VideoCapture(0)

# Check if webcam is accessible
if not cap.isOpened():
    print("Error: Could not open webcam. Please check if your webcam is connected and accessible.")
    sys.exit(1)

print("Webcam opened successfully. Press 'q' to exit.")

while True:
    ret, frame = cap.read()
    
    # Check if frame was successfully captured
    if not ret:
        print("Error: Could not read frame from webcam")
        break
    
    # Check if frame is valid
    if frame is None:
        print("Error: Invalid frame received")
        continue
    
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

        # Detect eyes inside the face
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]
        eyes = eye_cascade.detectMultiScale(roi_gray)
        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)

    # Detect hands (only if hand_cascade is available)
    if hand_cascade is not None:
        hands = hand_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in hands:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 2)

    # Display the frame
    cv2.imshow("Face & Hand Detection", frame)

    # Press 'q' to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clean up
cap.release()
cv2.destroyAllWindows()
print("Application closed successfully.")
