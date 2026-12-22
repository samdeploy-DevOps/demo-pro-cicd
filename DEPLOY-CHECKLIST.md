# Demo 3 deploy checklist — Pro (₹9,999 proof)
- [ ] Upload this folder to the SamDeploy GitHub organization as public repo `demo-pro-cicd`
- [ ] On the server: install Docker; create a dedicated deploy user + SSH key pair
- [ ] Add GitHub Actions secrets: SERVER_HOST, SERVER_USER, SERVER_SSH_KEY (never commit these)
- [ ] Push a small change to `main` and watch Actions go green: test → deploy
- [ ] Open the live URL; confirm `/health` returns ok and the page shows the deploy time
- [ ] Point subdomain DNS (e.g. `demo3.yourdomain`) to the server; enable HTTPS (Let's Encrypt)
- [ ] Screenshot the green Actions run + live HTTPS page for the repo README
- [ ] Pin the repo on the org profile; post the LinkedIn update labelled as a demo
- [ ] Fill `HANDOVER.md` as the sample Pro handover document
