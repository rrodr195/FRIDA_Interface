
import unittest
import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "backend")
)

from movements import wave, point


class FakeController:
    """A fake servo controller for testing movements."""

    def __init__(self, start_angle=60):
        self.current_angles = {2: start_angle}
        self.movements = []
        self.waits = []

        # Right arm safety limits
        self.min_angle = 60
        self.max_angle = 120

    def move_smooth(self, channel, target):
        self.movements.append(target)

        # Reject unsafe angles
        if target < self.min_angle or target > self.max_angle:
            return False

        self.current_angles[channel] = target
        return True

    def wait(self, seconds):
        self.waits.append(seconds)
        return True


class MovementUnitTests(unittest.TestCase):

    def setUp(self):
        self.controller = FakeController()

    def test_wave_movements(self):
        result = wave(self.controller)

        self.assertTrue(result)
        self.assertEqual(
            self.controller.movements,
            [105, 85, 105, 85, 105, 85, 60]
        )

    def test_wave_wait_times(self):
        wave(self.controller)

        self.assertEqual(
            self.controller.waits,
            [0.25, 0.25, 0.25, 0.25, 0.25, 0.25, 1.0]
        )

    def test_point_movements(self):
        result = point(self.controller)

        self.assertTrue(result)
        self.assertEqual(
            self.controller.movements,
            [110, 60]
        )

    def test_point_wait_times(self):
        point(self.controller)

        self.assertEqual(
            self.controller.waits,
            [1.0, 0.5]
        )

    def test_wave_zero_cycles(self):
        with self.assertRaises(ValueError):
            wave(self.controller, cycles=0)

    def test_wave_negative_cycles(self):
        with self.assertRaises(ValueError):
            wave(self.controller, cycles=-1)

    def test_wave_invalid_cycles(self):
        with self.assertRaises(ValueError):
            wave(self.controller, cycles=1.5)

    def test_unsafe_servo_angle(self):
        result = self.controller.move_smooth(2, 121)

        self.assertFalse(result)

    def test_wave_rejects_unsafe_start_position(self):
        controller = FakeController(start_angle=121)

        result = wave(controller)

        self.assertFalse(result)
        self.assertEqual(controller.movements[-1], 121)

    def test_point_rejects_unsafe_start_position(self):
        controller = FakeController(start_angle=121)

        result = point(controller)

        self.assertFalse(result)
        self.assertEqual(controller.movements[-1], 121)


if __name__ == "__main__":
    unittest.main()

