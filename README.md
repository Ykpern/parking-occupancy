# Parking Occupancy Simulator

A parking controller receives repeated and sometimes invalid sensor changes. This prototype studies how its occupancy store can avoid double counting and maintain a transition journal.

[![Tests](https://github.com/Ykpern/parking-occupancy/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/parking-occupancy/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/parking-occupancy.git
cd parking-occupancy
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Status messages are state updates

The parking model tracks occupied spots and distinguishes unsupported identifiers from valid status changes. An independent occupancy journal checks spot bounds, identifies repeated states and records free-space count, peak occupancy and status-change evidence.

Treating repeated occupied messages as arrivals would inflate counts. Indexing by spot and checking bounds preserves the relationship between occupied and free capacity.

### Idempotent occupancy events

The occupancy journal rejects out-of-range spot identifiers and does not double-count a repeated occupied/free state.

```mermaid
flowchart TD
    A["Spot capacity and events"] --> B["Read next spot and requested state"]
    B --> C{"Spot inside configured bounds?"}
    C -->|No| D["Count invalid input"]
    C -->|Yes| E{"State already equals request?"}
    E -->|Yes| F["Count duplicate without modifying occupancy"]
    E -->|No| G{"Occupied requested?"}
    G -->|Yes| H["Add spot to occupied set"]
    G -->|No| I["Remove spot from occupied set"]
    F --> J["Record occupancy and free spots"]
    H --> J
    I --> J
    D --> K{"Events remain?"}
    J --> K
    K -->|Yes| B
    K -->|No| L["Peak occupancy, invalid and duplicate counts"]
```

## A repeated sensor state should not add a car

Three spaces are configured. One occupied event is repeated, another space becomes occupied, the first frees, and a fourth spot is invalid. The journal counts one duplicate and one invalid event, with peak occupancy of two thirds.

`capacity` is the number of spots; `events` lists spot IDs starting at one and their boolean occupied state.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `capacity`: integer; `events`: array (5 items; object).

- Core peak occupancy utilization: `0.6666666666666666` (`peak_utilization`)
- Repeated state events: `1` (`engineering_analysis.duplicates`)
- Out-of-bounds events: `1` (`engineering_analysis.invalid`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

[`test_occupancy_journal.py`](test_occupancy_journal.py) checks the sample invariants, including:

```python
self.assertEqual(report['duplicates'], 1)
self.assertEqual(report['invalid'], 1)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_parking_model.py
python test_parking_session.py
python test_server.py
python test_occupancy_journal.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`parking_model.py`](parking_model.py) — Update simulated parking state. Code: `Parking`.
- [`parking_session.py`](parking_session.py) — Capacity and duplicate report (scenario orchestration). Code: `base_run`, `run`.
- [`occupancy_journal.py`](occupancy_journal.py) — Record idempotent occupancy journal. Code: `analyze`.

## Exercise another request sequence

Repeat an occupied event and supply an out-of-range spot; compare their distinct outcomes.

## Deployment boundaries

There is no physical sensor integration, reservation service or distributed synchronization.
