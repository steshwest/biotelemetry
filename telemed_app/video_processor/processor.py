import cv2
import numpy as np

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 1. Configure the options (You will need to download the detector model bundle file)
base_options = python.BaseOptions(model_asset_path='blaze_face_short_range.tflite')
options = vision.FaceDetectorOptions(base_options=base_options)

# 2. Create the detector
with vision.FaceDetector.create_from_options(options) as detector:
    # 3. Load your frame/image using MediaPipe's Image wrapper
    # (Assuming 'frame' is a NumPy array from OpenCV)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    
    # 4. Perform detection
    detection_result = detector.detect(mp_image)

# update the following code to match new lib

class FaceTracker:
    def __init__(self):
        # Инициализируем модуль детекции лиц
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0, # 0 - для лиц в пределах 2 метров, 1 - до 5 метров
            min_detection_confidence=0.5
        )
        # Рисовальщик для рамок
        self.mp_drawing = mp.solutions.drawing_utils

    def process_frame(self, frame):
        """
        Принимает кадр (numpy array), находит лицо и рисует рамку.
        """
        # Mediapipe работает с RGB, а OpenCV с BGR
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(image_rgb)

        if results.detections:
            for detection in results.detections:
                # Рисуем стандартную рамку Mediapipe вокруг лица
                self.mp_drawing.draw_detection(frame, detection)
                
        return frame

# --- ТЕСТОВЫЙ БЛОК (для проверки без медиа-сервера) ---
if __name__ == "__main__":
    tracker = FaceTracker()
    cap = cv2.VideoCapture(0) # Захват с твоей веб-камеры

    print("Запуск трекинга. Нажми 'q' для выхода.")
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        processed_frame = tracker.process_frame(frame)
        cv2.imshow('Telemed Video Processor Test', processed_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()