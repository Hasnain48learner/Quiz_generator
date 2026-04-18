import unittest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from vision.ocr.postprocessing import clean_plate_text, validate_plate_format
from core.confidence_fusion import calculate_final_score

class TestPostProcessing(unittest.TestCase):
    def test_clean_text(self):
        self.assertEqual(clean_plate_text("AB-12 3C!"), "AB123C")
        self.assertEqual(clean_plate_text("  xyz  789"), "XYZ789")
        
    def test_validate_format(self):
        self.assertTrue(validate_plate_format("ABCD12"))
        self.assertFalse(validate_plate_format("A")) # Too short
        self.assertFalse(validate_plate_format("1234567890")) # Too long
        
    def test_confidence_fusion(self):
        score = calculate_final_score(1.0, 1.0, 1.0)
        self.assertAlmostEqual(score, 1.0, places=2)
        
        score2 = calculate_final_score(0.5, 0.5, 0.5)
        self.assertAlmostEqual(score2, 0.5, places=2)

if __name__ == '__main__':
    unittest.main()
