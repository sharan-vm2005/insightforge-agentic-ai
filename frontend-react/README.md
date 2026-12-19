# InsightForge — React frontend

A separate React/Vite interface for InsightForge's existing FastAPI backend. Your
original Streamlit frontend, LangGraph workflow, SQLite database and AWS deployment
configuration remain unchanged.

## 1. Place this folder in your existing repository

```text
insightforge-agentic-ai/
├── agents/
├── backend/
├── frontend/          # existing Streamlit UI (keep it)
├── frontend-react/    # this new UI
├── storage/
└── ...                # all other existing project files
```

## 2. Install and run (Windows PowerShell)

Install Node.js 22 LTS (22.12+), or use a compatible newer version. The package
requires Node 20.19+ within the 20.x line, or 22.12+.

Terminal 1 — from the original project root, with your existing virtual environment:

```powershell
cd D:\projects\insightforge-agentic-ai
.\venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Terminal 2 — React:

```powershell
cd D:\projects\insightforge-agentic-ai\frontend-react
node -v
npm.cmd ci
npm.cmd run dev
```

Open http://127.0.0.1:5173 in your browser. The backend should show as connected.
The existing Streamlit UI can continue running in another terminal using its
original launch command, normally from the repository root:

```powershell
python -m streamlit run frontend/app.py
```

React and Streamlit use the same backend and saved records.

## 3. Configuration

Vite proxies same-origin `/api/*` requests to `http://127.0.0.1:8001`,
removing the `/api` prefix. No CORS change or backend code change is expected.
If you use a different backend address, copy `.env.example` to `.env.local`
inside this folder, edit BACKEND_URL, and restart Vite.

Keep Gemini, Tavily and AWS credentials in the existing Python backend configuration.
Never put them into React environment variables or browser code.

## 4. What is included

- Research query form, prompt examples and optional CSV upload (up to 5 MiB).
- Report history with search/filter for the loaded page, selection and deletion.
- Report sections, citation links, claim verification and dataset statistics.
- Execution logs, health check, PDF and JSON downloads.
- Clearly labeled synthetic demo preview, with live generation/deletion disabled.
- Layout adapts to desktop and mobile screens.

The UI expects the following existing API contract:

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | API connection and configuration |
| POST | /research | JSON query (csv_data null) |
| POST | /research/upload | multipart query + file |
| GET | /reports?limit=25&offset=0 | report summaries |
| GET | /reports/{id} | full saved report |
| DELETE | /reports/{id} | delete report |
| GET | /reports/{id}/pdf | backend-generated PDF |

Research requests can take several minutes. The frontend waits for the complete
response; it does not invent live agent progress. A provider outage or timeout is
still a backend issue. Check Uvicorn logs before retrying; a timed-out workflow
could have completed and saved a report.

## 5. Build and test

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run preview
```

The production build is in `dist/` (do not commit it unless required).
The preview command is intended for local verification only. For public hosting,
serve the static build behind a reverse proxy with `/api` forwarded to FastAPI
and appropriate authentication, HTTPS, timeouts, rate limits and authorization.
This package is not a public production deployment.

If npm reports a missing native binding on Windows, first confirm your Node
version and architecture. Try a clean reinstall with `npm.cmd ci`; if it still
fails, remove node_modules and try `npm.cmd install` to resolve platform-specific
optional dependencies. Do not copy node_modules from another machine.

## Integration note

The source was built and its API helper tests run independently; the original
Windows repository is not part of this package. Use the live FastAPI service to
verify that the actual response schemas match the expected contract. The demo
is synthetic and must not be interpreted as real research.
