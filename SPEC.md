# Ledger contract

Use string account IDs and request keys. Values are paise. Rejection raises ValueError and preserves balances and journal. Error wording is unspecified.

1. Opening data and balance snapshots cannot mutate the ledger.
2. Opening balances must be nonnegative integers excluding booleans.
3. A new payment returns True and moves exactly its amount.
4. Spending the entire balance is legal.
5. Overdrafts fail atomically and leave the key reusable.
6. Only positive integer amounts excluding booleans are accepted.
7. Self-payments fail atomically.
8. Either missing endpoint causes atomic rejection.
9. Exact retries return False without reposting even after depletion.
10. Changed payment details under an existing key fail atomically.
11. The journal preserves each accepted key and payload in order.
12. Every prefix conserves total funds and keeps balances nonnegative.
