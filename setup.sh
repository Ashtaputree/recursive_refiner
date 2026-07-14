#!/bin/bash

# Quick Setup Script for Recursive Answer Refiner
# Run this to set up everything at once

echo "=================================="
echo "Recursive Answer Refiner - Setup"
echo "=================================="
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi
echo "✅ Python OK"
echo ""

# Create virtual environment (optional but recommended)
echo "2. Creating virtual environment..."
python3 -m venv venv
if [ $? -eq 0 ]; then
    echo "✅ Virtual environment created"
    echo "   Activate with: source venv/bin/activate"
else
    echo "⚠️  Virtual environment creation failed (optional, continuing...)"
fi
echo ""

# Install dependencies
echo "3. Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Installation failed"
    exit 1
fi
echo "✅ Dependencies installed"
echo ""

# Create results directory
echo "4. Creating results directory..."
mkdir -p results
echo "✅ Results directory created"
echo ""

echo "=================================="
echo "Setup Complete! 🎉"
echo "=================================="
echo ""
echo "Next steps:"
echo ""
echo "FOR IMMEDIATE DEMO (No API key needed):"
echo "  streamlit run mock_demo.py"
echo ""
echo "FOR FULL VERSION (API key required):"
echo "  1. Get API key from: https://console.groq.com/"
echo "  2. Run: streamlit run app.py"
echo "  3. Enter API key in the sidebar"
echo ""
echo "FOR COMMAND LINE:"
echo "  1. Edit demo.py and add your API key"
echo "  2. Run: python demo.py"
echo ""
echo "=================================="
