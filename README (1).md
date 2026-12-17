# Python Banking Management (Web)

Built with Python, Flask, SQLite, HTML and CSS.

## Setup and run
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000 in a browser.

## Test
    python -m unittest discover -v

## Features
Open account, PIN login (hashed), balance, deposit, withdraw, transfer, last 10 transactions.

## Files
- app.py: web routes
- bank/: database and banking logic
- templates/: HTML pages
- static/style.css: styling
- tests/: unit tests for the banking logic

Data is saved in bank.db. For learning only, not for real banking use.
