#!/bin/bash

# Dataset Download Helper Script
# This script downloads the financial dataset from Kaggle

set -e

DATASET_NAME="shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies"
DATA_DIR="data"

echo "=========================================="
echo "Financial Pipeline - Dataset Downloader"
echo "=========================================="
echo ""

# Check if kaggle is installed
if ! command -v kaggle &> /dev/null; then
    echo "❌ Kaggle CLI not found"
    echo "Installing kaggle..."
    pip install kaggle
fi

# Check for Kaggle credentials
if [ ! -f ~/.kaggle/kaggle.json ]; then
    echo "❌ Kaggle API credentials not found"
    echo ""
    echo "Please set up Kaggle API credentials:"
    echo "1. Go to https://www.kaggle.com/settings"
    echo "2. Scroll to 'API' section"
    echo "3. Click 'Create New Token' (downloads kaggle.json)"
    echo "4. Run these commands:"
    echo "   mkdir -p ~/.kaggle"
    echo "   mv ~/Downloads/kaggle.json ~/.kaggle/"
    echo "   chmod 600 ~/.kaggle/kaggle.json"
    echo ""
    echo "OR download manually:"
    echo "1. Visit: https://www.kaggle.com/datasets/$DATASET_NAME"
    echo "2. Click 'Download'"
    echo "3. Extract and move CSV to $DATA_DIR/ folder"
    exit 1
fi

# Create data directory if it doesn't exist
mkdir -p "$DATA_DIR"

echo "📥 Downloading dataset from Kaggle..."
echo "Dataset: $DATASET_NAME"
echo ""

# Download dataset
kaggle datasets download -d "$DATASET_NAME" -p "$DATA_DIR"

echo ""
echo "📦 Extracting files..."

# Find and extract the zip file
cd "$DATA_DIR"
ZIP_FILE=$(ls *.zip 2>/dev/null | head -n 1)

if [ -z "$ZIP_FILE" ]; then
    echo "❌ No ZIP file found"
    exit 1
fi

unzip -o "$ZIP_FILE"
rm "$ZIP_FILE"

echo ""
echo "✅ Dataset downloaded successfully!"
echo ""
echo "Files in $DATA_DIR:"
ls -lh *.csv 2>/dev/null || echo "No CSV files found"

echo ""
echo "=========================================="
echo "Next steps:"
echo "1. Run the quick demo: python examples/quickstart_5_minutes.py"
echo "2. Or open Jupyter: jupyter notebook examples/complete_pipeline_demo.ipynb"
echo "=========================================="
