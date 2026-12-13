# FRIDA Interface

## Project Overview

The **F.R.I.D.A. Interface** is a web-based dashboard developed to control and monitor the FRIDA robot. It provides tools for checking hardware connection status, adjusting individual servos, and executing preset movements.

The application uses a Python Flask backend to handle API requests and manage servo control, along with an HTML, CSS, and JavaScript frontend for user interaction.

The interface supports two operating modes:
- **Simulation Mode:** Allows developers to test the interface and movement commands without connecting to the physical hardware.
- **Physical Mode:** Communicates with the PCA9685 servo driver through the Raspberry Pi's I2C interface to control FRIDA's servos.


## Features

- **Connection Status:** Displays whether the backend is offline, running in simulation mode, or connected to physical hardware.
- **Manual Servo Control:** Adjust individual servo positions using sliders.
- **Preset Movements:** Execute predefined Wave and Point movements.
- **Return to Rest:** Return all servos to their configured resting positions.
- **Movement Status:** Displays Ready, Running, Success, or Error states.
- **Simulation Mode:** Test the application without requiring physical hardware.
- **Control Safety:** Prevents overlapping movements and disables controls while preset movements are running.
- **Hardware Connection Management:** Allows users to connect to or disconnect from the physical servo controller through the interface.

## Project Structure
```bash
FRIDA_Interface/
├── backend/
│   ├── README.md               # Backend documentation
│   ├── app.py                  # Flask application and API endpoints
│   ├── controller.py           # PCA9685 driver and physical servo control
│   ├── movements.py            # Preset movement sequences
│   ├── servo.py                # Legacy servo configuration (currently unused)
│   └── simulated_controller.py # Hardware-free servo controller
├── web/
│   ├── index.html              # Main interface structure
│   ├── style.css               # Interface styling
│   ├── script.js               # Frontend behavior and API communication
│   └── frida.png               # FRIDA image displayed in the interface
├── tests/
│   ├── test_api.py
│   ├── test_movements.py
│   └── test_servo_controller.py
├── requirements.txt
├── start.sh
├── README.md
└── DEPLOYMENT.md

```
For detailed descriptions of backend files and responsibilities, see [Backend Documentation](backend/README.md).

## Application Architecture
The application is divided into three main parts:

### Frontend (web/)
The frontend provides the dashboard that users interact with.

- **index.html** defines the interface layout and controls.
- **style.css** manages the appearance and layout.
- **script.js** handles all the button interactions, sends requests to the Flask backend, and updates connection and movement status.

### Backend (backend/)
The Flask backend receives requests from the frontend and coordinates servo operations.

- **app.py** defines the API endpoints, manages connection and disconnection requests, and selects between simulation and physical control.
- **controller.py** Main servo and hardware-control implementation. Contains the PCA9685 driver, servo configurations, angle limits, motion profiles, and physical movement logic.
- **movements.py** defines preset movement sequences such as Wave and Point.
- **simulated_controller.py** provides a hardware-free implementation for testing movement commands.
- **servo.py** Legacy servo configuration file. Contains an older, simplified set of servo definitions and is not used by the current application.

For API details, movement implementation, hardware configuration, and controller behavior, see [Backend Documentation](backend/README.md).

## Technologies

- Python
- Flask
- Flask-CORS
- HTML
- CSS
- JavaScript
- PCA9685 PWM driver


## Installation

1. Clone the repository:

```bash
git clone https://github.com/rrodr195/FRIDA_Interface.git
cd FRIDA_Interface
```

2. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Start both the backend and frontend servers:

```bash
./start.sh
```

Open your browser and navigate to:

```bash
http://localhost:8000
```

The frontend runs on port 8000, and the Flask backend runs on port 5000.

To stop both servers, press `Ctrl + C` in the terminal running the application.

## Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite covers API functionality, preset movements, and servo controller behavior.

## Current Development Status

The frontend and backend have been implemented and tested locally.

The automated test suite currently contains 72 passing tests. Tests cover API functionality, preset movements, servo controller behavior, and connection management using mocked hardware.

Physical Raspberry Pi deployment, actual I2C communication, servo calibration, and movement testing with the FRIDA robot have not yet been verified.

For proposed Raspberry Pi deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Future Improvements

- Complete physical Raspberry Pi deployment and hardware integration.
- Test servo movements with the physical FRIDA robot.
- Verify servo calibration and safe movement ranges.
- Improve hardware connection monitoring and error handling.
- **Inactivity monitoring:** Add an inactivity warning to notify users when FRIDA has been holding a position without receiving commands for an extended period.
- **Expanded emergency handling:** Further evaluate emergency-stop behavior and safe shut down.
- **Interactive 3D Robot Simulation:** Replace the static FRIDA image with an interactive 3D model that responds to servo commands and preset movements in real time. Explore WebSocket communication to synchronize the model with the backend, allowing developers to visualize robot movements, test functionality, and run offline demonstrations without requiring physical hardware.
