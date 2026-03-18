from typing import List, Dict
import cv2
import numpy as np
from PIL import Image

def detect_faces(img: Image.Image) -> List[Dict]:
    cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30,30))
    return [{"type": "face", "bbox": [int(x), int(y), int(x+w), int(y+h)]} for (x, y, w, h) in faces]
