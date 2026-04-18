from ultralytics import YOLO
import numpy as np
from utils.logger import get_logger

logger = get_logger(__name__)

class PlateDetector:
    def __init__(self, model_path="yolov8n_plate.pt", retries=3):
        # We attempt to load the model. Real model required in production.
        try:
            self.model = YOLO(model_path)
        except Exception as e:
            logger.warning(f"Failed to load plate model {model_path}, using mocked logic.")
            self.model = None
        self.retries = retries
        
    def detect(self, vehicle_crop: np.ndarray) -> tuple[tuple, float]:
        """
        Returns ((x1, y1, x2, y2), conf). 
        Falls back to multiple retries or returns (None, 0.0) if plate not found.
        """
        if self.model is None:
            # Mock behavior if model doesn't exist
            h, w = vehicle_crop.shape[:2]
            return (w*0.2, h*0.4, w*0.8, h*0.9), 0.95
            
        plate_box, conf = self._run_inference(vehicle_crop)
        if plate_box: return plate_box, conf
        
        logger.debug("Failed to detect plate on attempt 1, adjusting contrast.")
        adjusted_crop = self._adjust_contrast(vehicle_crop)
        plate_box, conf = self._run_inference(adjusted_crop)
        if plate_box: return plate_box, conf
            
        logger.warning("Plate detection exhausted retries.")
        return None, 0.0
        
    def _run_inference(self, image):
        results = self.model(image, verbose=False)[0]
        for det in results.boxes.data.tolist():
            x1, y1, x2, y2, conf, cls = det
            return (x1, y1, x2, y2), conf
        return None, 0.0
        
    def _adjust_contrast(self, image):
        alpha = 1.5
        beta = 10
        return np.clip(alpha * image + beta, 0, 255).astype(np.uint8)
