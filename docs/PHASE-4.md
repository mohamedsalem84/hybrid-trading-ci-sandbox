# Phase 4: synthetic resilience and trust-loss contracts

All fixtures are standalone, in-memory, read-only security demonstrations with synthetic values. Covered: 16 concurrent identical claims (one accepted within one JavaScript process), replay after restart with explicitly copied state, untrusted full replacement blocked, stale snapshot mismatch against retained head, outage, ambiguous update result, prohibition on automatic trust reset, and independent-review preconditions.

## Critical limitations
- No real Durable Object, database, protected remote high-water mark, cryptographic signature, independent operator, or durable atomic claim.
- The restart test manually preserves consumed IDs. A complete replacement of both registry and trust root can bypass an in-memory model; this is NOT solved by the fixture.
- `UNKNOWN_HOLD` represents an ambiguous response and requires independent reconciliation in a real design.
- Passing tests only demonstrates the specified synthetic contracts. It does not approve paper/live trading or deployment.

Private Hybrid Trading Lab files, Git history, credentials, and real data are not copied. No paid resources, deployment or trading.
