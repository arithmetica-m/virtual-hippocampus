@echo off
rem Runs the memory panel app on the fictional DEMO data (build it first: python scripts\demo_seed.py)
cd /d "%~dp0.."
set MEMORY_APP_DATA=%~dp0..\data\app_demo
python app\server.py --port 8765
