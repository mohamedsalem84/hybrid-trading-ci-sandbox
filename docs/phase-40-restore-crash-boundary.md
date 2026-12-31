# Phase 40: synthetic restore crash boundary

This public test models the non-atomic interval between committing a recovery-proof nonce in one SQLite database and publishing a staged trust database with `os.replace`. A child process exits abruptly at each side of the publication boundary; a separate parent inspects state after exit. A committed nonce with missing target is **incomplete**, not safe to retry automatically. A present target with committed nonce is **storage-consistent only**, not independent authorization.

## Acceptance and limits
- Reject incomplete, missing, or corrupt local state; do not silently re-bootstrap.
- The consumed nonce is not reusable on restart; any recovery needs independent operator/authority evidence not modeled here.
- No actual provider, protected independent authority, durable cross-device atomicity, production key, private code, or permission to issue approvals is tested.
- Paper and live trading remain disabled. Do not interpret green CI as production readiness.
