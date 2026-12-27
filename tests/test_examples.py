import unittest
from ledger import Ledger


class Examples(unittest.TestCase):
    def setUp(self):
        self.book = Ledger({"a": 1000, "b": 200})

    def test_payment(self):
        self.assertTrue(self.book.transfer("order", "a", "b", 350))
        self.assertEqual(self.book.balances(), {"a": 650, "b": 550})

    def test_overdraft(self):
        with self.assertRaises(ValueError):
            self.book.transfer("x", "b", "a", 500)
        self.assertEqual(self.book.balances()["b"], 200)

    def test_retry(self):
        self.book.transfer("x", "a", "b", 100)
        self.assertFalse(self.book.transfer("x", "a", "b", 100))
        self.assertEqual(len(self.book.journal()), 1)

    def test_bad_amount(self):
        with self.assertRaises(ValueError):
            self.book.transfer("x", "a", "b", -50)

    def test_missing_recipient(self):
        with self.assertRaises(ValueError):
            self.book.transfer("x", "a", "c", 1)

    def test_round_trip(self):
        self.book.transfer("x", "a", "b", 20)
        self.book.transfer("y", "b", "a", 20)
        self.assertEqual(self.book.balances(), {"a": 1000, "b": 200})
