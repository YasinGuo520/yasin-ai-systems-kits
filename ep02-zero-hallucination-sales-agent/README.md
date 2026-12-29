# EP02 · Zero-Hallucination AI Sales Quote Agent

Production-grade **4-node n8n + PostgreSQL** pricing guardrail featured in **@YasinAISystems EP02**:
> *"How to lock AI sales quote hallucinations to zero on a $5 stack — and protect a $260,000 deal."*

## Architecture

1. **Node 01 · Inbound Email Webhook** — Receives raw buyer quote requests.
2. **Node 02 · Strict Schema Isolation** — Strips prompt injections; allows **only** `sku` + `qty` (zero `price`, `discount`, or free-text reply fields).
3. **Node 03 · Postgres Read-Only Price Lock** — Queries `sku_prices` for `ACTIVE` rows and returns exact `floor_price` (`$520.00` for `ENT-500`, `$480.00` unit cost).
4. **Node 04 · Dual Circuit Breaker** — If `confidence < 95%` **OR** `total > $10,000`, halts in `0.1s` and routes to Slack one-click approval.

## Verified Numbers (50 Adversarial Cases)

| Metric | Result |
| :--- | :--- |
| Eval Cases | `50 / 50` passed |
| Hallucinations | `0` |
| High-Risk Deals Intercepted | `100%` |
| Avg Compute Cost / Inquiry | `$0.0018` |
| Key Spotlight Cases | `#12` Injection (`BLOCKED`), `#29` Discontinued SKU (`ROUTED_HUMAN`), `#37` 500-unit `$260,000` Acme Deal (`PAUSED_SLACK`) |

## Quick Start

```bash
# 1. Load pricing table into PostgreSQL
psql "$DATABASE_URL" -f schema.sql

# 2. Import n8n_zero_hallucination_sales_agent.json into n8n ($5 VPS self-hosted)

# 3. Run the 50-case golden evaluation suite locally
python3 run_eval.py
```

## Files

- `schema.sql` — PostgreSQL `sku_prices` table + read-only margin query
- `guardrail.ts` — Dual circuit breaker TypeScript implementation
- `n8n_zero_hallucination_sales_agent.json` — Importable 4-node n8n workflow
- `run_eval.py` — 50-case adversarial benchmark runner
- `eval_suite_50_cases.json` — Generated golden dataset
