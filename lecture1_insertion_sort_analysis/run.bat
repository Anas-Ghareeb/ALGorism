@echo off
REM Windows: double-click this file (Python must be installed and on PATH)
python -m pip install -r requirements.txt
python -m pytest -q
python main.py all
pause
