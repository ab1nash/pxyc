#!/bin/bash

echo "Finding backend processes..."

# Find all backend processes (main.py, uvicorn, or related multiprocessing)
PIDS1=$(pgrep -f "python.*main.py" 2>/dev/null || true)
PIDS2=$(pgrep -f "uvicorn.*app.main:app" 2>/dev/null || true)
PIDS3=$(pgrep -f "multiprocessing.*spawn_main" 2>/dev/null || true)
PIDS4=$(lsof -t -i:8001 2>/dev/null || true)
PIDS5=$(lsof -t -i:8000 2>/dev/null || true)
PIDS="$PIDS1 $PIDS2 $PIDS3 $PIDS4 $PIDS5"

if [ -z "$PIDS" ]; then
    echo "No backend processes found."
    exit 0
fi

echo "Found processes: $PIDS"

# Kill them
for PID in $PIDS; do
    echo "Killing process $PID..."
    if kill -9 $PID 2>/dev/null; then
        echo "Killed $PID"
    elif sudo kill -9 $PID 2>/dev/null; then
        echo "Killed $PID (with sudo)"
    else
        echo "Failed to kill $PID"
    fi
done

echo "Done."