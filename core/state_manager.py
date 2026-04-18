import time
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)

class StateManager:
    def __init__(self):
        self.tracks = {}  # {track_id: {"first_ts": ts, "last_ts": ts, "bbox": tuple, "history": []}}
        self.counted_ids = {} # {track_id: expire_ts}
    
    def update(self, track_id: int, bbox: tuple, ts: float) -> dict:
        if track_id not in self.tracks:
            self.tracks[track_id] = {"first_ts": ts, "last_ts": ts, "bbox": bbox, "history": [bbox]}
        else:
            self.tracks[track_id]["last_ts"] = ts
            self.tracks[track_id]["bbox"] = bbox
            self.tracks[track_id]["history"].append(bbox)
            # keep history bounded, e.g. last 10 frames
            self.tracks[track_id]["history"] = self.tracks[track_id]["history"][-10:]
            
        return self.tracks[track_id]
        
    def should_count(self, track_id: int, ts: float) -> bool:
        # Check TTL
        if track_id in self.counted_ids:
            if ts > self.counted_ids[track_id]:
                del self.counted_ids[track_id]
            else:
                return False
        
        # Check track age
        track = self.tracks.get(track_id)
        if not track:
            return False
            
        age = len(track["history"])
        if age < config.MIN_TRACK_AGE_FOR_EVENT:
            return False
            
        return True
        
    def mark_counted(self, track_id: int, ts: float):
        self.counted_ids[track_id] = ts + config.COOLDOWN_TTL_SEC
        logger.info(f"Track {track_id} marked as counted. TTL set for {config.COOLDOWN_TTL_SEC}s.")

    def cleanup(self, ts: float):
        # Remove stale tracks that haven't been updated recently (e.g., TRACKER_MAX_AGE frames approx)
        timeout = config.TRACKER_MAX_AGE / config.MAX_FPS 
        stale_ids = [tid for tid, obj in self.tracks.items() if (ts - obj["last_ts"]) > timeout]
        for tid in stale_ids:
            del self.tracks[tid]
            
        # Cleanup expired counted_ids
        expired = [tid for tid, exp in self.counted_ids.items() if ts > exp]
        for tid in expired:
            del self.counted_ids[tid]
