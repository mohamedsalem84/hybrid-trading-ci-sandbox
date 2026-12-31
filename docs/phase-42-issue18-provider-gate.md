# Phase 42: Issue #18 public synthetic provider gate

This is an independently written public fixture, NOT a copy of private Python. It models the private PR #19 negative contract: caller-supplied `source_id`, `trusted`, `verified`, signature strings, or repeated calls never authenticate the provider or issue a trading approval.

All eight tests are denial-only. The model intentionally has no positive authorization path. A green CI run does not establish equivalence to the private code, actual provider identity, signer custody, ledger issuer or private integration. Real integration must be tested separately in the private repository once CI resources permit. Paper/live trading remain disabled.
