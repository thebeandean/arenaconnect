#!/bin/bash
# Arena Connect - Start Backend
# Mac/Linux shell script

echo "========================================"
echo "Starting Arena Connect Backend API"
echo "========================================"
echo ""

cd backend
source venv/bin/activate
python app.py

