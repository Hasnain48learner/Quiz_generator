import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Hardware & Performance
    MAX_FPS: int = 30
    FRAME_SKIP: int = 2
    ENABLE_ASYNC_OCR: bool = True

    # Tracker params
    TRACKER_MAX_AGE: int = 30
    TRACKER_N_INIT: int = 3
    TRACKER_IOU_THRESH: float = 0.5 

    # Stability & State
    MIN_TRACK_AGE_FOR_EVENT: int = 5
    COOLDOWN_TTL_SEC: int = 300

    # Calibration (Geospatial)
    ROI_POLYGON: list = [(100, 100), (900, 100), (900, 800), (100, 800)]
    TRIGGER_LINES: list = [
        {"id": "L1", "coords": ((0, 500), (1000, 500)), "direction": "down"}
    ]

    # Evaluation Thresholds
    CONFIDENCE_THRESHOLD_ACCEPT: float = 0.85
    CONFIDENCE_THRESHOLD_FLAG: float = 0.50

    # Storage
    DB_PATH: str = "anpr_logs.db"
    IMAGE_STORAGE_DIR: str = "storage/images"

    class Config:
        env_file = ".env"

config = Settings()
