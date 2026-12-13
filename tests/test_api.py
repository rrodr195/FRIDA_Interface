

import unittest
import sys
import os
from unittest.mock import patch


sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(__file__),"..", "backend")))

import app as app_module
from app import app

class ServoAPITests(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_home(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["message"], "FRIDA API is running!")

    def test_get_servos(self):
        response = self.client.get("/api/servos")

        self.assertEqual(response.status_code, 200)

        servos = response.json

        self.assertIn("head", servos)
        self.assertIn("left_arm", servos)
        self.assertIn("right_arm", servos)
        self.assertIn("claw", servos)

    def test_unknown_servo(self):
        response = self.client.post("/api/servo/unknown", json={"angle": 45} )
        self.assertEqual(response.status_code, 404)

    def test_invalid_angle(self):
        response = self.client.post("/api/servo/head", json={"angle": "hello"})
        self.assertEqual(response.status_code, 400)

    def test_out_of_range_angle(self):
        response = self.client.post("/api/servo/head", json={"angle": 200})
        self.assertEqual(response.status_code, 400)


    def test_claw_command(self):
        response = self.client.post("/api/servo/claw", json={"angle": 45})
        self.assertEqual(response.status_code, 200)


    def test_missing_angle(self):
        response = self.client.post("/api/servo/head", json={})

        self.assertEqual(response.status_code, 400)


    def test_null_angle(self):
        response = self.client.post("/api/servo/head", json={"angle": None})

        self.assertEqual(response.status_code, 400)


    def test_empty_request(self):
        response = self.client.post("/api/servo/head")

        self.assertEqual(response.status_code, 400)


    def test_head_minimum_angle(self):
        response = self.client.post("/api/servo/head", json={"angle": 120})

        self.assertEqual(response.status_code, 200)


    def test_head_maximum_angle(self):
        response = self.client.post("/api/servo/head", json={"angle": 180})

        self.assertEqual(response.status_code, 200)


    def test_head_rest_position(self):
        response = self.client.post("/api/servo/head", json={"angle": 150})

        self.assertEqual(response.status_code, 200)


    def test_all_servo_configurations(self):
        response = self.client.get("/api/servos")

        self.assertEqual(response.status_code, 200)

        servos = response.json

        self.assertEqual(servos["head"]["min"], 120)
        self.assertEqual(servos["head"]["max"], 180)
        self.assertEqual(servos["head"]["rest"], 150)

        self.assertEqual(servos["left_arm"]["min"], 0)
        self.assertEqual(servos["left_arm"]["max"], 90)
        self.assertEqual(servos["left_arm"]["rest"], 0)

        self.assertEqual(servos["right_arm"]["min"], 60)
        self.assertEqual(servos["right_arm"]["max"], 120)
        self.assertEqual(servos["right_arm"]["rest"], 60)

        self.assertEqual(servos["claw"]["min"], 0)
        self.assertEqual(servos["claw"]["max"], 90)
        self.assertEqual(servos["claw"]["rest"], 0)


    def test_all_servos_accept_valid_commands(self):
        servos = ["head", "left_arm", "right_arm", "claw"]
        angles = [150, 45, 90, 45]

        for servo, angle in zip(servos, angles):
            response = self.client.post(
                f"/api/servo/{servo}",
                json={"angle": angle}
            )

            self.assertEqual(response.status_code, 200)


    def test_numeric_string_angle(self):
        response = self.client.post(
            "/api/servo/head",
            json={"angle": "45"}
        )

        self.assertEqual(response.status_code, 400)


    def test_negative_head_angle(self):
        response = self.client.post(
            "/api/servo/head",
            json={"angle": -10}
        )

        self.assertEqual(response.status_code, 400)


    def test_successful_command_response(self):
        response = self.client.post(
            "/api/servo/head",
            json={"angle": 160}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["servo"], "head")
        self.assertEqual(response.json["angle"], 160)


    def test_unknown_servo_does_not_return_success(self):
        response = self.client.post(
            "/api/servo/tail",
            json={"angle": 90}
        )

        self.assertNotEqual(response.status_code, 200)
        self.assertEqual(response.json["error"], "Unknown servo")


    def test_missing_angle_key(self):
        response = self.client.post(
            "/api/servo/head",
            json={"position": 150}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json["error"], "Angle must be a number")


    def test_head_angle_above_maximum(self):
        response = self.client.post(
            "/api/servo/head",
            json={"angle": 181}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json["error"],
            "Angle is outside the allowed range"
        )


    def test_left_arm_angle_below_minimum(self):
        response = self.client.post(
            "/api/servo/left_arm",
            json={"angle": -1}
        )

        self.assertEqual(response.status_code, 400)


    def test_right_arm_angle_above_maximum(self):
        response = self.client.post(
            "/api/servo/right_arm",
            json={"angle": 121}
        )

        self.assertEqual(response.status_code, 400)


    def test_decimal_angle(self):
        response = self.client.post(
            "/api/servo/head",
            json={"angle": 145.5}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["angle"], 145.5)


    def test_zero_angle_for_left_arm(self):
        response = self.client.post(
            "/api/servo/left_arm",
            json={"angle": 0}
        )

        self.assertEqual(response.status_code, 200)


    def test_invalid_json_body(self):
        response = self.client.post(
            "/api/servo/head",
            data="this is not json",
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)


    def test_head_rest_position_from_config(self):
        response = self.client.get("/api/servos")

        self.assertEqual(response.json["head"]["rest"], 150)


    def test_claw_rest_position_from_config(self):
        response = self.client.get("/api/servos")

        self.assertEqual(response.json["claw"]["rest"], 0)

    def test_home(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["message"], "FRIDA API is running!")

    def test_api_status(self):
        response = self.client.get("/api/status")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["backend"], "online")
        self.assertEqual(response.json["mode"], "simulation")
        self.assertEqual(response.json["hardware"], "disconnected")



    # Connect and Disconnect Tests

    def test_successful_connection(self):
        class FakeController:
            pass

        with patch.object(
            app_module,
            "ServoController",
            return_value=FakeController()
        ):
            response = self.client.post("/api/connect")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "physical")
        self.assertEqual(response.json["hardware"], "connected")
        self.assertEqual(
            response.json["message"],
            "Successfully connected to FRIDA"
        )

        status = self.client.get("/api/status")
        self.assertEqual(status.json["mode"], "physical")
        self.assertEqual(status.json["hardware"], "connected")

        # Reset global state for other tests.
        app_module.controller = None
        app_module.connection_error = None


    def test_connection_failure(self):
        with patch.object(
            app_module,
            "ServoController",
            side_effect=OSError("I2C bus unavailable")
        ):
            response = self.client.post("/api/connect")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["mode"], "simulation")
        self.assertEqual(response.json["hardware"], "disconnected")
        self.assertEqual(
            response.json["error"],
            "Unable to connect to FRIDA"
        )
        self.assertIn("I2C bus unavailable", response.json["details"])

        status = self.client.get("/api/status")
        self.assertEqual(status.json["mode"], "simulation")
        self.assertEqual(status.json["hardware"], "disconnected")
        self.assertIn("connection_error", status.json)

        app_module.controller = None
        app_module.connection_error = None


    def test_successful_disconnection(self):
        class FakeController:
            def __init__(self):
                self.closed = False

            def close(self):
                self.closed = True

        fake_controller = FakeController()
        app_module.controller = fake_controller
        app_module.connection_error = None

        response = self.client.post("/api/disconnect")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "simulation")
        self.assertEqual(response.json["hardware"], "disconnected")
        self.assertTrue(fake_controller.closed)
        self.assertIsNone(app_module.controller)

        status = self.client.get("/api/status")
        self.assertEqual(status.json["mode"], "simulation")

        app_module.connection_error = None


    def test_disconnection_failure(self):
        class FakeController:
            def close(self):
                raise RuntimeError("Close failed")

        fake_controller = FakeController()
        app_module.controller = fake_controller

        response = self.client.post("/api/disconnect")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json["error"],
            "Unable to safely disconnect from FRIDA"
        )

        # Controller should remain assigned if closing fails.
        self.assertIs(app_module.controller, fake_controller)

        app_module.controller = None
        app_module.connection_error = None


    def test_wave_movement(self):
        response = self.client.post("/api/movement/wave")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["movement"], "wave")
        self.assertEqual(response.json["mode"], "simulation")
        self.assertEqual(
            response.json["message"],
            "Wave completed successfully"
        )

    def test_point_movement(self):
        response = self.client.post("/api/movement/point")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["movement"], "point")
        self.assertEqual(response.json["mode"], "simulation")
        self.assertEqual(
            response.json["message"],
            "Point completed successfully"
        )

    def test_unknown_movement(self):
        response = self.client.post("/api/movement/dance")

        self.assertEqual(response.status_code, 404)



    # Return to Rest Tests

    def test_return_to_rest_simulation(self):
        response = self.client.post("/api/rest")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "simulation")

    def test_return_to_rest_response(self):
        response = self.client.post("/api/rest")

        self.assertEqual(
            response.json["message"],
            "Return to rest command received"
        )

    def test_return_to_rest_with_physical_controller(self):
        class FakeController:
            def __init__(self):
                self.commands = []

            def move_smooth(self, channel, angle):
                self.commands.append((channel, angle))

        fake_controller = FakeController()

        with patch.object(app_module, "controller", fake_controller):
            response = self.client.post("/api/rest")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "physical")

        expected_commands = [
            (channel, config.rest_deg)
            for channel, config in app_module.SERVOS.items()
        ]

        self.assertEqual(fake_controller.commands, expected_commands)

    # Movement Lock Tests

    def test_return_to_rest_rejected_when_locked(self):
        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )

        try:
            response = self.client.post("/api/rest")
        finally:
            app_module.control_lock.release()

        self.assertEqual(response.status_code, 409)

    def test_manual_servo_rejected_when_locked(self):
        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )

        try:
            response = self.client.post(
                "/api/servo/head",
                json={"angle": 150}
            )
        finally:
            app_module.control_lock.release()

        self.assertEqual(response.status_code, 409)

    def test_wave_rejected_when_locked(self):
        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )

        try:
            response = self.client.post("/api/movement/wave")
        finally:
            app_module.control_lock.release()

        self.assertEqual(response.status_code, 409)

    def test_point_rejected_when_locked(self):
        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )

        try:
            response = self.client.post("/api/movement/point")
        finally:
            app_module.control_lock.release()

        self.assertEqual(response.status_code, 409)

    # Lock Recovery Test

    def test_lock_released_after_movement_failure(self):
        with patch.object(
            app_module,
            "wave",
            side_effect=RuntimeError("Test movement failure")
        ):
            response = self.client.post("/api/movement/wave")

        self.assertEqual(response.status_code, 500)

        # A new request should work after the failed movement.
        rest_response = self.client.post("/api/rest")

        self.assertEqual(rest_response.status_code, 200)


    def test_return_to_rest_handles_controller_failure(self):
        class FakeController:
            def move_smooth(self, channel, angle):
                raise RuntimeError("Simulated controller failure")

        with patch.object(app_module, "controller", FakeController()):
            response = self.client.post("/api/rest")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json["error"],
            "Unable to return servos to rest"
        )


    def test_return_to_rest_releases_lock_after_failure(self):
        class FakeController:
            def move_smooth(self, channel, angle):
                raise RuntimeError("Simulated controller failure")

        with patch.object(app_module, "controller", FakeController()):
            response = self.client.post("/api/rest")

        self.assertEqual(response.status_code, 500)

        # Verify the control lock was released.
        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )
        app_module.control_lock.release()


    def test_wave_interrupted_returns_conflict(self):
        with patch.object(app_module, "wave", return_value=False):
            response = self.client.post("/api/movement/wave")

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.json["error"],
            "Movement was interrupted"
        )
        self.assertEqual(response.json["movement"], "wave")


    def test_point_interrupted_returns_conflict(self):
        with patch.object(app_module, "point", return_value=False):
            response = self.client.post("/api/movement/point")

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.json["error"],
            "Movement was interrupted"
        )
        self.assertEqual(response.json["movement"], "point")


    def test_wave_handles_unexpected_exception(self):
        with patch.object(
            app_module,
            "wave",
            side_effect=RuntimeError("Simulated wave failure")
        ):
            response = self.client.post("/api/movement/wave")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json["error"], "Movement failed")


    def test_point_handles_unexpected_exception(self):
        with patch.object(
            app_module,
            "point",
            side_effect=RuntimeError("Simulated point failure")
        ):
            response = self.client.post("/api/movement/point")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json["error"], "Movement failed")


    def test_manual_servo_handles_controller_failure(self):
        class FakeController:
            def move_smooth(self, channel, angle):
                raise RuntimeError("Simulated servo failure")

        with patch.object(app_module, "controller", FakeController()):
            response = self.client.post(
                "/api/servo/head",
                json={"angle": 150}
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json["error"],
            "Unable to move servo"
        )


    def test_manual_servo_releases_lock_after_failure(self):
        class FakeController:
            def move_smooth(self, channel, angle):
                raise RuntimeError("Simulated servo failure")

        with patch.object(app_module, "controller", FakeController()):
            response = self.client.post(
                "/api/servo/head",
                json={"angle": 150}
            )

        self.assertEqual(response.status_code, 500)

        self.assertTrue(
            app_module.control_lock.acquire(blocking=False)
        )
        app_module.control_lock.release()




if __name__ == "__main__":
    unittest.main()





