@echo off
pip install -r requirements.txt
python preprocess.py
python evaluate.py
python -m uvicorn app:app --port 8000
