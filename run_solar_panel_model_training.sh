#!/bin/bash

# Activate virtual environment
source .venv/bin/activate

# Run the training script
python services/solar_panel/solar_panel_prototype/train_detr.py
