@echo off
cd /d "%~dp0"
set PY=py
py -3 -c "import sys" >nul 2>&1 && goto build
set PY=python
python -c "import sys" >nul 2>&1 && goto build
echo Python is NOT installed. Get it from https://www.python.org/downloads/
pause
exit /b 1
:build
for %%F in (pc_monitor.py advice.py page.py make_assets.py) do if not exist %%F echo Missing file %%F - put ALL files of the program into this folder. & pause & exit /b 1
taskkill /f /im PCMonitor.exe >nul 2>&1
if exist dist\PCMonitor.exe copy /y dist\PCMonitor.exe dist\PCMonitor_old.exe >nul 2>&1
if exist dist\PCMonitor.exe del /q dist\PCMonitor.exe >nul 2>&1
if exist dist\PCMonitor.exe echo Close PCMonitor first: tray icon - Exit, then run this file again. & pause & exit /b 1
if exist lib\LibreHardwareMonitorLib.dll goto havelib
echo Downloading the sensor library...
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $r=Invoke-RestMethod https://api.github.com/repos/LibreHardwareMonitor/LibreHardwareMonitor/releases/latest -Headers @{'User-Agent'='pcmonitor'}; $a=$r.assets | Where-Object { $_.name -like '*.zip' -and $_.name -notlike '*NET*' } | Select-Object -First 1; Invoke-WebRequest $a.browser_download_url -OutFile lhm.zip; Expand-Archive lhm.zip -DestinationPath lhm_tmp -Force; New-Item -ItemType Directory -Force lib | Out-Null; Get-ChildItem lhm_tmp -Recurse -Filter *.dll | Copy-Item -Destination lib -Force; Remove-Item lhm.zip,lhm_tmp -Recurse -Force"
if not exist lib\LibreHardwareMonitorLib.dll echo Could not download the sensor library. Put LibreHardwareMonitorLib.dll and HidSharp.dll into a "lib" folder next to this file, then run again. & pause & exit /b 1
:havelib
%PY% -m pip install psutil pystray pillow pyinstaller || goto fail
%PY% make_assets.py || goto fail
%PY% test_pc_monitor.py >nul 2>&1 && echo Tests: OK || echo WARNING: some tests failed, run run_tests.bat to see which
%PY% -m PyInstaller --onefile --noconsole --uac-admin --clean --noconfirm --hidden-import pystray._win32 --add-data "lib;lib" --icon pcmonitor.ico --version-file version_info.txt --name PCMonitor pc_monitor.py || goto fail
echo.
echo DONE: dist\PCMonitor.exe
if exist dist\PCMonitor_old.exe echo Previous version saved as dist\PCMonitor_old.exe
pause
exit /b 0
:fail
echo BUILD FAILED, see the messages above
pause
exit /b 1
