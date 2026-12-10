SMART EXPENSE & BUDGET TRACKER — FLASK WEB VERSION

WINDOWS / VS CODE SETUP
1. Install Python 3.10 or newer.
2. Extract this ZIP file.
3. Open the extracted smart_expense_budget_flask folder in VS Code.
4. Select Terminal > New Terminal.
5. Create a virtual environment:
   py -m venv .venv
6. Activate it in PowerShell:
   .\.venv\Scripts\Activate.ps1
   If activation is blocked, use Command Prompt:
   .venv\Scripts\activate.bat
7. Install Flask:
   python -m pip install -r requirements.txt
8. Start the website:
   python app.py
9. Open Chrome and visit:
   http://127.0.0.1:5000

Keep the terminal open while using the website. Press Ctrl+C to stop it.

DATA
Expenses and budgets are stored locally in expenses.json.
To reuse data from your original CLI project, copy its expenses.json
into this project folder before starting the app. The original JSON
format is supported.

FEATURES
Add/delete expenses, automatic category guess, month/category filters,
monthly and category budgets, 80% warning, over-budget alert, CSV/JSON export.

This runs locally on your computer. It is not publicly hosted on the internet.
