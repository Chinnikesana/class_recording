#!/bin/bash

echo "=================================="
echo "Classroom Diarizer Backend Setup"
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
echo "⚠️  This may take 10-15 minutes on first run..."
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
fi

echo ""
echo "✓ Setup complete!"
echo ""
echo "To start the backend:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
