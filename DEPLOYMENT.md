# F.R.I.D.A Interface Deployment Guide

## Overview
This guide describes the proposed deployment of the FRIDA Interface on a Raspberry Pi.

The FRIDA Interface is a web-based dashboard that allows users to monitor and control FRIDA through a browser.

The application consists of two main components:

- **Backend:** A Python Flask server that handles API requests and communicates with the servo controller.
- **Frontend:** An HTML, CSS, and JavaScript interfface that displays robot status and provides servo controls.

## Deployment Architecture
The intended deployment places both the frontend and the backend on the Raspberry Pi, allowing other devices on the same network to access the interface through a web browser. The Raspberry Pi would act as the host computer, running both servers. Other devices such as a laptop or tablet, can access the interface through a web browser over the network.

|**Component** |**Port** |**Purpose**|
| - | - | - |
| Frontend | 8000 | Serves the web interface |
| - | - | - |
| Backend | 5000 | Handles the API requests and robot commands |
| - | - | - |

Both servers run on the Raspberry Pi. The user accesses the frontend through port 8000, while the frontend communicates with the backend through port 5000.

**Important:** Raspberry Pi deployment, physical hardware integration, and network access have not yet been verified. This guide documents the proposed deployment process based on the current application implmentation.

## Requirements

The proposed deployment requires:

- A Raspberry Pi with Raspberry Pi OS installed
- Python 3 and pip
- Git
- Network connectivity between the Raspberry Pi and the device accessing the interface
- FRIDA hardware and a compatible servo controller for physical operation

**Note:** Physical hardware is not required when running the application in simulation mode.


## Repository Setup

### **Step 1: Open a Terminal on the Raspberry Pi**
The Raspberry Pi can be accessed directly using a connected monitor or a screen sharing on your local computer to connect to the Raspberry Pi.

### **Step 2: CLone the Repository**

Clone the project from GitHub:
```bash
git clone <SSH_LINK>
```

Navigate into the project directory
```bash
cd FRIDA_Interface
```

### **Create a virtual Environment**
You must create an isolated Python environment. From the project root, if it is not already made run:
```bash
python3 -m venv venv
```

Otherwise, to activate it run:
```bash
source venv/bin/activate

### **Step 3: Install Dependencies***
Install the requires Python packages:
```bash
pip install -r requirments.txt
```

### **Step 4: Starting the Application**
Both the frontend and backend are started from the Raspberry Pi's terminal.

To start both servers, from the project root run:
```bash
./start.sh
```

The startup script launches both servers:
- **Frontend Server:** Runs on port 8000 and serves the web interface.
- **Backend Server:** Runs on port 5000 and handles API request.

Both servers must remain running while the interface is being used.

To stop the application, press `Ctrl + C` in the terminal running the startup script.


## Accessing the Interface

### **Step 1: Find the Raspberry Pi's IP Address**

When deployed on a Raspberry Pi, other devices on the same network should be able to access the interface using the Rasperry Pi's IP address.

To find the Raspberry Pi's IP address,open another terminal or terminal session and run:
```bash
hostname -I
```
### **Step 2: Open the Interface from Another Device**

On a laptop, tablet, or other device connected to the same network, open a web browser.

Enter the following address, replacig the placeholder with the Raspberry Pi's IP address:
```bash
http://<RASPBERRY_PI_IP>:8000
```
Where you would replace `<RASPBERRY_PI_IP>` with the Raspberry Pi's actual IP address.
For example, it might look like this:
```bash
http://192.670.1.100:800
```
The browser will load the frontend hosted by the Raspberry Pi.

### **Step 3: Frontend to Backend Communication**
The frontend communicates ith the Flask backend using API requests. The current JavaScript configuration uses:
```bash
const API_BASE_URL = `http://{$window.location.hostname}:5000`;
```
This allows the frontend to use the same hostname as the Raspberry Pi's frontend address while communicating with the backend on port 5000.

For example:

- Frontend: http://192.168.1.100:8000
- Backend: http://192.168.1.100:5000

Both ports must be reachable from the device accessing the interface.

## Network Configuration Considerations
For remote access to work:

- The Raspberry Pi and the accessing device must have network connectivity to each other.
- The frontend server must be accessible on port 5000.
- The Flask backend must allow the requires connections.
- The network must permit communication between devices.

Considering that FRIDA will be connected through the internet via camous Wi-Fi, there may be restrictions that prevent devices from communicating directly with each other. Network policies and device registration requirements should be checked before deployment.

**Note:** Access from another device and deployment on the Cal Poly campus network have not yet been verified.

## Simulation and Physical Hardware Modes
The application supports simulation mode, allowing developers to run and test the interface without connecting to the physical FRIDA robot.

In simulation mode:
- The Flask backend runs normally.
- API requests can be tested.
- Servo commands and preset movements can be executed through the simulated controller.
- The interface can be tested without physical servo movement.

For physical operation, the Raspberry Pi must be configured to communicate with the actual servo controller and FRIDA hardware.

Physical hardware integration and movement testing remain future work.

## Troubleshooting

### The Interface Does Not Load
- Verify that the startup script is running on the Raspberry Pi.
- Confirm that the frontend server is running on port 8000
- Check that the correct Raspberry Pi IP address is being used
- Verify network connectivity between devices

### The Interface Loads but Controls Do Not Work
- Confirm the Flask backend is running on port 5000
- Check that the backend is accessible from the device's browser
- Review the Flask terminal output for errors
- Verify that the network or firewall rules are not blocking port 5000

### Backend Cannot Connect to Physical Hardware
- Confirm that the servo controller is properly connected.
- Verify the hardware configuration
- Check that the application is running in the intended hardware mode
- Review backend error messages

## Current Deployment Status
The frontend and backend have been implemented and tested locally in simulation mode.
The automated test suite currently contains 68 passing tests.
The following items remain unverified:

- Deployment and execution on a physical Raspberry Pi.
- Communication with the physical Arduino and servo hardware.
- Accessing the interface from another device over a network.
- Connectivity and firewall requirements on the Cal Poly campus network.

The deployment instruction in this document describe the intended architecture and setup process, not a confirmed physical deployment.

## Future Improvements
- Complete Raspberry Pi deployment and physical hardware integration.
- Verify network connectivity and remote browser access.
- Configure automatic startup when the Raspberry Pi boots.
- Explore secure remote access and network configuration.
- Implement an interactive 3D FRIDA simulation for offline demonstrations and testing.
