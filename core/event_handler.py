import sys
import os

# Ensure we can import config/utils if run standalone
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import config
from core.state_manager import StateManager
from utils.logger import get_logger

logger = get_logger(__name__)

class EventHandler:
    def __init__(self, state_manager: StateManager):
        self.state = state_manager
        self.lines = config.TRIGGER_LINES
        
    def _is_crossing(self, p1, p2, line) -> bool:
        """
        Check if line segment (p1, p2) crosses the trigger line.
        p1: previous centroid
        p2: current centroid
        line: ((x1, y1), (x2, y2))
        """
        # A simple check for a horizontal line. 
        (lx1, ly1), (lx2, ly2) = line
        
        # Purely horizontal trigger line (y1 == y2):
        if ly1 == ly2:
            return (p1[1] <= ly1 and p2[1] > ly1) or (p1[1] >= ly1 and p2[1] < ly1)
            
        # Optional: general segment intersection logic here
        return False
        
    def _get_centroid(self, bbox: tuple) -> tuple:
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)

    def process_tracks(self, tracks: dict, ts: float) -> list:
        events = []
        for track_id, bbox in tracks.items():
            state_data = self.state.update(track_id, bbox, ts)
            
            if not self.state.should_count(track_id, ts):
                continue
                
            history = state_data["history"]
            if len(history) < 2:
                continue
                
            p1 = self._get_centroid(history[-2])
            p2 = self._get_centroid(history[-1])
            
            for line_def in self.lines:
                if self._is_crossing(p1, p2, line_def["coords"]):
                    self.state.mark_counted(track_id, ts)
                    events.append({
                        "event": "VEHICLE_CROSSED",
                        "track_id": track_id,
                        "timestamp": ts,
                        "line_id": line_def["id"],
                        "bbox": bbox
                    })
                    logger.info(f"Event generated: VEHICLE_CROSSED for track {track_id}")
                    break
                    
        self.state.cleanup(ts)
        return events
