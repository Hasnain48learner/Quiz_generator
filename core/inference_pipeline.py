import asyncio
import cv2
import time
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import config
from utils.logger import get_logger
from core.video_reader import VideoReader
from core.state_manager import StateManager
from core.event_handler import EventHandler
from vision.detection import VehicleDetector
from vision.tracking.tracker import Tracker
from vision.plate_detection import PlateDetector
from vision.ocr.reader import OCRReader
from vision.ocr.postprocessing import clean_plate_text, validate_plate_format
from core.confidence_fusion import calculate_final_score

logger = get_logger(__name__)

class Pipeline:
    def __init__(self):
        self.vehicle_detector = VehicleDetector()
        self.tracker = Tracker(
            max_age=config.TRACKER_MAX_AGE, 
            n_init=config.TRACKER_N_INIT, 
            iou_thresh=config.TRACKER_IOU_THRESH
        )
        self.state_manager = StateManager()
        self.event_handler = EventHandler(self.state_manager)
        
        self.plate_detector = PlateDetector()
        self.ocr_reader = OCRReader()

    async def run(self, source):
        frame_queue = asyncio.Queue(maxsize=30)
        ocr_queue = asyncio.Queue()
        
        reader = VideoReader(source)
        
        producer = asyncio.create_task(reader.read_frames(frame_queue, skip_frames=config.FRAME_SKIP))
        inference_worker = asyncio.create_task(self.inference_loop(frame_queue, ocr_queue))
        ocr_worker = asyncio.create_task(self.ocr_loop(ocr_queue))
        
        await asyncio.gather(producer, inference_worker)
        await ocr_queue.put(None)
        await ocr_worker
        logger.info("Pipeline processing completely finished.")
        
    async def inference_loop(self, frame_queue: asyncio.Queue, ocr_queue: asyncio.Queue):
        while True:
            item = await frame_queue.get()
            if item is None:
                break
                
            frame_idx, ts, frame = item
            
            detections = self.vehicle_detector.detect(frame)
            tracks = self.tracker.update(detections)
            track_dict = {t_id: bbox for (bbox, t_id) in tracks}
            
            events = self.event_handler.process_tracks(track_dict, ts)
            
            for event in events:
                await ocr_queue.put((event, frame.copy()))
                
            frame_queue.task_done()
            
    async def ocr_loop(self, ocr_queue: asyncio.Queue):
        while True:
            item = await ocr_queue.get()
            if item is None:
                break
                
            event, frame = item
            
            bbox = event["bbox"]
            x1, y1, x2, y2 = map(int, bbox)
            h, w = frame.shape[:2]
            vehicle_crop = frame[max(0, y1):min(h, y2), max(0, x1):min(w, x2)]
            
            plate_box, plate_conf = self.plate_detector.detect(vehicle_crop)
            if not plate_box:
                logger.warning(f"Plate missing for event: {event['track_id']}")
                continue
                
            px1, py1, px2, py2 = map(int, plate_box)
            plate_crop = vehicle_crop[max(0, py1):min(vehicle_crop.shape[0], py2), 
                                      max(0, px1):min(vehicle_crop.shape[1], px2)]
                                      
            raw_text, ocr_conf = self.ocr_reader.read_text(plate_crop)
            clean_text = clean_plate_text(raw_text)
            
            if validate_plate_format(clean_text):
                final_score = calculate_final_score(plate_conf, 0.9, ocr_conf)
                logger.info(f"ANPR SUCCESS: Track {event['track_id']} -> {clean_text} | Score: {final_score:.2f}")
            else:
                logger.info(f"ANPR FAILED Validation: Track {event['track_id']} -> {clean_text}")
