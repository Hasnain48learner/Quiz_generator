import sqlite3
import os
import sys

# Ensure config is importable if run from this dir
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import config
from utils.logger import get_logger

logger = get_logger(__name__)

class DBManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or config.DB_PATH
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        try:
            with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r') as f:
                schema = f.read()
            with self._get_connection() as conn:
                conn.executescript(schema)
            logger.info("Database initialized successfully.")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

    def insert_log(self, track_id: int, plate_text: str = None, 
                   ocr_confidence: float = None, final_score: float = None,
                   status: str = "FLAG_FOR_REVIEW", vehicle_crop_path: str = None,
                   plate_crop_path: str = None):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO anpr_logs (track_id, plate_text, ocr_confidence, 
                                           final_score, status, vehicle_crop_path, plate_crop_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (track_id, plate_text, ocr_confidence, final_score, status, vehicle_crop_path, plate_crop_path))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Failed to insert anpr log: {e}")
            return None
