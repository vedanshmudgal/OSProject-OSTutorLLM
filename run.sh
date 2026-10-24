#!/bin/bash
pip install -r requirements.txt
python3 preprocess.py
python3 evaluate.py
python3 -m uvicorn app:app --port 8000
