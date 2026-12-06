# PhishLens - Email Phishing & Spam Analyzer
Team N2: Sarthak Chopra, Barjinder Singh

## Run (3 ways)
**A. One command (Mac/Linux):**  `bash run.sh`   then open http://127.0.0.1:5000

**B. VS Code:** File > Open Folder > phishlens. Install the Python extension if asked.
  1. Terminal > Run Task > "PhishLens: first-time setup" (only once).
  2. Press F5 (Run and Debug > "PhishLens: run app"), or Terminal > Run Task > "PhishLens: start server".
  3. Open http://127.0.0.1:5000

**C. Terminal:**
    python3 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python make_dataset.py && python ml.py
    python app.py

## How it works
1. features.py  - parser (headers, clickable links, HTML cleanup, SPF/DKIM/DMARC) + rule engine (8 signal types).
2. ml.py        - TF-IDF + Logistic Regression, 3 classes (legitimate / spam / phishing).
3. engine.py    - risk = 0.7 x rule score + 0.3 x ML score; look-alike domain or failed authentication => minimum 60.
4. gmail_client.py + app.py - Gmail via App Password (IMAP, read-only) or Google OAuth; Flask API + SQLite history.
5. templates/ + static/ - dashboard (gauge, donut, inbox table, explanation panel).

## Honest limitation
The bundled dataset is synthetic, so the ML numbers are not meaningful. Replace data/dataset.csv with a real public
dataset (Kaggle Phishing Email Dataset / SpamAssassin / Enron), run `python ml.py`, and report those results.
