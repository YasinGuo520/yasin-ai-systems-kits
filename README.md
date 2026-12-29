# ⚡ Yasin AI Systems — Production AI Automation Kits

> Zero-fluff, battle-tested self-hosted AI automation stacks, Docker Compose templates, Linux guardrails, and production n8n workflows from the **Yasin AI Systems** YouTube channel & X ([@YasinAISystems](https://x.com/YasinAISystems)).

⭐ **If these production kits save you hundreds of dollars in SaaS rent, drop a Star on this repo so you get every new episode drop!**

---

## 📦 Episode Kits

| Episode | Stack / Build | Key Result | Folder |
| :--- | :--- | :--- | :--- |
| **EP01** | **$5/mo Zero-Crash Self-Hosted n8n Stack**<br>*(Docker Compose + Postgres 16 + Redis 7 Queue + Caddy + 4GB Linux Swap Shield + AI Lead Triage JSON)* | Replaces $260/mo Zapier/Make · 12 concurrent agents · 38% peak RAM · 0 OOM crashes | [`ep01-5dollar-n8n-stack/`](./ep01-5dollar-n8n-stack) |
| **EP02** | **Zero-Hallucination AI Sales Agent**<br>*(n8n JSON + Read-Only Postgres Schema + Dual Circuit Breaker + 50 Adversarial Eval Cases)* | 0/50 hallucinations · 100% high-risk deals intercepted · $0.0018/inquiry on a $5 stack | [`ep02-zero-hallucination-sales-agent/`](./ep02-zero-hallucination-sales-agent) |

---

## 🚀 Quick Start (EP01)

```bash
git clone https://github.com/YasinGuo520/yasin-ai-systems-kits.git
cd yasin-ai-systems-kits/ep01-5dollar-n8n-stack

# 1. Enable the 4GB NVMe Swap Shield (stops Exit Code 137 silent crashes)
sudo bash setup_swap.sh

# 2. Configure your domain & encryption key
cp .env.example .env && nano .env

# 3. Launch the 4-container production stack
docker compose -f docker-compose.prod.yml up -d
```

---

## 📲 Follow the Builds
- **X / Twitter**: [@YasinAISystems](https://x.com/YasinAISystems)
- **License**: MIT — fork it, deploy it, and ship to production.
