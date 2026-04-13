import cv2
import numpy as np
import os
import sqlite3
from datetime import datetime
from threading import Thread
import time

# Face Recognition Module for Web Integration

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
dataset_path = "dataset"

class FaceRecognitionEngine:
    def __init__(self):
        self.user_faces = {}
        self.load_faces()
        
    def load_faces(self):
        """Load all trained faces from dataset"""
        users = os.listdir(dataset_path)
        for user in users:
            images = []
            user_path = os.path.join(dataset_path, user)
            if os.path.isdir(user_path):
                for file in os.listdir(user_path):
                    try:
                        img = cv2.imread(os.path.join(user_path, file), cv2.IMREAD_GRAYSCALE)
                        if img is not None:
                            images.append(img)
                    except:
                        pass
                if images:
                    self.user_faces[user] = images
        print(f"Loaded faces for {len(self.user_faces)} users")
    
    def compare_faces(self, face1, face2):
        """Compare two face images"""
        face2 = cv2.resize(face2, (face1.shape[1], face1.shape[0]))
        return np.mean((face1.astype(float) - face2.astype(float))**2)
    
    def recognize_face(self, face_img, threshold=5000):
        """Recognize face and return matched name"""
        best_match = "Unknown"
        best_score = float('inf')
        
        for user, images in self.user_faces.items():
            for img in images:
                score = self.compare_faces(face_img, img)
                if score < best_score:
                    best_score = score
                    best_match = user
        
        if best_score > threshold:
            return "Unknown"
        return best_match
    
    def mark_attendance_db(self, name):
        """Mark attendance in database"""
        if name == "Unknown":
            return False
        
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        now = datetime.now().strftime("%H:%M:%S")
        
        # Check if already marked
        c.execute("SELECT id FROM attendance WHERE name=? AND date=? AND status='Present'", (name, today))
        if c.fetchone():
            conn.close()
            return False
        
        # Ensure employee exists
        c.execute("INSERT OR IGNORE INTO employees (name, status) VALUES (?, 'Active')", (name,))
        c.execute("SELECT id FROM employees WHERE name=?", (name,))
        result = c.fetchone()
        if not result:
            conn.close()
            return False
        emp_id = result[0]
        
        # Mark attendance
        c.execute("INSERT INTO attendance (employee_id, name, date, time, status) VALUES (?, ?, ?, ?, 'Present')",
                (emp_id, name, today, now))
        conn.commit()
        conn.close()
        return True

def start_face_recognition_camera():
    """Start real-time face recognition from camera"""
    engine = FaceRecognitionEngine()
    cap = cv2.VideoCapture(0)
    
    marked_today = set()
    
    print("Starting face recognition... Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            name = engine.recognize_face(face_img)
            
            # Mark attendance if recognized and not already marked today
            if name != "Unknown" and name not in marked_today:
                engine.mark_attendance_db(name)
                marked_today.add(name)
                print(f"✓ Attendance marked for: {name}")
            
            # Draw rectangle and name
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        
        cv2.imshow('Face Recognition Attendance', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    start_face_recognition_camera()
