

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(__file__),"..", "backend")))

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



if __name__ == "__main__":
    unittest.main()





