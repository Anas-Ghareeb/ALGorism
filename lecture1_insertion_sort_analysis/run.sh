#!/usr/bin/env bash
# macOS / Linux
python3 -m pip install -r requirements.txt
python3 -m pytest -q
python3 main.py all
