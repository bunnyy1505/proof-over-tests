import unittest
from hypothesis import HealthCheck, given, settings, strategies as st
from ledger import Ledger

money = st.integers(1, 10**18)
invalid = st.sampled_from([True, False, 1.0, "10", None, -1, 0])


def book(n):
    return Ledger({"a": n, "b": 0, "c": 7})


settings.register_profile("ledger", max_examples=32, derandomize=True, deadline=None, suppress_health_check=[HealthCheck.differing_executors])
settings.load_profile("ledger")


class Properties(unittest.TestCase):
    def reject(self, b, *args):
        before = b.balances(), b.journal()
        with self.assertRaises(ValueError):
            b.transfer(*args)
        self.assertEqual((b.balances(), b.journal()), before)

    @given(money)
    def test_01_isolation(self, n):
        """Opening data and balance snapshots cannot mutate the ledger."""
        data = {"a": n, "b": 0}
        b = Ledger(data)
        data.clear()
        b.balances().clear()
        self.assertEqual(b.balances(), {"a": n, "b": 0})

    @given(invalid.filter(lambda v: type(v) is not int or v < 0))
    def test_02_opening(self, v):
        """Opening balances must be nonnegative integers excluding booleans."""
        with self.assertRaises(ValueError):
            Ledger({"a": 1, "b": v})

    @given(money, money)
    def test_03_post(self, n, spare):
        """A new payment returns True and moves exactly its amount."""
        b = book(n + spare)
        self.assertIs(b.transfer("k", "a", "b", n), True)
        self.assertEqual(b.balances(), {"a": spare, "b": n, "c": 7})

    @given(money)
    def test_04_boundary(self, n):
        """Spending the entire balance is legal."""
        b = book(n)
        b.transfer("k", "a", "b", n)
        self.assertEqual(b.balances()["a"], 0)

    @given(money, money)
    def test_05_overdraft(self, n, extra):
        """Overdrafts fail atomically and leave the key reusable."""
        b = book(n)
        self.reject(b, "k", "a", "b", n + extra)
        self.assertIs(b.transfer("k", "a", "b", n), True)

    @given(invalid)
    def test_06_amount(self, v):
        """Only positive integer amounts excluding booleans are accepted."""
        self.reject(book(100), "k", "a", "b", v)

    @given(money)
    def test_07_self(self, n):
        """Self-payments fail atomically."""
        self.reject(book(n), "k", "a", "a", n)

    @given(money)
    def test_08_missing(self, n):
        """Either missing endpoint causes atomic rejection."""
        b = book(n)
        self.reject(b, "k", "x", "a", n)
        self.reject(b, "k", "a", "x", n)

    @given(money)
    def test_09_retry(self, n):
        """Exact retries return False without reposting even after depletion."""
        b = book(n)
        args = ("k", "a", "b", n)
        b.transfer(*args)
        before = b.balances(), b.journal()
        self.assertIs(b.transfer(*args), False)
        self.assertEqual((b.balances(), b.journal()), before)

    @given(money)
    def test_10_conflict(self, n):
        """Changed payment details under an existing key fail atomically."""
        b = book(3*n)
        b.transfer("k", "a", "b", n)
        self.reject(b, "k", "a", "b", n+1)
        self.reject(b, "k", "a", "c", n)
        self.reject(b, "k", "b", "a", n)

    @given(st.lists(money, min_size=2, max_size=10))
    def test_11_history(self, amounts):
        """The journal preserves each accepted key and payload in order."""
        b = book(sum(amounts))
        for i, n in enumerate(amounts):
            b.transfer(str(i), "a", "b", n)
        self.assertEqual(b.journal(), tuple(
            (str(i), ("a", "b", n)) for i, n in enumerate(amounts)))

    @given(st.lists(st.tuples(st.sampled_from(["ab","bc","ca","ba"]),
                              st.integers(1, 50)), min_size=1, max_size=20))
    def test_12_conservation(self, steps):
        """Every prefix conserves total funds and keeps balances nonnegative."""
        b = book(100)
        for i, ((src, dst), n) in enumerate(steps):
            if b.balances()[src] >= n:
                b.transfer(str(i), src, dst, n)
            values = b.balances().values()
            self.assertEqual(sum(values), 107)
            self.assertGreaterEqual(min(values), 0)
