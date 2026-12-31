# Phase 8: synthetic portfolio ledger integrity

This is a standalone, deterministic security test fixture. It does not touch the production portfolio, database, brokerage or market feeds. Eleven tests exercise integer-cent accounting, append-only sequence and hash chain, replay prevention, tampering, rollback, overdrafts and disabled trading.

## Trust assumptions
The Ed25519 private key and monotonic floor are held outside attacker-controlled journal/anchor data **only in the synthetic test model**. Real independent durable storage, atomic commits, crash recovery, multi-writer concurrency, identity authorization and portfolio reconciliation are not implemented or proven. A compromised signing key or floor can invalidate these guarantees. The journal supports deposits and withdrawals only, not trade execution.

## Gate
`node --test test/phase-eight-portfolio-integrity.test.mjs` must pass, along with GitHub Actions. Keep all trading disabled. Do not interpret green CI as production readiness.
