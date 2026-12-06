#!/bin/bash
# One command to run PhishLens:  bash run.sh
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt
[ -f data/dataset.csv ] || python make_dataset.py
python ml.py > /dev/null     # (re)train so the model matches this machine
echo "Open http://127.0.0.1:5000  (Ctrl+C to stop)"
python app.py
