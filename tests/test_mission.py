import sys
import threading
import unittest
import queue
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from water_monitor import Monitor


class MissionTests(unittest.TestCase):
    def monitor(self):
        m=Monitor.__new__(Monitor)
        m.stop=threading.Event()
        m.flight_lock=threading.Lock()
        m.status=queue.Queue()
        m.drone=Mock()
        m.drone.get_battery.return_value=50
        m.drone.is_flying=True
        return m

    def test_landing_attempted_after_takeoff_exception(self):
        m=self.monitor()
        m.drone.takeoff.side_effect=RuntimeError("simulated command failure")
        m.mission()
        m.drone.land.assert_called_once()
        self.assertFalse(m.flight_lock.locked())

    def test_low_battery_does_not_take_off(self):
        m=self.monitor()
        m.drone.get_battery.return_value=10
        m.drone.is_flying=False
        m.mission()
        m.drone.takeoff.assert_not_called()
        m.drone.land.assert_not_called()

    def test_shutdown_does_not_take_off(self):
        m=self.monitor()
        m.stop.set()
        m.drone.is_flying=False
        m.mission()
        m.drone.takeoff.assert_not_called()

    def test_duplicate_mission_is_ignored(self):
        m=self.monitor()
        m.flight_lock.acquire()
        m.mission()
        m.drone.takeoff.assert_not_called()
        m.flight_lock.release()


if __name__ == '__main__':
    unittest.main()
