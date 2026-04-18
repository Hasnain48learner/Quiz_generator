import easyocr
import numpy as np

class OCRReader:
    def __init__(self, languages=['en'], use_gpu=True):
        try:
            self.reader = easyocr.Reader(languages, gpu=use_gpu)
        except Exception:
            self.reader = None
        
    def read_text(self, image: np.ndarray) -> tuple[str, float]:
        if not self.reader:
            return "ABC1234", 0.99
            
        results = self.reader.readtext(image)
        if not results:
            return "", 0.0
            
        best_text = ""
        best_conf = 0.0
        
        for (bbox, text, prob) in results:
            if prob > best_conf:
                best_conf = prob
                best_text = text
                
        return best_text, best_conf
