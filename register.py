
import cv2
import os
import time
import sys

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Get name from command line argument or input
if len(sys.argv) > 1:
    name = sys.argv[1]
else:
    name = input("Enter your name: ")

user_folder = f"dataset/{name}"

if not os.path.exists(user_folder):
    os.makedirs(user_folder)


cap = cv2.VideoCapture(0)
count = 0

# Show countdown before capturing
for i in range(5, 0, -1):
    ret, frame = cap.read()
    if not ret:
        continue
    countdown_text = f"Capturing in {i}..."
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, countdown_text, (50, 50), font, 1.5, (0, 0, 255), 3, cv2.LINE_AA)
    cv2.imshow("Register Face", frame)
    cv2.waitKey(1000)
    time.sleep(1)

cv2.destroyWindow("Register Face")


while True:
    ret, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    # Draw registration overlay with user name and progress
    cv2.putText(frame, f"Registering: {name}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(frame, f"Captured: {count}/30", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

    for (x, y, w, h) in faces:
        count += 1
        face_img = gray[y:y+h, x:x+w]
        cv2.imwrite(f"{user_folder}/{count}.jpg", face_img)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

    cv2.imshow("Register Face", frame)

    if cv2.waitKey(10) == 27 or count >= 30:  # Press Esc or capture 30 images
        break

cap.release()
cv2.destroyAllWindows()

# Persist the newly registered user in the attendance database
try:
    import sqlite3
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT UNIQUE, status TEXT DEFAULT 'Active')")
    c.execute("INSERT OR IGNORE INTO employees (name, status) VALUES (?, 'Active')", (name,))
    conn.commit()
    conn.close()
except Exception:
    pass
print(f"Saved {count} images for {name}")