# Parking Occupancy Simulator

[![Tests](https://github.com/Ykpern/parking-occupancy/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/parking-occupancy/actions/workflows/tests.yml)

A parking controller receives repeated and sometimes invalid sensor changes. This prototype studies how its occupancy store can avoid double counting and maintain a transition journal.

## How it works

The parking model tracks occupied spots and distinguishes unsupported identifiers from valid status changes. An independent occupancy journal checks spot bounds, identifies repeated states and records free-space count, peak occupancy and status-change evidence.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/parking-occupancy.git
cd parking-occupancy
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`capacity` is the number of spots; `events` lists spot IDs starting at one and their boolean occupied state.

| Field | Shape in the fixture |
| --- | --- |
| `capacity` | integer |
| `events` | array (5 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "capacity": 3,
  "events": [
    {
      "spot": 1,
      "occupied": true
    },
    {
      "spot": 1,
      "occupied": true
    },
    {
      "spot": 2,
      "occupied": true
    },
    {
      "spot": 1,
      "occupied": false
    },
    {
      "spot": 4,
      "occupied": true
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `peak_utilization` | Core peak occupancy utilization | `0.6666666666666666` |
| `engineering_analysis.duplicates` | Repeated state events | `1` |
| `engineering_analysis.invalid` | Out-of-bounds events | `1` |

The `engineering_analysis` section comes from `occupancy_journal.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Repeat an occupied event and supply an out-of-range spot; compare their distinct outcomes.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`parking_model.py`](parking_model.py) | Update simulated parking state. |
| [`parking_session.py`](parking_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`occupancy_journal.py`](occupancy_journal.py) | Record idempotent occupancy journal. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `occupancy_journal.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_occupancy_journal.py`](test_occupancy_journal.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['duplicates'], 1)
self.assertEqual(report['invalid'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_parking_model.py
python test_parking_session.py
python test_server.py
python test_occupancy_journal.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

There is no physical sensor integration, reservation service or distributed synchronization.
