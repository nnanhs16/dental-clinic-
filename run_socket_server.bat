@echo off
cd /d "%~dp0"
python -m server.socket_server
pause
