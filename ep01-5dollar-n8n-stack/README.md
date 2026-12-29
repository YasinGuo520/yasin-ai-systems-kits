# Yasin AI Systems · EP01 $5 VPS n8n Production Kit

Everything shown in **EP01: I Replaced $260/mo Zapier With a $5 n8n Server (Zero-Crash Build)**.

## What's Inside
1. `docker-compose.prod.yml` — 4-container isolated production stack (Postgres 16 + Redis 7 Queue Broker + Caddy Auto-HTTPS + n8n Main & Worker).
2. `setup_swap.sh` — The 2-line Linux OOM Swap Shield (4GB NVMe Swap + `vm.swappiness=10`) that prevents Exit Code 137 silent crashes.
3. `.env.example` — Ready-to-edit environment variables including `EXECUTIONS_MODE=queue` and `N8N_CONCURRENCY_PRODUCTION_LIMIT=5`.
4. `Yasin_EP01_AI_Lead_Triage_Prod_Template.json` — Production-ready n8n AI Lead Triage & Guardrail Router workflow (import directly into n8n).

## Quick Start (Ubuntu 22.04 / 24.04 · 2 vCPU / 4GB RAM VPS)
```bash
# 1. Enable the 4GB Linux OOM Swap Shield
sudo bash setup_swap.sh

# 2. Configure your domain & encryption key
cp .env.example .env
nano .env

# 3. Launch the 4-container production stack
docker compose -f docker-compose.prod.yml up -d
```

Follow more production AI systems builds on X: https://x.com/YasinAISystems
