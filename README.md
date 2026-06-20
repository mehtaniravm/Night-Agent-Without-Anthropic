# automation-agent-without-anthropic

> KetoPro — Autonomous AI Agent System using **Gemini 1.5 Flash** (Google — Free Tier)

## What This Does

When someone opens a GitHub Issue, AI agents automatically:
1. Analyze the issue and detect which microservice is affected
2. Generate a code fix using Claude Sonnet 4.6
3. Commit to a branch and open a Pull Request
4. Review the PR and run tests automatically
5. Post AI review — approve or request changes

**Your only job: review and merge the PR.**

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Java 21, Spring Boot 3.3 (3 microservices) |
| Gateway | Spring Cloud Gateway |
| Frontend | React 18 + TypeScript + Vite + Tailwind |
| Database | PostgreSQL (one per service) + Flyway |
| AI Agent | Gemini 1.5 Flash via Google AI Studio |
| Automation | GitHub Actions |
| Deployment | Docker + Kubernetes (GKE) |

## Services

- **user-service** (port 8081) — Auth, JWT, user profiles
- **macro-service** (port 8082) — Food logging, macro tracking, calorie calculation
- **analytics-service** (port 8083) — Weekly reports, goal tracking
- **gateway** (port 8080) — JWT validation, routing, CORS
- **frontend** (port 3000) — React UI

## Quick Start

See [SETUP.md](SETUP.md) for full local setup and agent testing guide.

```bash
# 1. Clone
git clone https://github.com/mehtaniravm/automation-agent-without-anthropic.git
cd automation-agent-without-anthropic

# 2. Add secrets to GitHub (Settings → Secrets → Actions)
#    GEMINI_API_KEY     — from aistudio.google.com (FREE)
#    GH_TOKEN           — GitHub PAT with repo + PR write

# 3. Open Claude Code and build the application
claude
# Then type: Build user-service
```

## Using the AI Agent

1. Create a GitHub Issue describing the bug
2. Add the label **`ai-fix`** to the issue
3. Watch the **Actions** tab — agent runs in ~60 seconds
4. A PR appears with the fix + AI review
5. You merge it

## Documentation

| File | Description |
|------|-------------|
| [CLAUDE.md](CLAUDE.md) | Claude Code build specification |
| [SETUP.md](SETUP.md) | Local setup + agent testing guide |
| [docs/](docs/) | Build spec documents |

---
*Designed by Curiosity. Built by Discipline. Delivered by Nirav Mehta.*
