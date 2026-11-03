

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



if __name__ == "__main__":
    unittest.main()





