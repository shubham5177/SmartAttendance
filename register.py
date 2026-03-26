import cv2
import os

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

name = input("Enter your name: ")
user_folder = f"dataset/{name}"

if not os.path.exists(user_folder):
    os.makedirs(user_folder)

cap = cv2.VideoCapture(0)
count = 0

while True:
    ret, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        count += 1
        face_img = gray[y:y+h, x:x+w]
        cv2.imwrite(f"{user_folder}/{count}.jpg", face_img)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

    cv2.imshow("Register Face", frame)

    if cv2.waitKey(1) == 27 or count >= 30:  # Press Esc or capture 30 images
        break

cap.release()
cv2.destroyAllWindows()
print(f"Saved {count} images for {name}")