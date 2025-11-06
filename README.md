# chatapi (FastAPI)

Minimal notes for deploying this FastAPI app.

Quick start (local, with virtualenv):

1. Create and activate venv (Windows PowerShell):

```powershell
python -m venv env; .\env\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create `.env` from `.env.example` and set values.

3. Start dev server:

```powershell
uvicorn main:app --reload
```

- Deploy options
- Heroku-like: use `Procfile` (requires `gunicorn`) or `start.sh` in containers/VMs.

Render (recommended for this repo)

1. Push this repository to GitHub (or connect your repo in Render).
2. In the Render dashboard, create a new **Web Service** and connect the repository.
	- Build command: `pip install -r requirements.txt`
	- Start command: `gunicorn -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:$PORT --workers 2`
3. Add the following Environment Variables in the Render service settings (do NOT commit `.env`):
	- `DATABASE_URL` (Postgres connection string)
	- `SECRET_KEY`
	- `ACCESS_TOKEN_EXPIRE_MINUTES`
	- `ALLOWED_ORIGINS`

Notes
- `requirements.txt` is pinned to versions used during preparation. If you update packages, regenerate the file with `pip freeze > requirements.txt`.
- Ensure `SECRET_KEY` and DB credentials are set in environment variables.
