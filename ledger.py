class Ledger:
    """Single-currency, in-memory ledger. Amounts are integer paise."""

    def __init__(self, opening):
        if any(type(v) is not int or v < 0 for v in opening.values()):
            raise ValueError("invalid opening balance")
        self._balances = opening.copy()

    def balances(self):
        return self._balances.copy()
