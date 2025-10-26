# Media Inventory MVP — SQLite + Alembic + FastAPI

Quickstart:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger UI.
