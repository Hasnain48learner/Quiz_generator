import cv2
import asyncio
from utils.logger import get_logger

logger = get_logger(__name__)

class VideoReader:
    def __init__(self, source):
        self.source = source
        
    async def read_frames(self, queue: asyncio.Queue, skip_frames=0):
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            logger.error(f"Failed to open video source {self.source}")
            return
            
        frame_idx = 0
        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                    
                frame_idx += 1
                if skip_frames > 0 and frame_idx % skip_frames != 0:
                    continue
                    
                timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
                await queue.put((frame_idx, timestamp, frame))
                await asyncio.sleep(0.001)
                
        finally:
            cap.release()
            await queue.put(None)
            logger.info("Video reading completed.")
