import os
import cv2
import numpy as np
import base64
import tempfile
from pathlib import Path
from src.defect_detection.yolo_detector import YoloDetector

class DetectionService:
    @staticmethod
    def detect_defects(image_data: bytes):
        try:
            
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Не удалось загрузить изображение")
            
            # Создаем временную директорию для безопасной работы
            temp_dir = tempfile.mkdtemp()
            input_path = os.path.join(temp_dir, "temp_input.jpg")
            output_path = os.path.join(temp_dir, "temp_output.jpg")
            
            cv2.imwrite(input_path, image)
            
            detector = YoloDetector(input_folder=temp_dir, output_folder=temp_dir)
            detector.start_detection_single(input_path, output_path)
            
            processed_image = cv2.imread(output_path)
            
            if processed_image is None:
                raise ValueError("Не удалось загрузить обработанное изображение")
            
            _, buffer = cv2.imencode('.jpg', processed_image)
            img_str = base64.b64encode(buffer).decode('utf-8')
            
            # Очистка временных файлов
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                
            return img_str
            
        except Exception as e:
            # Очистка при ошибке
            import shutil
            if 'temp_dir' in locals() and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            raise e