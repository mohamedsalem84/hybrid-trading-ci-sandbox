# Phase 19: synthetic signed quote to ledger/risk binding

Ten Python tests check HMAC fixture signature integrity, provider ID key lookup, order field equality, ledger version binding, risk decision binding and fail-closed halt behavior.

## Important limitations

- The HMAC key is a public test fixture, not a secret. This does **not** prove a real provider's identity or key ownership.
- The risk decision is an injected synthetic dictionary; no private risk engine or authenticated ledger was tested.
- The fixture-only acceptance boolean is **not** a trading authorization and is not connected to any executor.
- Production must validate an independently authenticated provider key, quote freshness and replay, authenticated ledger provenance and atomic authorization; Phase 18's replay fixture is not automatically wired to this contract.
- No private code, secrets, live market data or credentials are used. Paper and live trading remain disabled; Issue #17 remains open and PR #16 Draft.
