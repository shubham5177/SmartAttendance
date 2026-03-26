import cv2
import numpy as np
import os
from datetime import datetime

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Load dataset
dataset_path = "dataset"
users = os.listdir(dataset_path)

# Load images into memory
user_faces = {}
for user in users:
    images = []
    for file in os.listdir(f"{dataset_path}/{user}"):
        img = cv2.imread(f"{dataset_path}/{user}/{file}", cv2.IMREAD_GRAYSCALE)
        images.append(img)
    user_faces[user] = images

# Attendance function
def markAttendance(name):
    with open("attendance.csv", "a+") as f:
        f.seek(0)
        data = f.readlines()
        names = [line.split(",")[0] for line in data]
        if name not in names:
            time = datetime.now().strftime("%H:%M:%S")
            f.write(f"{name},{time}\n")

# Compare face using simple mean squared error
def compare_faces(face1, face2):
    face2 = cv2.resize(face2, (face1.shape[1], face1.shape[0]))
    return np.mean((face1 - face2)**2)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face_img = gray[y:y+h, x:x+w]
        name = "Unknown"
        min_score = 1e10

        # Compare with all user faces
        for user, images in user_faces.items():
            for img in images:
                score = compare_faces(face_img, img)
                if score < min_score:
                    min_score = score
                    name = user if min_score < 2000 else "Unknown"  # threshold

        cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
        cv2.putText(frame, name, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

        if name != "Unknown":
            markAttendance(name)

    cv2.imshow("Attendance System", frame)

    if cv2.waitKey(1) == 27:  # Esc to exit
        break

cap.release()
cv2.destroyAllWindows()