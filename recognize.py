import cv2
import numpy as np
import os
from datetime import datetime, timedelta
import requests
import logging
from collections import defaultdict
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('recognition.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# API Configuration
API_URL = "http://localhost:5000"
MARK_ATTENDANCE_ENDPOINT = f"{API_URL}/api/mark-attendance"

# Face recognition settings
FACE_THRESHOLD = 2000  # Lower is better match
CONFIDENCE_THRESHOLD = 0.85  # Confidence level for marking attendance

# Track marked attendance to prevent duplicates (name: timestamp)
marked_attendance = {}
ATTENDANCE_COOLDOWN = 300  # 5 minutes between marking same person

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Load trained user faces
dataset_path = "dataset"
users = os.listdir(dataset_path)

user_faces = {}
for user in users:
    images = []
    user_dir = os.path.join(dataset_path, user)
    if os.path.isdir(user_dir):
        for file in os.listdir(user_dir):
            img_path = os.path.join(user_dir, file)
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is not None:
                images.append(img)
        if images:
            user_faces[user] = images
            logger.info(f"Loaded {len(images)} images for {user}")

logger.info(f"Total trained users: {len(user_faces)}")

def compare_faces(face1, face2):
    """Compare two face images and return similarity score"""
    face2 = cv2.resize(face2, (face1.shape[1], face1.shape[0]))
    return np.mean((face1 - face2)**2)

def markAttendanceAPI(name):
    """Mark attendance via Flask API"""
    try:
        # Check if already marked within cooldown period
        if name in marked_attendance:
            last_marked = marked_attendance[name]
            if datetime.now() - last_marked < timedelta(seconds=ATTENDANCE_COOLDOWN):
                logger.debug(f"{name} already marked recently (cooldown active)")
                return False
        
        # Call API to mark attendance
        payload = {"name": name}
        response = requests.post(MARK_ATTENDANCE_ENDPOINT, json=payload, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                marked_attendance[name] = datetime.now()
                logger.info(f"✓ Attendance marked for {name}")
                return True
            else:
                logger.warning(f"API returned: {data.get('message')}")
                return False
        else:
            logger.error(f"API Error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        logger.error("Could not connect to API. Is Flask server running?")
        return False
    except Exception as e:
        logger.error(f"Error marking attendance: {str(e)}")
        return False

def recognize_face(face_img):
    """Recognize a face and return (name, confidence)"""
    best_name = "Unknown"
    best_score = 1e10
    scores = defaultdict(list)

    # Compare with all user faces
    for user, images in user_faces.items():
        for img in images:
            score = compare_faces(face_img, img)
            scores[user].append(score)

    # Calculate average score for each user
    if scores:
        user_avg_scores = {user: np.mean(user_scores) for user, user_scores in scores.items()}
        best_user = min(user_avg_scores, key=user_avg_scores.get)
        best_score = user_avg_scores[best_user]
        
        if best_score < FACE_THRESHOLD:
            best_name = best_user
            # Calculate confidence (1 - normalized score)
            confidence = max(0, 1 - (best_score / FACE_THRESHOLD))
        else:
            confidence = 0

    return best_name, confidence

# Start camera feed
logger.info("Starting face recognition system...")

# Try to open camera with multiple device numbers
camera_device = None
for device_id in range(5):
    logger.info(f"Trying camera device {device_id}...")
    cap = cv2.VideoCapture(device_id)
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for faster processing
    
    if cap.isOpened():
        # Verify we can read a frame
        ret, test_frame = cap.read()
        if ret and test_frame is not None:
            camera_device = device_id
            logger.info(f"✓ Camera device {device_id} opened successfully!")
            logger.info(f"  Resolution: {test_frame.shape[1]}x{test_frame.shape[0]}")
            break
        else:
            logger.debug(f"Device {device_id} opened but cannot read frames")
            cap.release()
    else:
        logger.debug(f"Device {device_id} not accessible")

if camera_device is None:
    logger.error("✗ Cannot access any camera device (0-4)")
    logger.error("Please check:")
    logger.error("  1. Camera permissions in Windows Settings → Privacy → Camera")
    logger.error("  2. Close other apps using camera (Zoom, Teams, etc.)")
    logger.error("  3. Run: python test_camera.py for detailed diagnostics")
    exit(1)

# Reopen with the working device (already opened above)
cap = cv2.VideoCapture(camera_device)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

logger.info(f"✓ Camera opened successfully on device {camera_device}")
logger.info("✓ Press ESC to exit...")

frame_count = 0
recognition_interval = 3  # Process every 3rd frame for performance
failed_frames = 0
max_failed_frames = 10

try:
    while True:
        ret, frame = cap.read()
        
        if not ret or frame is None:
            failed_frames += 1
            if failed_frames >= max_failed_frames:
                logger.error(f"Failed to read {failed_frames} consecutive frames. Camera may have been disconnected.")
                break
            continue
        
        failed_frames = 0  # Reset counter on successful read
        frame_count += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            
            # Recognize face
            name, confidence = recognize_face(face_img)
            
            # Determine color and text
            if name != "Unknown" and confidence > CONFIDENCE_THRESHOLD:
                color = (0, 255, 0)  # Green for recognized
                display_text = f"{name} ({confidence:.0%})"
                
                # Mark attendance automatically if not marked recently
                if frame_count % recognition_interval == 0:  # Mark once per interval
                    markAttendanceAPI(name)
            else:
                color = (0, 165, 255)  # Orange for low confidence
                display_text = f"Unknown ({confidence:.0%})" if name != "Unknown" else "Unknown"

            # Draw rectangle and label
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, display_text, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # Display frame info
        cv2.putText(frame, f"Trained Users: {len(user_faces)}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "Press ESC to exit", (10, frame.shape[0]-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        # Show frame
        cv2.imshow("Attendance System - Face Recognition", frame)

        # Check for ESC key
        key = cv2.waitKey(1)
        if key == 27:  # ESC key
            logger.info("Exiting application...")
            break

except KeyboardInterrupt:
    logger.info("Interrupted by user")
except Exception as e:
    logger.error(f"Error during recognition: {str(e)}")
finally:
    cap.release()
    cv2.destroyAllWindows()
    logger.info("Face recognition system stopped")