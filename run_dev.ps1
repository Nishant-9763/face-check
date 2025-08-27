# PowerShell script to run FastAPI dev server
$env:PYTHONPATH = "app"
python -m uvicorn app.main:app --reload
