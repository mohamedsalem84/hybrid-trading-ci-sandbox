# Phase 35: durable synthetic authority state

SQLite fixture persists epoch floor, revoked key IDs, and consumed nonces across object reinitialization. Transactional updates reject replay, revoked keys, and stale epochs; a simulated exception before commit rolls back. Missing authority availability fails closed in the fixture.

**Critical negative finding:** deletion/recreation of the local SQLite database resets its floor, so this is NOT independent authenticated rollback protection. `__init__` creates a fresh database automatically for test convenience; a production verifier MUST NOT interpret that as trusted recovery. The interruption is a Python exception, not SIGKILL or power loss. No real issuer authentication, protected key custody, remote independent witness, original private Python integration, or paper/live trading is enabled. Private PR #16 remains Draft and Issue #17 remains open.
