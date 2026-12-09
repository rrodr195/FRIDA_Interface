
#!/bin/bash

# FRIDA Interface Startup Script

# Get the project directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Move to the project directory
cd "$PROJECT_DIR" || exit 1

echo "Starting FRIDA Interface..."

# Activate the Python virtual environment
source "$PROJECT_DIR/venv/bin/activate"

# Start Flask backend
echo "Starting backend on port 5000..."
python "$PROJECT_DIR/backend/app.py" &
BACKEND_PID=$!

# Start frontend server
echo "Starting frontend on port 8000..."
python3 -m http.server 8000 --directory "$PROJECT_DIR/web" &
FRONTEND_PID=$!

# Stop both servers when the script exits
cleanup() {
    echo ""
    echo "Stopping FRIDA Interface..."
    kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null
    wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null
    echo "FRIDA Interface stopped."
}

trap cleanup EXIT
trap 'exit 130' SIGINT
trap 'exit 143' SIGTERM

echo ""
echo "FRIDA Interface is running!"
echo "Frontend: http://localhost:8000"
echo "Backend:  http://127.0.0.1:5000"
echo ""
echo "Press Ctrl+C to stop both servers."

# Keep the script running while either server is active
wait

