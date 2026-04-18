from ultralytics import YOLO
import numpy as np

class VehicleDetector:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)
        # 2: car, 3: motorcycle, 5: bus, 7: truck
        self.vehicle_classes = [2, 3, 5, 7]
        
    def detect(self, image, conf_threshold=0.5) -> list[tuple[tuple, float, int]]:
        results = self.model(image, verbose=False)[0]
        detections = []
        for det in results.boxes.data.tolist():
            x1, y1, x2, y2, conf, cls = det
            if int(cls) in self.vehicle_classes and conf >= conf_threshold:
                detections.append(((x1, y1, x2, y2), conf, int(cls)))
        return detections
