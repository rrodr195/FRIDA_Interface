# FRIDA Interface

## Project Overview

The **F.R.I.D.A. Interface** is a web-based dashboard for controlling and monitoring the FRIDA robot. It provides tools for checking connection status, adjusting individual servos, and executing preset movements.

The application uses a Python Flask backend to handle API requests and communicate with the servo controller, along with an HTML, CSS, and JavaScript frontend for user interaction.

## Features

- **Connection Status:** Displays whether the backend is offline, running in simulation mode, or connected to physical hardware.
- **Manual Servo Control:** Adjust individual servo positions using sliders.
- **Preset Movements:** Execute predefined Wave and Point movements.
- **Return to Rest:** Return all servos to their configured resting positions.
- **Movement Status:** Displays Ready, Running, Success, or Error states.
- **Simulation Mode:** Test the application without requiring physical hardware.
- **Control Safety:** Prevents overlapping movements and disables controls while preset movements are running.

## Technologies

- Python
- Flask
- Flask-CORS
- HTML
- CSS
- JavaScript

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

`http://localhost:8000`

The frontend runs on port 8000, and the Flask backend runs on port 5000.

To stop both servers, press `Ctrl + C` in the terminal running the application.

## Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite covers API functionality, preset movements, and servo controller behavior.

## Current Development Status

The web interface and backend have been implemented and tested locally in simulation mode. The automated test suite currently contains 68 passing tests.

Physical Raspberry Pi deployment, Arduino integration, and network access from other devices have not yet been verified.

For proposed Raspberry Pi deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Future Improvements

- Complete physical Raspberry Pi deployment and hardware integration.
- Configure and verify network access from other devices.
- Test servo movements with the physical FRIDA robot.
- Improve hardware connection monitoring and error handling.
- **Interactive 3D Robot Simulation:** Replace the static FRIDA image with an interactive 3D model that responds to servo commands and preset movements in real time. Explore WebSocket communication to synchronize the model with the backend, allowing developers to visualize robot movements, test functionality, and run offline demonstrations without requiring physical hardware.
