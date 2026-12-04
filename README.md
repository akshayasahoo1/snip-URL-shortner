# Snip - URL Shortener (DevOps Project)

A URL shortener web app (like bit.ly) deployed with **Docker + Terraform + Ansible (+ Puppet)**.
No AWS / no cloud. Runs on your laptop or any Linux VM / WSL.

## Features (UI/UX)
- Clean, responsive UI with automatic dark mode
- Paste a URL -> get a short link, one-click copy
- Optional custom alias (e.g. `/myportfolio`)
- Live dashboard: links created, total clicks, recent links, delete
- Data survives restarts (Docker volume)

## Architecture
```
Browser -> :8080 -> [nginx] -> [Flask + SQLite]  --(volume)--> snip-data
              Docker network: snip-net (created by Terraform)
```

## Tools and their role
| Tool | Role |
|---|---|
| Docker | Packages the app into an image |
| Terraform | Creates network, volume, image, containers (Infrastructure as Code) |
| Ansible | Installs Docker on the server + automated test of the app |
| Puppet | Alternative server setup (`puppet/server.pp`) |

## Run
```bash
make prepare   # Ansible installs Docker   (WSL: then run: sudo service docker start)
make up        # Terraform builds + starts containers
make check     # Ansible tests: health, create link, redirect
# open http://localhost:8080
make down      # destroy everything
```

## Showcase / demo script (2 minutes)
1. Show the code: `terraform/main.tf` - "my whole infrastructure is a file".
2. Run `make up` - containers appear (`docker ps`).
3. Open http://localhost:8080 - shorten a long URL, copy it, open it in a new tab.
4. Refresh - click counter goes up; try a custom alias.
5. Run `make check` - Ansible proves the app works automatically.
6. Run `make down`, then `make up` again - data is still there thanks to the volume (before `down`), and the whole system rebuilds in one command.

## API
- `POST /api/shorten` `{ "url": "...", "alias": "optional" }`
- `GET /<code>` -> 302 redirect (counts click)
- `GET /api/links`, `DELETE /api/links/<code>`, `GET /health`

## Ideas to extend
Add QR codes, link expiry, user login, GitHub Actions CI, Prometheus + Grafana monitoring.
