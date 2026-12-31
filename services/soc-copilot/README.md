# SOC Copilot (optional local service)

A small, **advisory-only** Wazuh alert triage helper adapted from
[`philfunk/cyber-range`](https://github.com/philfunk/cyber-range) (MIT,
Copyright (c) 2026 Philippe Funk; see `LICENSE.upstream`).

It reads newline-delimited JSON alerts from a read-only mounted file, writes
bounded triage reports to a separate volume, and offers a small loopback-only
read view. Any optional Ollama analysis is local and strictly advisory: there
is **no** containment, blocking, or automated response endpoint.

## Safety properties

- **Advisory only:** reports carry `advisory only; no automated response was
  taken.` and cannot mutate a host, network, or Wazuh instance.
- **Deterministic fallback:** without a model (or when it is unavailable) the
  service derives severity from the Wazuh rule level and still writes a usable
  report with `analysis_source: deterministic-fallback`.
- **Untrusted alert data:** alert JSON is framed as untrusted data in the
  prompt and bounded in size; model output is schema-checked and length-capped
  before storage or display.
- **Loopback by default:** the service binds `127.0.0.1` unless
  `COPILOT_BIND=0.0.0.0` is set inside a container whose published port is
  loopback-only.
- **Small container surface:** non-root UID 10001, read-only root filesystem,
  `cap_drop: ALL`, `no-new-privileges`, a 256 MiB memory limit, and only the
  reports volume is writable.
- **No third-party runtime dependencies:** Python standard library only.

## Run locally

Triage the included synthetic sample without Docker or a model:

```bash
cd services/soc-copilot
python -m soc_copilot.copilot --triage-file examples/alerts.json
```

Run static policy checks and tests:

```bash
python validate.py
python -m unittest discover -s tests -v
```

`validate.py` uses PyYAML and checks the compose security policy, Dockerfile
user, and source syntax. The unit tests use only the Python standard library.

Run the container against a Wazuh alerts file (read-only mount):

```bash
cd services/soc-copilot
WAZUH_ALERTS_PATH=/path/to/wazuh/logs/alerts/alerts.json \
  PROCESS_EXISTING_ALERTS=0 docker compose up --build
```

Open `http://127.0.0.1:8082/` or `http://127.0.0.1:8082/reports.json`.
To process the synthetic example file on first start, add
`PROCESS_EXISTING_ALERTS=1`.

### Optional local model

AI analysis is disabled unless `OLLAMA_URL` is set. To use an Ollama instance
running on the Docker host:

```bash
OLLAMA_URL=http://host.docker.internal:11434 \
OLLAMA_MODEL=llama3.2:3b \
  docker compose up --build
```

Do not point it at a third-party API endpoint or send real production alerts
without checking your institution's data-handling policy. When the model is
missing, slow, or returns unexpected output, the deterministic fallback still
produces a report and records a bounded `ai_error`.

## Endpoints

- `GET /healthz` - `{"status": "ok", "advisory_only": true}`
- `GET /reports.json` - newest-first bounded report list
- `GET /` - HTML view with escaped report cards and a 15-second refresh

## Environment

| Variable | Default | Purpose |
|---|---|---|
| `ALERTS_PATH` | `/alerts/alerts.json` | JSON Lines alert file |
| `REPORTS_PATH` | `/reports/triage.jsonl` | Append-only report file |
| `MIN_RULE_LEVEL` | `10` | Ignore lower Wazuh rule levels |
| `PROCESS_EXISTING_ALERTS` | `0` | Set `1` to import existing lines on first run |
| `POLL_INTERVAL` | `5` | Seconds between file polls |
| `OLLAMA_URL` | empty | Optional local Ollama base URL; empty disables AI |
| `OLLAMA_MODEL` | `llama3.2:3b` | Optional model name |
| `OLLAMA_TIMEOUT` | `90` | Per-alert model timeout in seconds |
| `COPILOT_BIND` | `127.0.0.1` | Bind address |
| `COPILOT_PORT` | `8082` | Listen port |

## Relation to OpenCyberRange

The service is a companion for instructors and learners working with Wazuh and
SOC triage practice. It is not started by the main platform and is not wired
into learner records, grading, or the classroom API. See
[`docs/HOMELAB-EXTERNAL-TRACKS.md`](../../docs/HOMELAB-EXTERNAL-TRACKS.md) for
the wider homelab and external-track map.
