# Phase 12: public Python contract for Issue #17

This is a standalone public Python interface model corresponding to the private project's fail-closed `ExternalQuoteProvenance.verify` boundary. It is independently authored, does not import or publish private code, and cannot prove private integration or real provider authentication. Tests assert caller-controlled flags never grant authorization. No live or paper trading, secrets, network calls, or provider integration.

Run `python -m unittest discover -s tests_python -v`.

Acceptance: public CI success; then separately verify the private implementation and trusted provider identity, signer custody, atomic ledger/order/risk binding, crash/replay behavior, and independent security review before any paper execution.
