Dark Web Intelligence — How it is working (Beginner-friendly)

Overview
--------
This project is a small system that demonstrates a backend service with background workers, storage integration, and a visual dashboard. It collects and processes data (for example: crawls, alerts, NLP classification), stores results, and shows system health and activity in a browser dashboard.

Warning & scope
----------------
This repository is for demonstration. It touches on tools commonly used for web scraping, background task processing, and data storage. Use responsibly and follow all applicable laws and platform terms of service.

High-level components
---------------------
- Backend (FastAPI)
  - What it is: a Python web server framework.
  - What it does here: exposes API endpoints (like `/health`) and serves static files for the dashboard.
  - Why we use it: easy to build HTTP APIs quickly, asynchronous support for concurrent operations.

- Uvicorn
  - What it is: a fast ASGI server.
  - What it does here: it runs the FastAPI application and listens for incoming HTTP requests.

- Celery (Background workers)
  - What it is: a distributed task queue system that runs tasks outside of the web request lifecycle.
  - What it does here: background tasks like crawling, NLP inference, and notifications are executed by Celery workers so the web server stays responsive.

- Redis
  - What it is: an in-memory data store used as a message broker and cache.
  - What it does here: Celery uses Redis as a broker to queue tasks; the app also uses Redis for quick state checks (like worker heartbeats).

- MinIO (S3-compatible storage)
  - What it is: object storage compatible with Amazon S3 APIs.
  - What it does here: stores large artifacts like HTML archives, evidence files, screenshots, or ML model files.

- Flower
  - What it is: a web UI to monitor Celery workers and tasks.
  - What it does here: provides a visual view of worker queues, running tasks, and task history. It runs on port 5555 by default.

- three.js (Frontend 3D)
  - What it is: a JavaScript library for 3D graphics in the browser.
  - What it does here: renders an animated 3D "network globe" on the dashboard to give a dramatic visualization of background activity.

What the project accepts and where to look
------------------------------------------
- Inputs (examples):
  - Database connection: `DATABASE_URL` in `.env` — points to PostgreSQL (user installs PostgreSQL separately).
  - Task messages: background jobs are queued into Redis (broker).
  - Files: evidence and artifacts uploaded to MinIO or stored in `evidence/`.

- Outputs:
  - Web UI (dashboard): served at `/dashboard` on the FastAPI server (default port 8001).
  - API endpoints: several endpoints exist for administration, alerts, and evidence retrieval (see `backend/routers/`).
  - Worker processing: Celery workers run tasks (crawler, nlp, notifications).

How the dashboard animation relates to the system
------------------------------------------------
- The network globe is a purely visual representation: nodes are drawn and packets move along edges to suggest activity (like crawls or messages). Currently it uses mock packet rates; it can be connected to real metrics by implementing a backend endpoint that returns queue sizes, worker counts, and recent events.

How to run the main parts (quick)
---------------------------------
1. Ensure PostgreSQL is installed and running (the project expects you to set up DB manually).
2. Create/activate Python venv and install requirements (prefer to run from project root):

```powershell
py -3.12 -m venv .\venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Start Redis or a Redis-compatible broker; on Windows you can run Redis in WSL or use Memurai.
4. Start Celery workers (example):

```powershell
# from project root, with venv activated
celery -A backend.celery_app worker -Q crawler -n crawler@%h -c 2
celery -A backend.celery_app worker -Q nlp -n nlp@%h -c 2
```

5. Start the web server (from venv):

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```

6. Visit the dashboard at http://127.0.0.1:8001/dashboard and Flower at http://127.0.0.1:5555

Why each tool was chosen (short):
---------------------------------
- FastAPI: modern, async-ready web framework. Easy to write APIs and serve static files.
- Uvicorn: high-performance ASGI server for production-like testing.
- Celery + Redis: a robust, well-known combination for background task processing.
- MinIO: S3-compatible storage that's easy to run locally for development.
- three.js: powerful browser 3D rendering with cross-platform compatibility.
- Flower: quick Celery monitoring UI.

Security notes for a noob
-------------------------
- Secrets: `.env` stores keys like `SECRET_KEY` and `STORAGE_SECRET_KEY`. Keep this file private and never commit it to public repos.
- PostgreSQL: use strong DB passwords and limit DB access to the machine's IPs.
- Network: when exposing the server, always use HTTPS (the current dev server is HTTP only).

Extending the dashboard to real metrics (next steps)
---------------------------------------------------
- Add an API like `/metrics/dashboard` that returns JSON: {workers: n, queued: x, last_crawl: timestamp}
- In `frontend/app.js` replace the mock packet spawn rate with values derived from `queued` or `workers`.
- Optionally add a WebSocket or Server-Sent Events (SSE) endpoint so the dashboard receives pushes instead of polling.

If you want, I can implement the `/metrics/dashboard` endpoint and wire packets to show real queue counts.

If anything is unclear or you'd like the markdown simplified further for complete beginners, tell me which section and I will rewrite it even simpler.
