"""Bounded synthetic qualification only; no live resource or admission authority."""
import itertools
import json
import sqlite3
from dataclasses import dataclass, replace, astuple
from pathlib import Path

NOW = 1000

@dataclass(frozen=True)
class Claim:
    meter: str
    owner: str
    expected_owner: str
    payer: str
    expected_payer: str
    caller: int | None
    project: int | None
    route: int | None
    funding: int | None
    price_known: int | None
    observed_at: int
    ttl: int
    unit: str
    expected_unit: str
    balance: int | None
    amount: int

def valid_claims():
    return tuple(
        Claim(meter, owner, owner, "payer-"+owner, "payer-"+owner,
              1, 1, 1, 1, 1, 990, 11, unit, unit, balance, amount)
        for meter, owner, unit, balance, amount in [
            ("core", "a", "core-minute", 100, 40),
            ("model", "b", "symbolic-request", 50, 20),
            ("disk", "c", "byte-minute", 1000, 100)]
    )

# Labels are independently constructed from valid fixtures and named violating changes.
# The expected oracle neither calls the implementation nor parses its predicates.
def corpus():
    bits = [
        ("owner", lambda c: replace(c, owner="unbound")),
        ("caller", lambda c: replace(c, caller=0)),
        ("project", lambda c: replace(c, project=0)),
        ("route", lambda c: replace(c, route=0)),
        ("price", lambda c: replace(c, price_known=None)),
        ("expiry", lambda c: replace(c, ttl=10)),
        ("unit", lambda c: replace(c, unit="incompatible")),
        ("balance", lambda c: replace(c, balance=c.amount-1)),
    ]
    cases = []
    for idx in range(3):
        for mask in range(256):
            bundle = list(valid_claims())
            names = []
            for j, (name, edit) in enumerate(bits):
                if mask & (1 << j):
                    bundle[idx] = edit(bundle[idx])
                    names.append(name)
            cases.append((f"meter-{idx}-" + ("+".join(names) or "valid"), tuple(bundle), mask == 0))
    extras = [
        ("unknown-caller", {"caller": None}, False),
        ("unknown-project", {"project": None}, False),
        ("unknown-route", {"route": None}, False),
        ("unknown-funding", {"funding": None}, False),
        ("funding-denied", {"funding": 0}, False),
        ("unknown-balance", {"balance": None}, False),
        ("future", {"observed_at": NOW+1}, False),
        ("wrong-payer", {"payer": "unbound"}, False),
        ("negative-balance", {"balance": -1}, False),
        ("exact-capacity", {"balance": 20}, True),
        ("observed-now", {"observed_at": NOW}, True),
        ("zero-ttl", {"ttl": 0}, False),
    ]
    for name, fields, expected in extras:
        bundle = list(valid_claims())
        bundle[1] = replace(bundle[1], **fields)
        cases.append((name, tuple(bundle), expected))
    return cases

def pure(bundle):
    for c in bundle:
        if (c.owner != c.expected_owner or c.payer != c.expected_payer
            or any(flag != 1 for flag in (c.caller, c.project, c.route, c.funding, c.price_known))
            or not c.observed_at <= NOW < c.observed_at + c.ttl
            or c.unit != c.expected_unit or c.balance is None or c.balance < c.amount):
            return False
    return bool(bundle)

SQL = """
SELECT case_id, CASE WHEN COUNT(*) > 0 AND
  SUM(CASE WHEN owner=expected_owner AND payer=expected_payer
      AND caller IS 1 AND project IS 1 AND route IS 1 AND funding IS 1
      AND price_known IS 1 AND observed_at<=:now AND :now<observed_at+ttl
      AND unit=expected_unit AND balance>=amount
  THEN 0 ELSE 1 END)=0 THEN 1 ELSE 0 END AS eligible
FROM claims GROUP BY case_id ORDER BY case_id
"""

def relational(cases, query):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("""CREATE TABLE claims(
          case_id INTEGER, meter TEXT, owner TEXT, expected_owner TEXT,
          payer TEXT, expected_payer TEXT, caller INTEGER, project INTEGER,
          route INTEGER, funding INTEGER, price_known INTEGER,
          observed_at INTEGER, ttl INTEGER, unit TEXT, expected_unit TEXT,
          balance INTEGER, amount INTEGER, PRIMARY KEY(case_id,meter))""")
        db.executemany("INSERT INTO claims VALUES ("+",".join("?" for _ in range(17))+")",
                       ((i, *astuple(c)) for i, (_, bundle, _) in enumerate(cases) for c in bundle))
        rows = db.execute(query, {"now": NOW}).fetchall()
        if len(rows) != len(cases) or [i for i, _ in rows] != list(range(len(cases))):
            raise AssertionError("missing or duplicate candidate results")
        return [bool(v) for _, v in rows]
    finally:
        db.close()

def report(cases, actual):
    mismatches = [name for (name, _, expected), result in zip(cases, actual, strict=True)
                  if result != expected]
    return {"matched": len(cases)-len(mismatches), "mismatches": mismatches}

def main():
    cases = corpus()
    # Deliberate red controls before complete implementations.
    missing = SQL.replace("AND caller IS 1", "")
    inclusive = SQL.replace(":now<observed_at+ttl", ":now<=observed_at+ttl")
    assert missing != SQL and inclusive != SQL
    red = {
        "omitted_caller": report(cases, relational(cases, missing)),
        "inclusive_expiry": report(cases, relational(cases, inclusive)),
    }
    assert all(v["mismatches"] for v in red.values()), red
    results = {
        "cases": len(cases),
        "eligible": sum(expected for _, _, expected in cases),
        "ineligible": sum(not expected for _, _, expected in cases),
        "sqlite": sqlite3.sqlite_version,
        "red": red,
        "pure_python": report(cases, [pure(bundle) for _, bundle, _ in cases]),
        "relational_sql": report(cases, relational(cases, SQL)),
    }
    print(json.dumps(results, indent=2))
    assert not results["pure_python"]["mismatches"]
    assert not results["relational_sql"]["mismatches"]

if __name__ == "__main__":
    main()
