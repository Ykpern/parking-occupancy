# Parking Occupancy Simulator

Track virtual parking-space occupancy from synthetic sensor events.

## Overview

- Allocate and release parking spots
- Capacity reporting
- Duplicate event handling

## Architecture

An occupancy registry stores a boolean state for each numbered space, and updates snapshots as events arrive.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

No physical sensors or camera feeds. Actual deployment needs sensor calibration and privacy controls.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
