# Demo 3 — Pro deployment with CI/CD (SamDeploy demo)

▶ Live demo: https://samdeploy-demo-pro.onrender.com (free hosting — may take ~30s to wake)

> **Demo project, not client work.** Built by SamDeploy to show proof for the
> **Pro package — ₹9,999**: AWS/VPS setup, Docker + CI/CD pipeline, database,
> backups, handover document, 7 days' post-launch support.

A Python (Flask) app — a different language from Demo 2, to back SamDeploy's
"any language" offer — deployed automatically: push to `main`, GitHub Actions
builds, tests and deploys to the server over SSH.

## What this proves
- CI/CD pipeline (`.github/workflows/deploy.yml`): test → build → deploy on push
- Dockerised Python app with a health endpoint
- Secrets kept in GitHub Actions secrets, never in code
- Rollback-friendly deploys (previous image kept on the server)
- Full handover document (`HANDOVER.md`)

## Run locally / on the server
```bash
docker build -t samdeploy-demo-pro .
docker run -d --restart unless-stopped -p 80:8000 --name demo-pro samdeploy-demo-pro
curl http://localhost/health
```

## CI/CD setup (one time)
In the GitHub repo: Settings → Secrets and variables → Actions, add
`SERVER_HOST`, `SERVER_USER`, `SERVER_SSH_KEY` (a dedicated deploy key whose
public half is on the server — never a personal password). After that, every
push to `main` deploys automatically.

## Packages
Basic ₹3,000 · Standard ₹4,999 · Pro ₹9,999
SamDeploy — fixed-cost application deployment, exact handover date agreed upfront.
