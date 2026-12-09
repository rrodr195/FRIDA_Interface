
"""Simulated servo controller for local development and testing."""

import time

class SimulatedServoController:

    def __init__(self, servos):
        self.servos = servos

        # Start each servo at its configured resting position
        self.current_angles = {
            channel: config.rest_deg
            for channel, config in servos.items()
        }

        # Store movements so we can inspect them
        self.movements = []

    def move_smooth(self, channel, target, duration=None):
        if channel not in self.servos:
            raise ValueError(f"No servo configuration for channel {channel}")

        config = self.servos[channel]

        if target < config.min_deg or target > config.max_deg:
            raise ValueError("Angle is outside the allowed range")

        self.current_angles[channel] = target

        self.movements.append({
            "channel": channel,
            "angle": target
        })

        print(f"[SIMULATION] Servo {channel} moved to {target} degrees")

        return True

    def wait(self, seconds):
        print(f"[SIMULATION] Waiting {seconds} seconds")
        time.sleep(seconds)
        return True

