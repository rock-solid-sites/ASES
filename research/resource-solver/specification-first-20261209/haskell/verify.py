"""Independent prelabelled test driver; generated SQL runs in SQLite, not Haskell."""
import json
import subprocess
import sys
from dataclasses import replace, astuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pilot

exe = str(Path(sys.argv[1]).resolve())

def invoke(mode, data=None):
    return subprocess.run([exe, mode], input=data, text=True,
                          capture_output=True, check=True).stdout

def hs_claim(c):
    parts = []
    for index, value in enumerate(astuple(c)):
        if index in (5,6,7,8,9,14):
            parts.append("Nothing" if value is None else "(Just (" + str(value) + "))")
        elif isinstance(value, str):
            parts.append(json.dumps(value))
        else:
            parts.append("(" + str(value) + ")")
    fields = ("cMeter","cOwner","cExpectedOwner","cPayer","cExpectedPayer",
              "cCaller","cProject","cRoute","cFunding","cPrice","cObserved",
              "cTTL","cUnit","cExpectedUnit","cBalance","cAmount")
    return "Claim {" + ",".join(f"{k} = {v}" for k, v in zip(fields, parts, strict=True)) + "}"

def input_rows(cases):
    return "".join("[" + ",".join(hs_claim(c) for c in bundle) + "]\n"
                   for _, bundle, _ in cases)

def expected_reasons(name):
    if name.startswith("meter-"):
        tail = name.split("-", 2)[2]
        return set() if tail == "valid" else set(tail.split("+"))
    return {
        "unknown-caller": {"caller"}, "unknown-project": {"project"},
        "unknown-route": {"route"}, "unknown-funding": {"funding"},
        "funding-denied": {"funding"}, "unknown-balance": {"balance"},
        "future": {"expiry"}, "wrong-payer": {"payer"},
        "negative-balance": {"balance"}, "exact-capacity": set(),
        "observed-now": set(), "zero-ttl": {"expiry"},
    }[name]

def reasons_for(cases, mode):
    rows = [set(json.loads(row)) for row in invoke(mode, input_rows(cases)).splitlines()]
    assert len(rows) == len(cases)
    return rows

def mismatches(cases, values):
    return pilot.report(cases, values)["mismatches"]

def sql_check(cases, mode):
    return mismatches(cases, pilot.relational(cases, invoke(mode)))

def dependency_map(mode):
    result = {}
    for line in invoke(mode).splitlines():
        name, fields = line.split("\t")
        assert name not in result
        result[name] = set(fields.split(","))
    return result

def main():
    cases = pilot.corpus()
    wanted = [expected_reasons(name) for name, _, _ in cases]
    assert [not r for r in wanted] == [expected for _, _, expected in cases]
    # Detect deliberately deficient generated queries before green evaluation.
    red = {
        "missing_caller": sql_check(cases, "sql-no-caller"),
        "inclusive_expiry": sql_check(cases, "sql-inclusive"),
    }
    assert set(red["missing_caller"]) == {"meter-0-caller","meter-1-caller","meter-2-caller","unknown-caller"}, red
    assert set(red["inclusive_expiry"]) == {"meter-0-expiry","meter-1-expiry","meter-2-expiry"}, red
    actual = reasons_for(cases, "evaluate")
    assert actual == wanted
    plain = invoke("plain", input_rows(cases)).splitlines()
    assert all(x in ("True","False") for x in plain)
    assert mismatches(cases, [x == "True" for x in plain]) == []
    assert sql_check(cases, "sql") == []
    deps = {
        "owner": {"owner","expected_owner"}, "payer": {"payer","expected_payer"},
        "caller": {"caller"}, "project": {"project"}, "route": {"route"},
        "funding": {"funding"}, "price": {"price_known"},
        "expiry": {"observed_at","now","ttl"}, "unit": {"unit","expected_unit"},
        "balance": {"balance","amount"},
    }
    assert dependency_map("dependencies") == deps

    # Frozen requirement extension: no change to Eval, SQL, Deps.
    extras = []
    extended_reasons = []
    for i in range(3):
        for label, amount in [("zero",0),("negative",-1),("minimum",1),("exact",pilot.valid_claims()[i].balance)]:
            bundle = list(pilot.valid_claims())
            bundle[i] = replace(bundle[i], amount=amount)
            good = amount > 0
            extras.append((f"{i}-{label}", tuple(bundle), good))
            extended_reasons.append(set() if good else {"positive_amount"})
    extension_red = {
        "old_evaluator": mismatches(extras, [not r for r in reasons_for(extras, "evaluate")]),
        "old_sql": sql_check(extras, "sql"),
    }
    expected_bad = {name for name, _, good in extras if not good}
    assert len(expected_bad) == 6
    assert all(set(x) == expected_bad for x in extension_red.values()), extension_red
    all_cases = cases + extras
    assert reasons_for(all_cases, "evaluate-extended") == wanted + extended_reasons
    assert sql_check(all_cases, "sql-extended") == []
    assert dependency_map("dependencies-extended") == deps | {"positive_amount": {"amount"}}

    out = {
        "original_cases": len(cases),
        "direct_haskell": len(cases),
        "composed_haskell": len(cases),
        "generated_sql": len(cases),
        "explanation_sets": len(cases),
        "dependency_rules": len(deps),
        "red": red,
        "extension_cases": len(extras),
        "extension_red": extension_red,
        "extended_evaluator": len(all_cases),
        "extended_generated_sql": len(all_cases),
        "extended_explanation_sets": len(all_cases),
        "extended_dependency_rules": len(deps)+1,
        "sqlite": pilot.sqlite3.sqlite_version,
        "scope": "normalized synthetic claims, no authority or effects"
    }
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
