# Phase 36: no silent authority rebootstrap (synthetic)

The read-only fixture inspector opens only an existing SQLite authority database (`mode=ro`) and rejects missing/corrupt schema, invalid epoch, or epoch below a caller-supplied expected floor. Missing files are never created or repaired by the inspector. Tests cover restart and no trusted approval surface.

The expected floor is provided by the test, **not** authenticated or independently protected. A coordinated rollback of both local database and expected floor remains undetectable. This is a local illustrative contract, not a production recovery protocol. It does not prove actual protected independent witness, real quote issuer, power-loss durability, private Python integration, or paper/live trading readiness. Original PR #16 remains Draft and Issue #17 remains open.
