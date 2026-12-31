# Phase 30: synthetic process crash/restart boundary

Scope: disposable local SQLite fixture, subprocess `os._exit` before and after commit, and two local text epoch fixtures. A read-only restart inspector rejects mismatched or missing states and does not repair them. No live provider, cryptographic identity, remote independent witness, private source, secrets, paper trading, or real trading.

Expected: an uncommitted SQLite transaction rolls back on process exit; a committed trust epoch without matching witness and authority fails closed; partial updates and missing/corrupt evidence fail closed.

Limitations: process termination is not a power-loss or storage-durability guarantee. The two text fixtures are not protected independent authorities. The inspector is an isolated illustrative test, not the original Python application's gate. No trusted approvals may be issued based on this phase. Original PR #16 remains Draft and Issue #17 remains open until real provenance and private integration are independently verified.
