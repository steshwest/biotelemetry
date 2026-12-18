import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class FaceTracker:
    def __init__(self):
        # 1. Настраиваем опции для нового детектора
        # Убедись, что файл 'blaze_face_short_range.tflite' лежит в той же папке
        base_options = python.BaseOptions(model_asset_path='blaze_face_short_range.tflite')
        
        options = vision.FaceDetectorOptions(
            base_options=base_options,
            min_detection_confidence=0.5
        )
        
        # 2. Создаем экземпляр детектора
        self.detector = vision.FaceDetector.create_from_options(options)

    def process_frame(self, frame):
        """
        Принимает кадр (numpy array), находит лицо и рисует рамку.
        """
        # Сначала получаем размеры кадра (высоту и ширину)
        height, width, _ = frame.shape

        # Переводим кадр в RGB формат
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 3. Конвертируем numpy array в объект MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        
        # 4. Выполняем детекцию
        detection_result = self.detector.detect(mp_image)

        # 5. Рисуем рамки, если лица обнаружены
        if detection_result.detections:
            for detection in detection_result.detections:
                # Ограничивающая рамка (bounding box) возвращается в относительных координатах (0.0 до 1.0)
                bbox = detection.bounding_box
                
                # Переводим относительные координаты в абсолютные пиксели
                start_x = int(bbox.origin_x)
                start_y = int(bbox.origin_y)
                end_x = int(bbox.origin_x + bbox.width)
                end_y = int(bbox.origin_y + bbox.height)
                
                # Рисуем зеленую рамку вокруг лица толщиной 2 пикселя
                cv2.rectangle(frame, (start_x, start_y), (end_x, end_y), (0, 255, 0), 2)
                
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
