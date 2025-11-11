# Deploying to Zeabur

This repo now contains Dockerfiles for both the FastAPI backend (`backend/Dockerfile`) and the React/Vite frontend (`frontend/Dockerfile`). Follow the steps below to run each service on [Zeabur](https://zeabur.com/).

## 1. Prerequisites

1. Fork or push this repository to your own GitHub account (Zeabur needs access to it).
2. Prepare the secrets you want to use in production:
   - `OPENAI_API_KEY`
   - `FMP_API_KEY`
   - (optional) `BASE_CURRENCY`
3. Create a backend URL you will share with the frontend, e.g. `https://on-hand-stock-api.your-zeabur.app`.

## 2. Backend service

1. Create a new Zeabur project and add a service that points at this repository.
2. In **Advanced Settings → Source Directory**, keep it as the repo root and, in **Dockerfile Path**, select `backend/Dockerfile`.
3. Zeabur injects the `PORT` variable automatically; the container listens on it via `uvicorn`.
4. Add environment variables:
   - `ENVIRONMENT=production`
   - `OPENAI_API_KEY=<your key>`
   - `FMP_API_KEY=<your key>`
   - `BASE_CURRENCY=USD` (or another currency code)
5. (Optional) Enable a persistent disk and mount it at `/app/backend/storage/uploads` so uploaded screenshots survive restarts.
6. Deploy the service and note the public URL (e.g. `https://on-hand-stock-api.zeabur.app`).

## 3. Frontend service

1. Add a second service in the same Zeabur project.
2. Keep the repo root as the source directory and set **Dockerfile Path** to `frontend/Dockerfile`.
3. Set the environment variable `VITE_API_BASE_URL=https://on-hand-stock-api.zeabur.app` (replace with your backend’s URL). Zeabur will use this value during the build so the static bundle points to the correct API host.
4. Deploy; the container serves the compiled Vite bundle through `serve` on the Zeabur-provided `PORT`.

## 4. Custom domains and redeploys

- Attach custom domains via Zeabur’s UI once both services are healthy.
- Updating either service only requires pushing new commits to GitHub; Zeabur automatically rebuilds the Docker image.
- When the backend URL changes, update `VITE_API_BASE_URL` and redeploy the frontend so the new host is baked into the bundle.
