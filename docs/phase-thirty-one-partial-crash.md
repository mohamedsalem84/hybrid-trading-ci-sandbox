# Phase 31: synthetic partial crash recovery

This phase terminates a child process at four boundaries while updating three disposable fixture stores: SQLite trust epoch, local text witness, local text authority. On restart a read-only inspector rejects incomplete, missing, rolled-back or stale state; no automatic repair or trading is attempted.

The `epoch >= 2` condition represents an expected fixture floor, **not** an authenticated independently protected rollback floor. The two text fixtures are local and mutable, so coordinated rollback of all three can evade this fixture check if the floor is also rolled back or not independently authenticated. This is not a distributed transaction, a power-failure durability test, or an original private Python integration. It proves no real quote provider identity and grants no trusted approval. Keep original PR #16 Draft, Issue #17 open, and paper/live trading disabled.
