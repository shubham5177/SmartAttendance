"""
Direct Face Recognition Test
Run this to test face recognition without using Flask/web interface
Useful for debugging camera and recognition issues
"""

import cv2
import numpy as np
import os
import sys
from datetime import datetime

print("=" * 70)
print("FACE RECOGNITION DIRECT TEST")
print("=" * 70)

# Load trained faces
print("\n[1] Loading trained faces...")
dataset_path = "dataset"
if not os.path.exists(dataset_path):
    print(f"✗ ERROR: {dataset_path} folder not found!")
    print("Please register faces first:")
    print("  1. Run Flask: python app.py")
    print("  2. Click 'Register Face' on dashboard")
    sys.exit(1)

users = os.listdir(dataset_path)
user_faces = {}

for user in users:
    user_dir = os.path.join(dataset_path, user)
    if os.path.isdir(user_dir):
        images = []
        for file in os.listdir(user_dir):
            img_path = os.path.join(user_dir, file)
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is not None:
                images.append(img)
        if images:
            user_faces[user] = images
            print(f"  ✓ {user}: {len(images)} images")

if not user_faces:
    print("✗ No trained faces found!")
    sys.exit(1)

print(f"\n✓ Total users trained: {len(user_faces)}")

# Load face detector
print("\n[2] Loading face detector...")
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
if face_cascade.empty():
    print("✗ Cannot load face detector!")
    sys.exit(1)
print("✓ Face detector loaded")

# Open camera
print("\n[3] Opening camera...")
for device_id in range(5):
    cap = cv2.VideoCapture(device_id)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    if cap.isOpened():
        ret, test_frame = cap.read()
        if ret and test_frame is not None:
            print(f"✓ Camera opened on device {device_id}")
            print(f"  Resolution: {test_frame.shape[1]}x{test_frame.shape[0]}")
            break
        else:
            cap.release()
    else:
        if device_id == 4:
            print("✗ Cannot open any camera device!")
            print("\nTroubleshooting:")
            print("  1. Check camera is connected")
            print("  2. Close Zoom/Teams/Discord (using camera)")
            print("  3. Enable camera in Windows Settings → Privacy")
            print("  4. Run: python test_camera.py")
            sys.exit(1)

def compare_faces(face1, face2):
    """Compare two face images"""
    face2 = cv2.resize(face2, (face1.shape[1], face1.shape[0]))
    return np.mean((face1 - face2)**2)

def recognize_face(face_img):
    """Recognize a single face"""
    best_name = "Unknown"
    best_score = 1e10
    
    for user, images in user_faces.items():
        for img in images:
            score = compare_faces(face_img, img)
            if score < best_score:
                best_score = score
                best_name = user if score < 2000 else "Unknown"
    
    # Calculate confidence
    confidence = max(0, 1 - (best_score / 2000)) if best_score < 2000 else 0
    return best_name, confidence, best_score

# Start recognition
print("\n[4] Starting face recognition...")
print("-" * 70)
print("Controls:")
print("  • Space: Take a test photo")
print("  • ESC: Exit")
print("-" * 70)
print("\nStanding by...\n")

frame_count = 0
recognized_faces = {}

try:
    while True:
        ret, frame = cap.read()
        
        if not ret or frame is None:
            print("✗ Cannot read from camera")
            break
        
        frame_count += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        # Draw detected faces
        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            
            # Recognize face
            name, confidence, score = recognize_face(face_img)
            
            # Determine color and label
            if name != "Unknown" and confidence > 0.85:
                color = (0, 255, 0)  # Green
                label = f"{name} ({confidence:.0%})"
                if name not in recognized_faces:
                    recognized_faces[name] = 0
                recognized_faces[name] += 1
            else:
                color = (0, 165, 255)  # Orange
                label = f"Unknown ({confidence:.0%})"
            
            # Draw rectangle and label
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Add info text
        cv2.putText(frame, f"Frame: {frame_count}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Faces detected: {len(faces)}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "Press SPACE for test, ESC to exit", (10, frame.shape[0]-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Display
        cv2.imshow("Face Recognition Test", frame)
        
        # Key handling
        key = cv2.waitKey(1)
        if key == 27:  # ESC
            break
        elif key == 32:  # SPACE
            if len(faces) > 0:
                print(f"\n✓ Test photo taken ({frame_count} frames)")
                for i, (x, y, w, h) in enumerate(faces):
                    face_img = gray[y:y+h, x:x+w]
                    name, confidence, score = recognize_face(face_img)
                    print(f"  Face {i+1}: {name} ({confidence:.0%}) - Score: {score:.2f}")
            else:
                print("\n✗ No faces detected in this frame!")

except KeyboardInterrupt:
    print("\n\nInterrupted by user")

finally:
    cap.release()
    cv2.destroyAllWindows()

# Summary
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"Total frames processed: {frame_count}")
print(f"\nRecognized faces:")
if recognized_faces:
    for name, count in sorted(recognized_faces.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {name}: {count} detections")
else:
    print("  (None detected)")

print("\n" + "=" * 70)
print("RESULTS:")
print("=" * 70)

if len(faces) == 0:
    print("✗ No faces detected")
    print("\nTroubleshooting:")
    print("  1. Stand in front of camera")
    print("  2. Ensure good lighting")
    print("  3. Position face in center")
    print("  4. Try re-registering (different angles)")
elif recognized_faces:
    print("✓ Face recognition working!")
    print("✓ Ready to use camera attendance")
else:
    print("⚠ Faces detected but none recognized")
    print("\nTroubleshooting:")
    print("  1. Make sure faces are registered")
    print("  2. Try re-registering with better lighting")
    print("  3. Ensure similar angle to camera")
    print("  4. Check confidence level in test output")

print("\nNext steps:")
print("  1. Run Flask: python app.py")
print("  2. Open: http://localhost:5000")
print("  3. Click: 'Camera Attendance'")
print("  4. Click: 'Start Face Recognition'")
print("\n" + "=" * 70)
