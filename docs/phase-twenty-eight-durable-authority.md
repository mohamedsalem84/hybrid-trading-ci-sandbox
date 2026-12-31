# Phase 28: synthetic durable authority and crash rollback

A third separate SQLite fixture database holds a monotonic authority epoch across process restarts. Thirteen Python tests cover dual rollback of trust DB and JSON witness while the third DB remains intact, restart persistence, revocation, rotation, simulated transaction abort, concurrent same-epoch advances and fail-closed mismatches.

## Critical limitations

- The third SQLite database is still a LOCAL WRITABLE FILE, not independently controlled or authenticated. An attacker rolling back all three stores can defeat this model.
- The simulated abort exercises an explicit SQL ROLLBACK, not an actual process crash or power-loss durability test.
- No distributed atomic commit exists between trust DB, JSON witness and authority DB. Partial updates intentionally fail closed, but no recovery protocol has been verified.
- No real provider/verifier key ownership, protected signing keys, authenticated ledger or private Python integration. Paper and live trading remain disabled; Issue #17 open and private PR #16 Draft.
