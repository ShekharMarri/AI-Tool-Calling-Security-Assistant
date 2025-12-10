#!/bin/bash

# AI Tool-Calling Security Assistant Startup Script

echo "🚀 Starting AI Security Assistant..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8+"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+"
    exit 1
fi

# Start backend
echo "📦 Starting Backend Server..."
cd backend
python3 main.py &
BACKEND_PID=$!
echo "✅ Backend started (PID: $BACKEND_PID) on http://localhost:8000"

# Wait for backend to start
sleep 3

# Start frontend
echo ""
echo "🎨 Starting Frontend Server..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID)"

echo ""
echo "✅ All services started successfully!"
echo ""
echo "📍 Access the application at: http://localhost:3000"
echo "📍 API documentation at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services..."

# Trap Ctrl+C to kill both processes
trap "echo ''; echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

# Wait for both processes
wait
