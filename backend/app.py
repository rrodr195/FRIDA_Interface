
from flask import Flask, jsonify, request
from flask_cors import CORS
from threading import Lock
from controller import ServoController, SERVOS
from movements import wave, point
from simulated_controller import SimulatedServoController

app = Flask(__name__)
CORS(app)

# Active conroller: None means simulation mode.
controller = None
simulation_controller = SimulatedServoController(SERVOS)

# Connection state
connection_error = None

# Prevent overlapping servo and preset movements
control_lock = Lock()


def get_mode():
    if controller is not None:
        return "physical"

    return "simulation"



@app.route("/api/status")
def get_status():
    if connection_error:
        return jsonify({
            "backend": "online",
            "mode": "simulation",
            "hardware": "disconnected",
            "connection_error": connection_error

        })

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


@app.route("/api/connect", methods=["POST"])
def connect():

    global controller, connection_error

    if not control_lock.acquire(blocking=False):
        return jsonify({
            "error": "Another operation is already in progress"
        }), 409

    try:
        if controller is not None:
            return jsonify({
                "mode": "physical",
                "hardware": "connected",
                "message": "Already connected to FRIDA"
            })


        try:
            new_controller = ServoController()
            controller = new_controller
            connection_error = None

            return jsonify({
                "mode": "physical",
                "hardware": "connected",
                "message": "Successfully connected to FRIDA"
            })

        except Exception as exc:
            connection_error = str(exc)
            app.logger.exception("FRIDA hardware connection failed")

            return jsonify({
                "mode": "simulation",
                "hardware": "disconnected",
                "error": "Unable to connect to FRIDA",
                "details": connection_error
            }), 503


    finally:
        control_lock.release()


@app.route("/api/disconnect", methods=["POST"])
def disconnect():
    global controller, connection_error

    if not control_lock.acquire(blocking=False):
        return jsonify({
            "error": "Another operation is already in progress"
        }), 409

    try:
        if controller is None:
            return jsonify({
                "mode": "simulation",
                "hardware": "disconnected",
                "message": "Already in simulation mode"
            })

        old_controller = controller

        try:
            old_controller.close()
            controller = None
            connection_error = None

            return jsonify({
                            "mode": "simulation",
                            "hardware": "disconnected",
                            "message": "Disconnected from FRIDA"
            })

        except Exception:
            controller = old_controller
            app.logger.exception("FRIDA disconnection failed")

            return jsonify({
                "error": "Unable to safely disconnect from FRIDA"
            }), 500

    finally:
        control_lock.release()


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

    if isinstance(angle, bool) or not isinstance(angle, (int, float)):
        return jsonify({"error": "Angle must be a number"}), 400

    if angle < config.min_deg or angle > config.max_deg:
        return jsonify({"error": "Angle is outside the allowed range"}), 400

    if not control_lock.acquire(blocking=False):
        return jsonify({
            "error": "Another movement is already in progress"
        }), 409

    try:
        active_controller = (controller if controller is not None
                             else simulation_controller)

        active_controller.move_smooth(channel, angle)

        return jsonify({
            "servo": servo_name,
            "angle": angle,
            "message": "Movement command received!"
        })

    except Exception:
        app.logger.exception("Manual servo movement failed")
        return jsonify({
            "error": "Unable to move servo"
        }), 500

    finally:
        control_lock.release()


# Return All Servos to Rest
@app.route("/api/rest", methods=["POST"])
def return_to_rest():
    if not control_lock.acquire(blocking=False):
        return jsonify({
            "error": "Another movement is already in progress"
        }), 409

    try:
        active_controller = (controller if controller is not None
                             else simulation_controller)

        for channel, config in SERVOS.items():
            active_controller.move_smooth(channel, config.rest_deg)

        return jsonify({
            "mode": get_mode(),
            "message": "Return to rest command received"
        })

    except Exception:
        app.logger.exception("Return to rest failed")
        return jsonify({
            "error": "Unable to return servos to rest"
        }), 500

    finally:
        control_lock.release()



@app.route("/api/movement/<movement_name>", methods=["POST"])
def run_movement(movement_name):
    movements = {
        "wave": wave,
        "point": point
    }

    if movement_name not in movements:
        return jsonify({"error": "Unknown movement preset"}), 404

    if not control_lock.acquire(blocking=False):
        return jsonify({
            "error": "Another movement is already in progress"
        }), 409

    try:
        active_controller = (controller if controller is not None
                             else simulation_controller)
        mode = get_mode()
        success = movements[movement_name](active_controller)

        if not success:
            return jsonify({
                "error": "Movement was interrupted",
                "movement": movement_name
            }), 409

        return jsonify({
            "movement": movement_name,
            "mode": mode,
            "message": f"{movement_name.capitalize()} completed successfully"
        })

    except Exception:
        app.logger.exception("Movement preset failed")
        return jsonify({"error": "Movement failed"}), 500

    finally:
        control_lock.release()




if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


