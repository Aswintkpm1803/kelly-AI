Docker: Build and run the Kelly app locally

Prerequisites
- Docker Desktop installed and running on your machine.
- Your `OPENROUTER_API_KEY` available (do NOT commit it into the repo).

Build the image (from project root):

```powershell
docker build -t kelly-ai:latest .
```

Run the container (pass API key via env):

```powershell
docker run --rm -p 5000:5000 -e OPENROUTER_API_KEY="your_openrouter_key_here" kelly-ai:latest
```

Alternative: pass an env-file (if you have a `.env` with the key):

```powershell
docker run --rm --env-file .env -p 5000:5000 kelly-ai:latest
```

Then open http://127.0.0.1:5000 in your browser.

Notes
- The container runs the Flask server (`server.py`) which serves the static frontend and exposes the API on port 5000.
- Keep your API key secret. For production deployments, use the host's secret management.
