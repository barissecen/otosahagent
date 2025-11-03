#!/bin/bash

# Script to start the backend server using uv

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment with uv..."
    uv venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found!"
    echo "Please copy env.example to .env and configure it."
    exit 1
fi

# Install dependencies using uv
echo "Installing dependencies with uv..."
uv pip install -r requirements.txt

# Start the backend server
echo "Starting backend server..."
python -m backend.main

