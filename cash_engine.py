#!/usr/bin/env python3
"""Daily Cash Closing Tool — 270 item #184.

Expected closing cash = opening cash + receipts - payments.
Enter denomination counts (Indian notes/coins) and the tool tallies
the physical cash; difference = counted - expected.
Positive difference = excess, negative = short. Pure arithmetic
on the user's own figures — no rule is invented.
"""
DENOMINATIONS = (2000, 500, 200, 100, 50, 20, 10, 5, 2, 1)
MAX_COUNT = 100_000


def _num(value, field, minimum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    opening = _num(payload.get("opening_cash"), "opening_cash", minimum=0)
    receipts = _num(payload.get("receipts"), "receipts", minimum=0)
    payments = _num(payload.get("payments"), "payments", minimum=0)
    denoms_raw = payload.get("denominations")
    if denoms_raw is None:
        denoms_raw = {}
    if not isinstance(denoms_raw, dict):
        raise ValueError("denominations must be an object")
    denoms = {}
    for d in DENOMINATIONS:
        raw = denoms_raw.get(str(d), denoms_raw.get(d, 0))
        if raw in (None, ""):
            raw = 0
        n = _num(raw, "denominations.%d" % d, minimum=0)
        if n != int(n):
            raise ValueError("denominations.%d must be a whole count" % d)
        if n > MAX_COUNT:
            raise ValueError("denominations.%d count is too large" % d)
        denoms[d] = int(n)
    counted_raw = payload.get("counted_cash")
    counted = None
    if counted_raw not in (None, ""):
        counted = _num(counted_raw, "counted_cash", minimum=0)
    return {"opening_cash": opening, "receipts": receipts,
            "payments": payments, "denominations": denoms,
            "counted_cash": counted}


def build(inp):
    opening = inp["opening_cash"]
    receipts = inp["receipts"]
    payments = inp["payments"]
    expected = round(opening + receipts - payments, 2)
    tally = {d: inp["denominations"][d] * d for d in DENOMINATIONS}
    tallied = round(sum(tally.values()), 2)
    counted = inp["counted_cash"] if inp["counted_cash"] is not None else tallied
    difference = round(counted - expected, 2)
    if difference > 0:
        status = "EXCESS of Rs %s" % _inr(difference)
    elif difference < 0:
        status = "SHORT by Rs %s" % _inr(-difference)
    else:
        status = "TALLIED — no difference"
    denom_lines = ["Rs %s x %d = Rs %s" % (_inr(d), inp["denominations"][d],
                                           _inr(tally[d]))
                   for d in DENOMINATIONS if inp["denominations"][d]]
    return {
        "title": "Daily cash closing — expected Rs %s, counted Rs %s: %s"
                 % (_inr(expected), _inr(counted), status),
        "inputs": {
            "opening_cash": opening,
            "receipts": receipts,
            "payments": payments,
            "denominations": {str(d): inp["denominations"][d]
                              for d in DENOMINATIONS},
            "counted_cash": counted,
        },
        "expected_closing": expected,
        "denomination_tally": tallied,
        "counted_cash": counted,
        "difference": difference,
        "status": status,
        "denomination_lines": denom_lines,
        "breakdown": [
            "Opening cash: Rs %s" % _inr(opening),
            "Receipts today: + Rs %s" % _inr(receipts),
            "Payments today: - Rs %s" % _inr(payments),
            "Expected closing cash: Rs %s" % _inr(expected),
            "Denomination tally: Rs %s" % _inr(tallied),
            "Counted cash: Rs %s" % _inr(counted),
            "Difference (counted - expected): Rs %s — %s"
            % (_inr(difference), status),
        ],
        "footnotes": [
            "Expected = opening + receipts - payments.",
            "Difference > 0 = excess cash; < 0 = short; 0 = tallied.",
            "If you enter a counted-cash figure directly it is used "
            "instead of the denomination tally.",
            "Record the short/excess in your books; this tool only "
            "computes it.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Expected closing:** Rs %s"
                     % _inr(result["expected_closing"]))
        lines.append("**Counted cash:** Rs %s" % _inr(result["counted_cash"]))
        lines.append("**Difference:** Rs %s (%s)"
                     % (_inr(result["difference"]), result["status"]))
        lines.append("")
        lines.append("## Denominations")
        for l in result["denomination_lines"]:
            lines.append("- " + l)
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Expected closing: Rs %s"
                     % _inr(result["expected_closing"]))
        lines.append("Counted cash: Rs %s" % _inr(result["counted_cash"]))
        lines.append("Difference: Rs %s (%s)"
                     % (_inr(result["difference"]), result["status"]))
        lines.append("")
        for l in result["denomination_lines"]:
            lines.append("- " + l)
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
