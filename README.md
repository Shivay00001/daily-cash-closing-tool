# Daily Cash Closing Tool

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Opening cash + receipts − payments = expected closing cash. Enter denomination counts to tally the physical cash; the tool reports short / excess against the expected figure.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Expected closing cash = opening cash + receipts − payments.
- Denomination tally = sum over Rs 2000 / 500 / 200 / 100 / 50 / 20 / 10 / 5 / 2 / 1 of (count x value).
- Difference = counted cash − expected closing. Positive = excess, negative = short, zero = tallied.
- If a counted-cash figure is entered directly it is used instead of the denomination tally.
- Pure arithmetic on the figures you entered — record the short/excess in your books; this tool only computes it.