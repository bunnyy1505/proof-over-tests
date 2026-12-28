window.REFERENCE = {
  "rows": [
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_1",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(None):",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_2",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(type(v) is not int and v < 0 for v in opening.values()):",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_3",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(type(None) is not int or v < 0 for v in opening.values()):",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_4",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(type(v) is int or v < 0 for v in opening.values()):",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_5",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(type(v) is not int or v <= 0 for v in opening.values()):",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_6",
      "edit": "- if any(type(v) is not int or v < 0 for v in opening.values()): + if any(type(v) is not int or v < 1 for v in opening.values()):",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_7",
      "edit": "- raise ValueError(\"invalid opening balance\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_8",
      "edit": "- raise ValueError(\"invalid opening balance\") + raise ValueError(\"XXinvalid opening balanceXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_9",
      "edit": "- raise ValueError(\"invalid opening balance\") + raise ValueError(\"INVALID OPENING BALANCE\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_10",
      "edit": "- self._balances = opening.copy() + self._balances = None",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁ__init____mutmut_11",
      "edit": "- self._posted = {} + self._posted = None",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁjournal__mutmut_1",
      "edit": "- return tuple(self._posted.items()) + return tuple(None)",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_1",
      "edit": "- entry = (src, dst, amount) + entry = None",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_2",
      "edit": "- if type(amount) is not int or amount <= 0: + if type(amount) is not int and amount <= 0:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_3",
      "edit": "- if type(amount) is not int or amount <= 0: + if type(None) is not int or amount <= 0:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_4",
      "edit": "- if type(amount) is not int or amount <= 0: + if type(amount) is int or amount <= 0:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_5",
      "edit": "- if type(amount) is not int or amount <= 0: + if type(amount) is not int or amount < 0:",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_6",
      "edit": "- if type(amount) is not int or amount <= 0: + if type(amount) is not int or amount <= 1:",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_7",
      "edit": "- raise ValueError(\"invalid amount\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_8",
      "edit": "- raise ValueError(\"invalid amount\") + raise ValueError(\"XXinvalid amountXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_9",
      "edit": "- raise ValueError(\"invalid amount\") + raise ValueError(\"INVALID AMOUNT\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_10",
      "edit": "- if key in self._posted: + if key not in self._posted:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_11",
      "edit": "- if self._posted[key] != entry: + if self._posted[key] == entry:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_12",
      "edit": "- raise ValueError(\"key conflict\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_13",
      "edit": "- raise ValueError(\"key conflict\") + raise ValueError(\"XXkey conflictXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_14",
      "edit": "- raise ValueError(\"key conflict\") + raise ValueError(\"KEY CONFLICT\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_15",
      "edit": "- return False + return True",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_16",
      "edit": "- if src == dst: + if src != dst:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_17",
      "edit": "- raise ValueError(\"same account\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_18",
      "edit": "- raise ValueError(\"same account\") + raise ValueError(\"XXsame accountXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_19",
      "edit": "- raise ValueError(\"same account\") + raise ValueError(\"SAME ACCOUNT\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_20",
      "edit": "- if src not in self._balances or dst not in self._balances: + if src not in self._balances and dst not in self._balances:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_21",
      "edit": "- if src not in self._balances or dst not in self._balances: + if src in self._balances or dst not in self._balances:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_22",
      "edit": "- if src not in self._balances or dst not in self._balances: + if src not in self._balances or dst in self._balances:",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_23",
      "edit": "- raise ValueError(\"unknown account\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_24",
      "edit": "- raise ValueError(\"unknown account\") + raise ValueError(\"XXunknown accountXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_25",
      "edit": "- raise ValueError(\"unknown account\") + raise ValueError(\"UNKNOWN ACCOUNT\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_26",
      "edit": "- if amount > self._balances[src]: + if amount >= self._balances[src]:",
      "examples": "survived",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_27",
      "edit": "- raise ValueError(\"insufficient funds\") + raise ValueError(None)",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_28",
      "edit": "- raise ValueError(\"insufficient funds\") + raise ValueError(\"XXinsufficient fundsXX\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_29",
      "edit": "- raise ValueError(\"insufficient funds\") + raise ValueError(\"INSUFFICIENT FUNDS\")",
      "examples": "survived",
      "properties": "survived"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_30",
      "edit": "- self._balances[src] -= amount + self._balances[src] = amount",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_31",
      "edit": "- self._balances[src] -= amount + self._balances[src] += amount",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_32",
      "edit": "- self._balances[dst] += amount + self._balances[dst] = amount",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_33",
      "edit": "- self._balances[dst] += amount + self._balances[dst] -= amount",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_34",
      "edit": "- self._posted[key] = entry + self._posted[key] = None",
      "examples": "caught",
      "properties": "caught"
    },
    {
      "mutant": "ledger.xǁLedgerǁtransfer__mutmut_35",
      "edit": "- return True + return False",
      "examples": "caught",
      "properties": "caught"
    }
  ],
  "rules": [
    "Opening data and balance snapshots cannot mutate the ledger.",
    "Opening balances must be nonnegative integers excluding booleans.",
    "A new payment returns True and moves exactly its amount.",
    "Spending the entire balance is legal.",
    "Overdrafts fail atomically and leave the key reusable.",
    "Only positive integer amounts excluding booleans are accepted.",
    "Self-payments fail atomically.",
    "Either missing endpoint causes atomic rejection.",
    "Exact retries return False without reposting even after depletion.",
    "Changed payment details under an existing key fail atomically.",
    "The journal preserves each accepted key and payload in order.",
    "Every prefix conserves total funds and keeps balances nonnegative."
  ]
};
