# Phase 3: synthetic offline security contracts

Scope: standalone, public-safe fixture only. Tests cover rejection of rollback, forged future revisions, reused nonce, wrong scope, missing continuity, outage, and skipped head revision. The synthetic authority is an in-memory object and is **not** durable, independently administered, or cryptographically authenticated. Its nonce registry does not survive restart. These tests cannot establish real anti-rollback protection, production signing custody, external independence, or trading readiness.

The private Hybrid Trading Lab repository, its history, credentials, live data, and deployment configuration are not copied. No paid resources, deployment, paper trading, or live trading. CI success here does not change the private PR #16 NO-GO decision.
