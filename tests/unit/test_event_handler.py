import unittest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from core.event_handler import EventHandler
from core.state_manager import StateManager
from config import config

class TestEventHandler(unittest.TestCase):
    def test_line_crossing(self):
        sm = StateManager()
        handler = EventHandler(sm)
        # Mock horizontal line at y=500
        handler.lines = [{"id": "L1", "coords": ((0, 500), (1000, 500))}]
        
        # Need history length >= MIN_TRACK_AGE_FOR_EVENT to be eligible
        for i in range(config.MIN_TRACK_AGE_FOR_EVENT):
            sm.update(1, (100, 480, 200, 490), float(i)) # Centroid y ~ 485
            
        events = handler.process_tracks({1: (100, 480, 200, 490)}, 10.0)
        self.assertEqual(len(events), 0)
        
        # Cross the line
        events = handler.process_tracks({1: (100, 510, 200, 520)}, 11.0) # Centroid y ~ 515
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event"], "VEHICLE_CROSSED")
        
if __name__ == '__main__':
    unittest.main()
