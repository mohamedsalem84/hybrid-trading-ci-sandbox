# Phase 32: coordinated rollback boundary

Nine Python tests show why agreement between three mutable local stores cannot authenticate freshness: all three may be rolled back together and still agree. A **caller-supplied independent monotonic epoch floor** is required by the read-only fixture inspector; missing, invalid, higher-than-observed floors and any store mismatch are rejected without repair.

The floor is passed by the test and is NOT a protected service, hardware counter, independent authenticated witness, durable remote attestation, or production implementation. The demonstration does not establish protection against an attacker controlling both local stores and the floor, nor power-loss durability, real provider identity, or integration with the private Python system. No paper/live trading or trusted approvals are enabled. Private PR #16 remains Draft and Issue #17 remains open.
