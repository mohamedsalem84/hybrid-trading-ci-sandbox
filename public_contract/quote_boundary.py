"""Public synthetic interface contract, NOT the private project's implementation.

This intentionally denies every request. No provider credentials or trading.
"""

class QuoteProvenanceUnavailable(PermissionError):
    pass


class ExternalQuoteProvenance:
    def verify(self, provider_record: object, *, instrument: object, observed_at: object) -> None:
        raise QuoteProvenanceUnavailable('PROVIDER_AUTHENTICATION_NOT_DEPLOYED')
