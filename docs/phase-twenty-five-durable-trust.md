# Phase 25: synthetic durable key revocation and stale snapshot floor

A local SQLite fixture persists provider/verifier key ID states and monotonically increments a trust epoch on add/revoke. Tests cover restart persistence, revoked ID non-reuse, new-ID rotation, explicit stale snapshot rejection, epoch floor, concurrency, unknown IDs and role separation.

## Critical limitations

- The epoch is stored in the SAME SQLite database as the keys. A full file rollback or attacker replacing both tables with an old snapshot can restore the old epoch and key state. **This is NOT a tamper-proof or independently anchored rollback defense.**
- `accepts_snapshot` detects stale snapshots only when a trusted minimum epoch is supplied separately; it does not authenticate that floor.
- The registry stores key IDs and states, not real cryptographic keys. There is no provider ownership proof, verifier key custody, external trusted witness or distributed consensus.
- No private Python integration, authenticated market data, settlement, paper trading or live trading is enabled.
- Keep private PR #16 Draft and Issue #17 open. Future work must introduce an independently authenticated durable trust anchor before claiming rollback resistance.
