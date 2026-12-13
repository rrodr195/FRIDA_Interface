# FRIDA Interface Deployment Guide

## Overview

This guide describes the proposed deployment of the FRIDA Interface on a Raspberry Pi.

The FRIDA Interface is a web-based dashboard that allows users to monitor and control FRIDA through a browser.

The application consists of two main components:

- **Backend:** A Python Flask server that handles API requests and communicates with the servo controller.
- **Frontend:** An HTML, CSS, and JavaScript interface that displays robot status and provides servo controls.

## Deployment Architecture

The intended deployment places both the frontend and backend on the Raspberry Pi. This allows other devices on the same network to access the interface through a web browser.

The Raspberry Pi acts as the host computer, running both servers. Other devices, such as laptops or tablets, can access the interface over the network.

| Component | Port | Purpose |
|---|:---:|---|
| Frontend | 8000 | Serves the web interface |
| Backend | 5000 | Handles API requests and robot commands |

Both servers run on the Raspberry Pi. The user accesses the frontend through port 8000, while the frontend communicates with the backend through port 5000.

**Important:** Raspberry Pi deployment, physical hardware integration, and network access have not yet been verified. This guide documents the proposed deployment process based on the current application implementation.

## Requirements

The proposed deployment requires:

- A Raspberry Pi with Raspberry Pi OS installed.
- Python 3 and pip.
- Git.
- Network connectivity between the Raspberry Pi and the device accessing the interface.
- FRIDA hardware and a compatible servo controller for physical operation.

**Note:** Physical hardware is not required when running the application in simulation mode.

## Repository Setup

### Step 1: Open a Terminal on the Raspberry Pi

The Raspberry Pi can be accessed directly using a connected monitor and keyboard or remotely through SSH from another computer.

### Step 2: Clone the Repository

Clone the project from GitHub:

```bash
git clone git@github.com:rrodr195/FRIDA_Interface.git
```

Navigate into the project directory:

```bash
cd FRIDA_Interface
```

### Step 3: Create and Activate a Virtual Environment

Create an isolated Python environment from the project root:

```bash
python3 -m venv venv
```

Activate the environment:

```bash
source venv/bin/activate
```

If the virtual environment cannot be created because the `venv` module is missing, install the required system package for your Raspberry Pi OS version.

### Step 4: Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Step 5: Start the Application

Both the frontend and backend are started from the Raspberry Pi's terminal.

From the project root, run:

```bash
./start.sh
```

The startup script launches both servers:

- **Frontend Server:** Runs on port 8000 and serves the web interface.
- **Backend Server:** Runs on port 5000 and handles API requests.

Both servers must remain running while the interface is being used.

To stop the application, press `Ctrl + C` in the terminal running the startup script.

## Accessing the Interface

### Step 1: Find the Raspberry Pi's IP Address

To find the Raspberry Pi's IP address, open another terminal session and run:

```bash
hostname -I
```

The command displays the IP addresses assigned to the Raspberry Pi. Use the address associated with the network shared by the accessing device.

### Step 2: Open the Interface from Another Device

On a laptop, tablet, or other device connected to the same network, open a web browser.

Enter the following address, replacing the placeholder with the Raspberry Pi's actual IP address:

```text
http://<RASPBERRY_PI_IP>:8000
```

For example:

```text
http://192.168.1.100:8000
```

The browser should load the frontend hosted by the Raspberry Pi.

### Step 3: Frontend-to-Backend Communication

The frontend communicates with the Flask backend using API requests.

The current JavaScript configuration uses:

```javascript
const API_BASE_URL = `http://${window.location.hostname}:5000`;
```

This allows the frontend to use the same hostname as the Raspberry Pi's frontend address while communicating with the backend on port 5000.

For example:

- Frontend: `http://192.168.1.100:8000`
- Backend: `http://192.168.1.100:5000`

Both ports must be reachable from the device accessing the interface.

## Network Configuration Considerations

For remote access to work:

- The Raspberry Pi and the accessing device must have network connectivity to each other.
- The frontend server must be accessible on port 8000.
- The Flask backend must be accessible on port 5000.
- The network must permit communication between devices.
- Any applicable firewall rules must allow the required connections.

Because FRIDA may be connected through Cal Poly campus Wi-Fi, network restrictions could prevent devices from communicating directly with each other. Network policies and device registration requirements should be checked before deployment.

**Note:** Access from another device and deployment on the Cal Poly campus network have not yet been verified.

The current configuration uses HTTP rather than HTTPS and is intended for controlled development and testing environments. Do not expose the application directly to the public internet without appropriate security measures.

## Simulation and Physical Hardware Modes

The application supports simulation mode, allowing developers to run and test the interface without connecting to the physical FRIDA robot.

In simulation mode:

- The Flask backend runs normally.
- API requests can be tested.
- Servo commands and preset movements can be executed through the simulated controller.
- The interface can be tested without physical servo movement.

For physical operation, the Raspberry Pi must be configured to communicate with the actual servo controller through its I2C interface.

Physical hardware integration and movement testing remain future work.

## Troubleshooting

### The Interface Does Not Load

- Verify that the startup script is running on the Raspberry Pi.
- Confirm that the frontend server is running on port 8000.
- Check that the correct Raspberry Pi IP address is being used.
- Verify network connectivity between devices.

### The Interface Loads but Controls Do Not Work

- Confirm that the Flask backend is running on port 5000.
- Check that the backend is accessible from the device's browser.
- Review the Flask terminal output for errors.
- Verify that network or firewall rules are not blocking port 5000.

### Backend Cannot Connect to Physical Hardware

- Confirm that the servo controller is properly connected.
- Verify that I2C is enabled and available on the Raspberry Pi.
- Check the I2C bus and PCA9685 address configuration.
- Review backend error messages.
- Confirm that the application is running on the Raspberry Pi rather than a computer without access to the hardware.

## Current Deployment Status

The frontend and backend have been implemented and tested locally in simulation mode.

The automated test suite currently contains 72 passing tests. Tests cover API functionality, preset movements, servo controller behavior, and connection management using mocked hardware.

The following items remain unverified:

- Deployment and execution on a physical Raspberry Pi.
- Communication with the physical PCA9685, Arduino, and servo hardware.
- Accessing the interface from another device over a network.
- Connectivity and firewall requirements on the Cal Poly campus network.
- Physical servo calibration and movement testing.

The deployment instructions in this document describe the intended architecture and setup process, not a confirmed physical deployment.

## Future Improvements

- Complete Raspberry Pi deployment and physical hardware integration.
- Verify network connectivity and remote browser access.
- Configure automatic startup when the Raspberry Pi boots.
- Explore secure remote access and network configuration.
- Implement an interactive 3D FRIDA simulation for offline demonstrations and testing.
