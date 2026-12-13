# FRIDA Backend Documentation

This document describes the Flask backend, servo control system, simulation mode, and API endpoints used by the FRIDA Interface.

## 1. Backend Architecture

The backend is located in `backend/` and is responsible for processing frontend requests and controlling FRIDA's servos.

| File | Responsibility |
|---|---|
| `app.py` | Flask application, API endpoints, and connection management. |
| `controller.py` | Physical PCA9685 communication, servo configuration, and movement control. |
| `movements.py` | Predefined movement sequences such as Wave and Point. |
| `simulated_controller.py` | Hardware-free controller for local development and testing. |
| `servo.py` | Legacy servo configuration file; currently unused. |

### How the Backend Works

The application starts in simulation mode. When a user requests a physical connection, the Flask backend attempts to initialize the PCA9685 controller.

Servo commands are sent to whichever controller is active:

- **Simulation:** Uses `SimulatedServoController` without communicating with physical hardware.
- **Physical:** Uses `ServoController` to communicate with the PCA9685 through the Raspberry Pi's I2C interface.

If a physical connection attempt fails, the application remains in simulation mode and reports the error.

## 2. API Endpoints

The Flask backend exposes REST API endpoints that the frontend uses to communicate with the servo controller. Responses are returned in JSON format.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Confirms that the Flask API is running. |
| GET | `/api/status` | Returns backend status, operating mode, hardware connection state, and connection errors. |
| POST | `/api/connect` | Initializes the physical servo controller. |
| POST | `/api/disconnect` | Closes the physical controller and returns to simulation mode. |
| GET | `/api/servos` | Returns servo configurations and angle limits. |
| POST | `/api/servo/<servo_name>` | Sends a position command to an individual servo. |
| POST | `/api/rest` | Commands all servos to their configured resting positions. |
| POST | `/api/movement/<movement_name>` | Executes a predefined movement. |

### Manual Servo Control

The `/api/servo/<servo_name>` endpoint requires a JSON request body containing the target angle.

Example: `POST /api/servo/head`

\`\`\`json
{
    "angle": 150
}
\`\`\`

Valid servo names:

- `head`
- `left_arm`
- `right_arm`
- `claw`

The target angle must be numeric and within the configured limits for the selected servo.

### Preset Movements

Supported movement requests:

- `POST /api/movement/wave`
- `POST /api/movement/point`

### Return to Rest

Send a `POST` request to `/api/rest`. No JSON body is required.

## 3. Connection Management

The backend manages the transition between simulation and physical modes.

- The application starts in simulation mode.
- Physical hardware is initialized only after a connection request.
- A successful connection switches the active controller to physical mode.
- A failed connection leaves the application in simulation mode.
- Disconnecting closes the physical controller and switches back to simulation mode.
- If disconnection fails, the backend returns an HTTP 500 error and retains the controller reference rather than reporting a successful disconnection.

The `/api/status` endpoint allows the frontend to check the current connection state.

## 4. Simulation Controller

`simulated_controller.py` provides a hardware-free implementation of the servo controller.

It supports the same basic operations used by the movement presets:

- Initializes servos at their configured resting positions.
- Tracks current commanded servo angles.
- Validates servo channels and target angles.
- Records movement commands for inspection.
- Prints simulated commands to the terminal.
- Uses `time.sleep()` to simulate pauses.

Simulated movements update the commanded angle immediately rather than gradually interpolating between positions as the physical controller does.

Simulation mode allows developers to test the frontend, API, and movement sequences without access to the Raspberry Pi or FRIDA hardware.

## 5. Movement Presets

Movement functions are defined in `movements.py`. They use `move_smooth()` and `wait()` to coordinate servo movements.

### Wave

- Uses the right arm (channel 2).
- Alternates between 105° and 85°.
- Repeats three cycles by default.
- Returns to the starting commanded position.

The number of cycles can be customized using `wave(controller, cycles=...)`. The value must be a positive integer.

### Point

- Uses the right arm (channel 2).
- Moves to 110°.
- Holds the position briefly.
- Returns to the starting commanded position.

### Adding a Movement

To add a new preset:

1. Define a movement function in `movements.py`.
2. Accept the active controller as an argument.
3. Use `move_smooth()` for servo commands.
4. Check movement and wait return values so interrupted movements stop.
5. Return `True` when completed or `False` when interrupted.
6. Register the new function in the movement dictionary in `app.py`.

## 6. Physical Servo Controller

The physical servo controller is implemented in `controller.py`.

It communicates with a PCA9685 PWM driver using the Raspberry Pi's I2C interface.

Current hardware configuration:

| Setting | Value |
|---|---|
| I2C bus | 1 |
| I2C address | `0x40` |
| PWM frequency | 50 Hz |
| Oscillator clock | 25 MHz |

### Servo Configuration

| Channel | Servo | Minimum | Maximum | Rest | Max Speed |
|:---:|---|:---:|:---:|:---:|:---:|
| 0 | Head | 120° | 180° | 150° | 25°/s |
| 1 | Left Arm | 0° | 90° | 0° | 25°/s |
| 2 | Right Arm | 60° | 120° | 60° | 20°/s |
| 3 | Claw | 0° | 90° | 0° | 30°/s |

These angle limits are defined in `controller.py`.

**Hardware calibration note:** The configured pulse-width defaults are 500–2500 microseconds. These values have not yet been physically calibrated with FRIDA. Verify safe pulse widths and movement limits before physical movement testing.

### Motion Control
The `ServoController` class manages servo positions and movement execution.

- **move_smooth()** moves an individual servo to a target angle.
- **move_many()** coordinates multiple servos in the same movement.
- **move_to_rest()** commands all servos to their configured resting positions.
- **wait()** provides interruptible pauses between movement steps.
- **cancel()** interrupts an active movement.
- **emergency_stop()** cancels movement and disables PWM outputs.

Movements use either a `smoothstep` or `smootherstep` interpolation profile to provide gradual acceleration and deceleration. The controller also limits movement duration based on each servo's configured maximum speed.

### Initialization and Shutdown
When the physical controller is initialized, it configures the PCA9685 and initializes its internal servo position tracking to the configured resting angles.

Initialization does not command the servos to move to their resting positions. The internal positions are software starting values and do not confirm the actual physical positions of the servos.

When the controller closes, it cancels active movement, disables PWM outputs, and closes the I2C connection.

## 7. Error Handling and Safety

The backend uses a shared control lock to prevent overlapping servo commands, rest operations, preset movements, and connection operations.

Common HTTP status codes:

| Status Code | Meaning |
|---|---|
| `200` | Request completed successfully. |
| `400` | Invalid request data or servo angle. |
| `404` | Unknown servo or movement preset. |
| `409` | Another operation is in progress, or a movement was interrupted. |
| `500` | An internal operation failed. |
| `503` | Physical hardware connection could not be established. |

## 8. Testing

Run the complete test suite from the project root:

\`\`\`bash
python3 -m unittest discover -s tests -v
\`\`\`

The tests cover API behavior, movement presets, servo controller behavior, and connection management.

The current suite contains 72 passing tests. Hardware-related behavior is tested using mocks and simulated execution; physical Raspberry Pi and FRIDA integration have not yet been verified.
