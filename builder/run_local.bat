@echo off
echo [RebelCore] Starting Builder Agent (Local Windows Mode)...
echo [RebelCore] Note: specific Linux features (systemd) are disabled.

python builder/agent.py

pause
