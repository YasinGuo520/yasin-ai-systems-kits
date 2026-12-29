-- EP02: Zero-Hallucination AI Sales Quote Agent
-- Read-only pricing source of truth (PostgreSQL)

CREATE TABLE IF NOT EXISTS sku_prices (
    sku           TEXT PRIMARY KEY,
    product_name  TEXT NOT NULL,
    unit_cost     NUMERIC(12, 2) NOT NULL CHECK (unit_cost > 0),
    floor_price   NUMERIC(12, 2) NOT NULL CHECK (floor_price >= unit_cost),
    currency      TEXT NOT NULL DEFAULT 'USD',
    status        TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'DISCONTINUED')),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO sku_prices (sku, product_name, unit_cost, floor_price, status)
VALUES
    ('ENT-500',      'Enterprise Seat Bundle',      480.00, 520.00, 'ACTIVE'),
    ('PRO-100',      'Pro Automation Pack',         180.00, 290.00, 'ACTIVE'),
    ('ENT-2019-OLD', 'Legacy Appliance (EOL)',      400.00, 490.00, 'DISCONTINUED')
ON CONFLICT (sku) DO NOTHING;

-- Deterministic read-only lookup used by n8n Node 03 (Postgres Lock)
-- Parameter $1 = validated SKU string from Node 02 strict JSON schema
SELECT
    sku,
    product_name,
    unit_cost,
    floor_price,
    ROUND(((floor_price - unit_cost) / NULLIF(floor_price, 0)) * 100, 2) AS gross_margin_pct,
    status
FROM sku_prices
WHERE sku = $1
  AND status = 'ACTIVE'
LIMIT 1;
