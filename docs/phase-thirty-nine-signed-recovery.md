# Phase 39: signed recovery with durable local replay/floor fixture

15 synthetic Python tests replace the previous caller-controlled `authenticated=True` flag with an HMAC envelope bound to issuer, epoch, nonce and revoked keys. A pre-existing SQLite registry persists the floor, revoked IDs and consumed nonces across object restarts; no silent registry bootstrap occurs during restore. A staged SQLite fixture is published only after validation, and approvals stay disabled.

## Important limitations

- The HMAC key and issuer are **public synthetic fixtures**, not independently authenticated real identities or protected secrets.
- The replay/floor registry is local and can be deleted or rolled back together with the restored DB. It is **not** an independent protected monotonic authority.
- Registry commit and restored DB publication are **not a distributed atomic transaction**. If the process dies between them, the nonce can be consumed without a published DB; fail closed and require external review. The tests simulate interruption before commit, not this actual process kill or power loss.
- No fsync guarantee, hardware protection, real provider, private Python integration, or real trading authorization is proven. Keep original PR #16 Draft, Issue #17 open, and paper/live trading disabled.
