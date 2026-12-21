#!/usr/bin/env bash
set -euo pipefail
sudo apt update
sudo apt install -y \
  python3-picamera2 \
  python3-opencv \
  python3-rpi.gpio \
  python3-serial \
  python3-venv \
  libzbar0

echo "System dependencies installed. Create a venv with --system-site-packages, then run:"
echo "  pip install -r requirements-pi.txt"
