# Phase 29: synthetic three-store partial-update recovery inspection

A read-only inspector compares trust SQLite, JSON witness and authority SQLite epochs. It fails closed when any update is partial, missing, inconsistent or revoked, including after reopening the stores. Thirteen Python tests cover trust-only, witness-only, authority-only, two-of-three partial writes, restart, revoked keys, valid rotation and no auto-repair.

## Important limitations

- This is an inspector, NOT a distributed transaction coordinator, crash-safe repair procedure or trusted authority.
- There is no actual process kill, power-failure or filesystem durability test. Partial updates are simulated by sequential fixture writes.
- All three stores are local and writable. Coordinated rollback of all three can evade this model.
- Consistency is NOT authenticity. A successful fixture result is never a trading approval and does not establish real provider identity, authenticated ledger provenance or private Python integration.
- Keep private PR #16 Draft, Issue #17 open, and paper/live trading disabled.
