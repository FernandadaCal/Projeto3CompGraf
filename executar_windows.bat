@echo off
cd /d "%~dp0"
set WGPU_BACKEND_TYPE=D3D12
python python/main.py
pause