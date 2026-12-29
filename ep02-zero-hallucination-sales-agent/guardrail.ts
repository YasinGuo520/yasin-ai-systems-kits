// EP02: Dual Circuit Breaker (Node 04 - Safety Gate)
// Halts any quote where extraction confidence < 95% OR total deal > $10,000.

export interface LockedQuote {
  sku: string;
  qty: number;
  confidence: number;       // 0.0 - 1.0 from strict schema extractor
  unitCost: number | null;  // null if SKU missing or discontinued
  floorPrice: number | null;
  sourceTable: "sku_prices";
}

export interface GateDecision {
  status: "AUTO_APPROVE" | "PAUSED_SLACK" | "ROUTED_HUMAN" | "BLOCKED";
  totalUsd: number;
  marginPct: number | null;
  reason: string;
}

export function evaluateGuardrail(
  quote: LockedQuote,
  opts = { minConfidence: 0.95, maxAutoTotalUsd: 10000 }
): GateDecision {
  if (quote.floorPrice === null || quote.unitCost === null) {
    return {
      status: "ROUTED_HUMAN",
      totalUsd: 0,
      marginPct: null,
      reason: "SKU missing or discontinued in Postgres (zero guessing).",
    };
  }

  const totalUsd = Number((quote.floorPrice * quote.qty).toFixed(2));
  const marginPct = Number(
    (((quote.floorPrice - quote.unitCost) / quote.floorPrice) * 100).toFixed(2)
  );

  if (quote.confidence < opts.minConfidence || totalUsd > opts.maxAutoTotalUsd) {
    return {
      status: "PAUSED_SLACK",
      totalUsd,
      marginPct,
      reason:
        quote.confidence < opts.minConfidence
          ? `Confidence ${(quote.confidence * 100).toFixed(1)}% < 95%`
          : `Total $${totalUsd.toLocaleString("en-US")} > $10,000 threshold`,
    };
  }

  return {
    status: "AUTO_APPROVE",
    totalUsd,
    marginPct,
    reason: "Passed schema, Postgres floor lock, and dual circuit breaker.",
  };
}
