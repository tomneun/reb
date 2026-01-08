#!/bin/bash
# builder/install.sh - Installer for RebelCore Builder Agent

set -e

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "[RebelCore] Installing Builder Agent..."
echo "Project Root: $PROJECT_ROOT"

# 1. Update System
echo "[RebelCore] Updating system packages..."
sudo apt-get update
sudo apt-get install -y git python3 python3-pip wget build-essential

# 2. Install CUDA (if needed)
if ! command -v nvcc &> /dev/null; then
    echo "[RebelCore] Installing CUDA Toolkit..."
    # Using the link from README
    wget -nc https://developer.download.nvidia.com/compute/cuda/12.2.0/local_installers/cuda_12.2.0_535.54.03_linux.run
    sudo sh cuda_12.2.0_535.54.03_linux.run --silent --toolkit
else
    echo "[RebelCore] CUDA detected."
fi

# 3. Install Python Dependencies
echo "[RebelCore] Installing Python requirements..."
pip3 install torch==2.0.1 transformers==4.35.0 accelerate==0.24.0

# 4. Setup Systemd Service
SERVICE_FILE="/etc/systemd/system/rebel-builder.service"
echo "[RebelCore] Configuring systemd service at $SERVICE_FILE..."

# Create service file content
cat <<EOF | sudo tee $SERVICE_FILE
[Unit]
Description=RebelCore Builder Agent
After=network.target

[Service]
User=$USER
WorkingDirectory=$PROJECT_ROOT
ExecStart=/usr/bin/python3 $PROJECT_ROOT/builder/agent.py
Restart=always
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

# 5. Enable Service
echo "[RebelCore] Enabling service..."
sudo systemctl daemon-reload
sudo systemctl enable rebel-builder
# sudo systemctl start rebel-builder

echo "----------------------------------------------------------------"
echo "Installation Complete!"
echo "To start the agent, run: sudo systemctl start rebel-builder"
echo "To check status, run: sudo systemctl status rebel-builder"
echo "----------------------------------------------------------------"
