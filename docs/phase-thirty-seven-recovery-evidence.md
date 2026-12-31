# Phase 37: synthetic recovery evidence boundary

12 tests model a signed restore-only evidence envelope bound to fixture issuer, epoch floor, request nonce and retained revoked-key set. Missing, stale, forged, replayed or incomplete evidence is rejected; approvals remain disabled even after acceptance.

This is a public HMAC test key, not a real independent recovery authority. Floor, used nonces and revocations are in-memory and can be reset on restart. There is no actual missing SQLite recovery, protected key custody, durable replay register, remote identity proof, or original private Python integration. Success does NOT authorize paper or live trading. Private PR #16 remains Draft and Issue #17 remains open.
