# Sample handover document — Demo 3 (Pro)
Project: demo-pro-cicd (SamDeploy demo, not client work)
Live URL: [add after deploy] · Deployed on: [date] · Package: Pro ₹9,999 (demo)
## Architecture
Python/Flask app in Docker on [VPS/AWS], Nginx/HTTPS via Let's Encrypt,
GitHub Actions CI/CD: push to main → tests → build → SSH deploy.
## How to deploy an update
Push to `main`. Watch the Actions tab; a green run means the new version is live.
## Rollback
On the server: `docker images` to find the previous image, then re-run it.
## Backups
[Schedule + location — Pro package includes backup setup.]
## Access handed over
Server, domain, GitHub repo and CI/CD secrets stay with the owner; remove
temporary deployment access after handover.
## Support
Pro package includes 7 days' post-launch support from go-live: [end date].
