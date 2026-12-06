# Agent Service

A small FastAPI service that sends chat requests to Cohere using LangChain.

## Run locally

Requires Python 3.13 and a Cohere API key.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and replace the placeholder with your Cohere API key.
uvicorn main:app --reload
```

Open `http://localhost:8000/docs` for the interactive API. The service also reads
`COHERE_MODEL`; it defaults to `command-a-03-2025`. The app loads variables from
the local `.env` file. Keep that file private; it is excluded from Git.

## API

- `GET /` — service info
- `GET /health` — health check
- `POST /chat` — ask the configured Cohere model

Example request:

```json
{
  "message": "Explain FastAPI in one sentence.",
  "system_prompt": "You are a concise assistant."
}
```

The `system_prompt` field is optional. Requests without `COHERE_API_KEY` return
HTTP 503. Upstream Cohere errors return HTTP 502 without exposing provider details.

## Deploy to Render

1. Push this repository to GitHub, GitLab, or Bitbucket.
2. In Render, create a new Blueprint and select the repository. Render reads
   `render.yaml` to configure the Python web service.
3. Add your Cohere key as the `COHERE_API_KEY` secret when prompted. You can set
   `COHERE_MODEL` in the service environment if you want to use another model.
4. After deploy, open `https://<your-service>.onrender.com/docs` to try the API.

The Blueprint installs from `requirements.txt`, starts Uvicorn on Render's `$PORT`,
and uses `/health` for its health check.


## Notes
- Start the server `python -m uvicorn main:app --host 127.0.0.1 --port 8000`
