import unittest
import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from core.state_manager import StateManager
from config import config

class TestStateManager(unittest.TestCase):
    def test_update_and_age(self):
        sm = StateManager()
        ts = time.time()
        for i in range(10):
            state = sm.update(1, (10, 10, 50, i*10), ts + i)
            
        self.assertEqual(len(state["history"]), 10)
        self.assertTrue(sm.should_count(1, ts + 10))

    def test_deduplication(self):
        sm = StateManager()
        ts = time.time()
        
        # Fast forward history to make it eligible
        for i in range(config.MIN_TRACK_AGE_FOR_EVENT + 1):
            sm.update(2, (0,0,10,10), ts + i)
            
        self.assertTrue(sm.should_count(2, ts + 10))
        sm.mark_counted(2, ts + 10)
        
        # Now it shouldn't count
        self.assertFalse(sm.should_count(2, ts + 11))
        
        # After TTL expires it should
        self.assertTrue(sm.should_count(2, ts + 10 + config.COOLDOWN_TTL_SEC + 1))
        
if __name__ == '__main__':
    unittest.main()
