#!/bin/bash
# Render build script

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Building graph from connectors..."
python -m scripts.cli ingest

echo "Build complete!"
