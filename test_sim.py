#!/usr/bin/env python3
"""Sim tests for daily-cash-closing-tool (no server, no LLM).

Run: python3 test_sim.py
Acceptance: opening 5000 + receipts 12000 - payments 3000 = 14000
expected. Denominations 2x2000 + 10x500 + 5x200 + 10x100 + 4x50
+ 5x20 + 10x10 = 4000+5000+1000+1000+200+100+100 = 11400 -> short 2600.
"""
import sys

import cash_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def sample():
    return {"opening_cash": 5000, "receipts": 12000, "payments": 3000,
            "denominations": {"2000": 2, "500": 10, "200": 5, "100": 10,
                              "50": 4, "20": 5, "10": 10, "5": 0,
                              "2": 0, "1": 0}}


def main():
    r = cash_engine.build(cash_engine.parse_inputs(sample()))
    check("expected 14000", r["expected_closing"] == 14000,
          str(r["expected_closing"]))
    check("tally 11400", r["denomination_tally"] == 11400,
          str(r["denomination_tally"]))
    check("difference -2600", r["difference"] == -2600,
          str(r["difference"]))
    check("status SHORT", "SHORT" in r["status"], r["status"])
    # tallied exactly: add 2600 -> 13x200 more (200: 5 -> 18)
    p = sample()
    p["denominations"]["200"] = 18
    r = cash_engine.build(cash_engine.parse_inputs(p))
    check("tallied 0 diff", r["difference"] == 0 and "TALLIED" in r["status"],
          str(r["difference"]))
    # excess: add 4000 more (2000: 2 -> 4)
    p = sample()
    p["denominations"]["2000"] = 4
    r = cash_engine.build(cash_engine.parse_inputs(p))
    check("excess 1400", r["difference"] == 1400 and "EXCESS" in r["status"],
          str(r["difference"]))
    # counted_cash override beats the tally
    p = sample()
    p["counted_cash"] = 14000
    r = cash_engine.build(cash_engine.parse_inputs(p))
    check("counted override tallies", r["counted_cash"] == 14000
          and r["difference"] == 0)
    # no denominations given -> tally 0, short by full expected
    r = cash_engine.build(cash_engine.parse_inputs({
        "opening_cash": 1000, "receipts": 0, "payments": 0}))
    check("no denoms: short 1000", r["denomination_tally"] == 0
          and r["difference"] == -1000)
    # validation
    for bad, why in [
            ({"opening_cash": -1, "receipts": 0, "payments": 0}, "opening -ve"),
            ({"opening_cash": 0, "receipts": -1, "payments": 0}, "receipts -ve"),
            ({"opening_cash": 0, "receipts": 0, "payments": -1}, "payments -ve"),
            ({"opening_cash": 0, "receipts": 0, "payments": 0,
              "denominations": {"500": 1.5}}, "fractional count"),
            ({"opening_cash": 0, "receipts": 0, "payments": 0,
              "denominations": {"500": -1}}, "negative count"),
            ({"opening_cash": 0, "receipts": 0, "payments": 0,
              "denominations": "nope"}, "denoms not dict"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            cash_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = cash_engine.build(cash_engine.parse_inputs(sample()))
    md = cash_engine.export_text(r, "md")
    check("export md has 14,000.00", "14,000.00" in md, md[:300])
    txt = cash_engine.export_text(r, "txt")
    check("export txt has SHORT", "SHORT" in txt)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
