# System Design Part 1 - API Gateway and Rate Limiting (Concert Ticket App)

By Aventure Cloud

API gateway routing, response aggregation and auth, plus fixed-window boundary burst vs token bucket with 429s and a shared limiter store across gateway instances for NorthHarvest Tickets.

Fictional data only: NorthHarvest Tickets, seat B12, example domains/IPs.
Offline, standard-library-only Python. No API keys, no cloud resources,
nothing deployed. This is a teaching simulation, not production code.

Companion: System Design Part 2 covers related building blocks from a
general platform angle; this lab stays specific to the concert ticket app.

## Run

```bash
PYTHONPATH=src python3 -m gateway_rate_limit   # demo
python3 eval_gate.py              # eval gate (bypass + reject cases)
python3 -m pytest -q              # 11 tests
```

## Demo output (real run)

```text
aggregated /event-page: {'status': 200, 'event': {'id': 'evt-1', 'name': 'River Lights'}, 'seats': {'B12': 'available', 'B13': 'available'}, 'pricing': {'B12': 75, 'currency': 'USD'}}
no token: {'status': 401, 'error': 'unauthorized at gateway'}
token bucket burst: [200, 200, 200, 429, 429]
fixed window across boundary (3 end + 3 start = 6 in ~3s): [True, True, True, True, True, True]
token bucket same times: [True, True, True, False, False, False]
```

## Eval gate output (real run)

```text
PASS rate-limit bypass via second gateway instance blocked (shared store), 429 returned
PASS unauthenticated request rejected at gateway 401
EVAL GATE: PASS
```

## Key ideas

- Gateway = single entry: routing, auth, rate limiting, aggregation.
- Fixed window allows a 2x burst across the boundary; token bucket smooths it.
- 429 should carry Retry-After so clients back off politely.
- Limiter state must be shared across gateway instances or attackers rotate instances.

## Honest limits

- Simulation only: in-memory state, no network, no database, no deployment.
- Numbers come from the deterministic demo/tests above, not benchmarks.
- 11 self-written regression tests covering the behaviours in
  `tests/test_core.py` and the reject cases in `eval_gate.py`.

## Layout

- `src/gateway_rate_limit/core.py` - implementation
- `src/gateway_rate_limit/__main__.py` - demo (`python -m gateway_rate_limit`)
- `tests/test_core.py` - pytest suite
- `eval_gate.py` - gate script, exits non-zero on any failed check
- `knowledge/notes.md` - study notes
