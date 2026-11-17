
from flask import Flask, jsonify, request
from flask_cors import CORS
from controller import ServoController, SERVOS

app = Flask(__name__) 
CORS(app)

controller = None

@app.route("/api/status")
def get_status():

    if controller is None:
        return jsonify({
            "backend": "online",
            "mode": "simulation",
            "hardware": "disconnected"
    })

    return jsonify({
        "backend": "online",
        "mode": "physical",
        "hardware": "connected"
    })



@app.route("/")
def home():
    return jsonify({"message": "FRIDA API is running!"})

@app.route("/api/servos")
def get_servos():
    servo_info = {}

    for channel, config in SERVOS.items():
        name = config.name.replace(" ", "_")

        servo_info[name] = {
                "min": config.min_deg,
                "max": config.max_deg,
                "rest": config.rest_deg
                }
    return jsonify(servo_info)


@app.route("/api/servo/<servo_name>", methods=["POST"])
def move_servo(servo_name):
    data = request.get_json(silent=True)

    if data is None: 
        return jsonify({"error": "Request must contain JSON data"}), 400 
    angle = data.get("angle")

    servo_channels = {
            "head": 0,
            "left_arm": 1,
            "right_arm": 2,
            "claw": 3
            }

    if servo_name not in servo_channels: 
        return jsonify({"error": "Unknown servo"}), 404
    
    channel = servo_channels[servo_name]
    config = SERVOS[channel]

    if not isinstance(angle, (int, float)):
        return jsonify({"error": "Angle must be a number"}), 400

    if angle < config.min_deg or angle > config.max_deg:
        return jsonify({"error": "Angle is outside the allowed range"}), 400

    if controller is None:
        return jsonify({
            "servo": servo_name, 
            "angle": angle,
            "message": "Movement command recieved! (controller not connected yet)"
        })

    controller.move_smooth(channel, angle);
    
    return jsonify({
        "servo": servo_name,
        "angle": angle,
        "message": "Movement commane recieved!"
    })


if __name__ == "__main__":
    app.run(debug=True) 

  
