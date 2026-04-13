import cv2
import numpy as np
from PIL import Image
import os
import json

path = 'dataset'

recognizer = cv2.face.LBPHFaceRecognizer_create()
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def getImagesAndLabels(path):
    faceSamples = []
    ids = []
    label_ids = {}
    current_id = 0

    for root, _, files in os.walk(path):
        if root == path:
            continue

        label = os.path.basename(root)
        if label not in label_ids:
            label_ids[label] = current_id
            current_id += 1

        for file in files:
            if not file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                continue

            imagePath = os.path.join(root, file)
            try:
                img = Image.open(imagePath).convert('L')
            except Exception:
                continue

            img_numpy = np.array(img, 'uint8')
            faces = detector.detectMultiScale(img_numpy)

            for (x, y, w, h) in faces:
                faceSamples.append(img_numpy[y:y+h, x:x+w])
                ids.append(label_ids[label])

    return faceSamples, ids, label_ids


faces, ids, label_ids = getImagesAndLabels(path)

if len(faces) == 0:
    raise RuntimeError('No faces found in dataset. Ensure images are stored inside class folders under "dataset".')

recognizer.train(faces, np.array(ids))
recognizer.save('trainer.yml')

with open('labels.json', 'w', encoding='utf-8') as f:
    json.dump(label_ids, f, indent=2, ensure_ascii=False)

print(f"Training Complete. {len(label_ids)} labels saved.")
print("Saved trainer.yml and labels.json")