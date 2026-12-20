@echo off
cd /d "%~dp0"
py -3 test_pc_monitor.py || python test_pc_monitor.py
pause
