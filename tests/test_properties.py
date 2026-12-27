import unittest
from hypothesis import HealthCheck, given, settings, strategies as st
from ledger import Ledger

money = st.integers(1, 10**18)


settings.register_profile("ledger", max_examples=32, derandomize=True, deadline=None, suppress_health_check=[HealthCheck.differing_executors])
settings.load_profile("ledger")


class Properties(unittest.TestCase):
    @given(money)
    def test_01_isolation(self, n):
        """Opening data and balance snapshots cannot mutate the ledger."""
        data = {"a": n, "b": 0}
        b = Ledger(data)
        data.clear()
        b.balances().clear()
        self.assertEqual(b.balances(), {"a": n, "b": 0})
