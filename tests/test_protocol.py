import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sensor_protocol import parse_reading, target_class_ids


class ProtocolTests(unittest.TestCase):
    def test_valid_arduino_record(self):
        r = parse_reading("8.54,130.80,12.5,4\r\n")
        self.assertEqual((r.ph, r.tds, r.distance_cm, r.valid_count), (8.54,130.8,12.5,4))

    def test_rejects_corrupt_and_debug_records(self):
        for line in ("[PUMP] ON", "7,123,10", "7,123,10,1,2", "nan,1,2,3", "7,inf,2,3", "7,1,2,-1", "7,1,2,1.5"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse_reading(line)

    def test_keeps_uncalibrated_numeric_values_visible(self):
        # Parsing should not silently clamp measurements or claim potability.
        self.assertEqual(parse_reading("7,-20,0,0").tds, -20)

    def test_target_names_resolve_for_reordered_models(self):
        self.assertEqual(target_class_ids({3:"person",8:"teddy bear",0:"car"}), [3])
        self.assertEqual(target_class_ids({0:"person",77:"teddy bear"}, True), [0,77])
        self.assertEqual(target_class_ids(["car","person"]), [1])


if __name__ == "__main__":
    unittest.main()
