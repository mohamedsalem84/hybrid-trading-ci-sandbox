# Phase 38: synthetic staged SQLite restoration

12 tests model a restore-only proof and stage a new SQLite fixture before publishing via `os.replace`. Stale/missing proof, omitted revocations, interrupted staging and repeated restoration are rejected. Revoked keys remain in the restored fixture and approvals remain disabled.

**Not production recovery:** `authenticated=True` is a caller-supplied boolean, not a cryptographic verification or independent authority. Replay markers and floor are in-memory, not durable across restart. The staged database is not fsynced; `os.replace` is not a power-loss guarantee. This test does not verify a real quote provider, protect secrets, restore the private application's actual database, or enable trading. Private PR #16 remains Draft and Issue #17 remains open.
