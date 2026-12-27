class Ledger:
    """Single-currency, in-memory ledger. Amounts are integer paise."""

    def __init__(self, opening):
        if any(type(v) is not int or v < 0 for v in opening.values()):
            raise ValueError("invalid opening balance")
        self._balances = opening.copy()

    def balances(self):
        return self._balances.copy()

    def transfer(self, key, src, dst, amount):
        if type(amount) is not int or amount <= 0:
            raise ValueError("invalid amount")
        if src == dst:
            raise ValueError("same account")
        if src not in self._balances or dst not in self._balances:
            raise ValueError("unknown account")
        if amount > self._balances[src]:
            raise ValueError("insufficient funds")
        self._balances[src] -= amount
        self._balances[dst] += amount
        return True
