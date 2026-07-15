cd /d D:\GitRepos\zhilinkserver
python -m pip install -r requirements.txt
cd src\backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
