# Phase 9: synthetic OHLCV quality and cross-source checks

15 synthetic tests check OHLC consistency, positive finite prices, nonnegative integer volume, timestamps, sorted unique bars, freshness, source alignment, price agreement and source configuration independence. Successful validation **never** authorizes trading.

The fixtures use imaginary provider identifiers and a fixed clock; no actual EGX feed or provider is contacted. Separate labels are not proof of independently sourced data. A real deployment needs contractual upstream provenance, market calendar and timezone handling, corporate action and adjustment policies, tick-size/volume conventions, per-symbol tolerances, market suspension rules, historical backfill, and independent provider reliability evidence. The 0.5% comparison tolerance and 3-day freshness window are synthetic test parameters, not production thresholds. A successful CI run is not certification of actual prices or readiness for paper/live trading.

Run `node --test test/phase-nine-market-data.test.mjs`. Keep trading disabled.
