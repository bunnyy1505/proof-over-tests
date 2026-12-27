class Ledger:
    """Single-currency, in-memory ledger. Amounts are integer paise."""

    def __init__(self, opening):
        self._balances = opening.copy()

    def balances(self):
        return self._balances.copy()
