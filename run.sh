#!/bin/bash

# Canadian Pay Calculator - Server Startup Script
# This script starts the Flask development server

echo "🚀 Starting Canadian Pay Calculator server..."
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Please run this script from the project root directory."
    exit 1
fi

# Start the server
echo "📍 Server will be available at: http://localhost:5000"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

uv run python app.py
