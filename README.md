# SentinelOT Platform

![SentinelOT Platform 3D plant, network paths, and responsive interfaces](docs/images/sentinelot-banner.png)

An interactive OT security platform for tracing simulated PLC attacks through a Purdue-style plant, validating alarm changes, and supporting a human operator’s decision.

[Live demo](https://sentinelot-platform-site.vercel.app/) · [Repository](https://github.com/ToniGift/sentinelOT-platform)

![SentinelOT showing a simulated unauthorized setpoint write, its path through the plant and the resulting alarm](docs/images/plant-demo.png)

## Try it in two minutes

No API keys are needed for the browser demo.

```powershell
git clone https://github.com/ToniGift/sentinelOT-platform.git
cd sentinelOT-platform
python -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open `http://localhost:8080`, then:

1. On **Live attack**, choose **Raise the sealer setpoint** and follow the trace to `PLC-Line1`.
2. Set **FW-303** to **DENY**, repeat the attack, and observe the simulated path stop at the firewall.
3. Open **Recorded**, select the PLC mode-change alert, and review the escalation evidence.
4. Open **Limits**, compare the current and proposed sealer limits, and read the AlarmOps decision.

The local server is the shortest path to the core experience. A WebGL-capable browser and access to the three.js CDN are required.

## Problem → Attack → Detection → Human decision → Limits

### Problem

In OT environments, an alert is useful only when an analyst can connect the event to the affected asset, network path, process consequence, and alarm state. Alarm-limit changes add a second risk: a process may continue while the alarm no longer detects the fault.

### Attack

The browser models an office-host-to-PLC path, including simulated Modbus/TCP writes, register scanning, process consequences, and a PLC `RUN` to `PROGRAM` mode change. DNP3, OPC UA and RDP appear as scenario types; they are demonstrations, not protocol servers.

### Detection

The plant view links the alert to the asset and Purdue level. Recorded scenarios retain their original fields and JSON. The backend can run a five-agent triage pipeline with intake, threat-intelligence analysis, ATT&CK for ICS mapping, triage, and advice. Validation checks evidence references, technique IDs, and priority consistency.

### Human decision

The platform presents an escalation, investigation, or likely-benign recommendation for review. It does not silently turn a model output into a control action. The operator can inspect the trace, alert evidence, network decision, process state, and reset behavior before deciding what to do next.

### Limits

AlarmOps replays generated readings against current and proposed limits, then reports detection changes, missed faults, and gate violations. The checked dataset is synthetic. In the recorded example, widening the sealer high limit to 250 °C changes detection from 35/35 to 30/35 generated faults, so the change is blocked.

## Architecture

The browser plant is a simulation; the optional Python service adds triage and fresh AlarmOps calculations.

```mermaid
flowchart LR
    Office[Office host] --> FW1[Firewall / segmentation]
    FW1 --> DMZ[Purdue 3.5 DMZ]
    DMZ --> FW2[Control boundary]
    FW2 --> HMI[HMI]
    HMI --> PLC[PLC]
    PLC --> Process[Simulated process]
    Process --> Alarms[AlarmOps limits]
    PLC --> Detect[Alert + trace + evidence]
    Detect --> Human[Human operator decision]
    API[FastAPI service] --> Triage[Validated alert triage]
    Triage --> Detect
```

The model spans Purdue levels 0–5, including a DMZ at level 3.5, with PLC, HMI, process, network zones, firewall rules, and simulated Modbus/TCP, DNP3, OPC UA, and RDP scenarios. The static showcase runs the browser model directly. The Python service provides FastAPI routes, saved SQLite results, optional model/search integrations, and AlarmOps replay.

## Project layout

```text
sentinelOT-platform/
├── site/        Standalone static 3D plant showcase
├── static/      Editable plant page and triage interface source
├── triage/      FastAPI service, alert triage, validation, and lab adapters
├── alarmops/    AlarmOps library, replay logic, and tests
├── plant/       Generated plant data, process models, and alarm rules
├── data/        Asset inventory, ATT&CK for ICS data, and public alerts
├── results/     Recorded synthetic triage evaluations
├── tests/       Platform, browser, simulation, and data tests
├── scripts/     Build, capture, and recorded-data utilities
└── docs/        Manuals, methodology, images, and runbooks
```

The recommended entry point is `site/` for the browser-only demonstration. Use `triage/` when you need the Python service, and refer to `docs/` for setup, architecture, lab adapters, and evaluation details.

## Security decisions

- Keep the plant and traffic simulated; never send control commands to real equipment.
- Make network reachability visible through explicit firewall switches and zone-to-zone paths.
- Treat alarm-limit changes as a safety decision, not just a configuration edit.
- Keep original alert fields and evidence visible beside simplified summaries.
- Validate model output before presenting a recommendation.
- Label recorded, synthetic, simulated, and externally sourced material separately.

## Honest limits

- This is a learning, demonstration, and experimentation platform—not a live control system.
- The plant, traffic, scenarios, and alarm-limit dataset are simulated or synthetic.
- The optional ELK and passive Modbus adapters are implemented and unit tested, but have not been validated against a live lab.
- Modbus/TCP, DNP3, OPC UA, and RDP scenarios do not implement those protocol servers.
- AlarmOps results do not establish detection performance on real industrial networks.
- A real deployment would require site-specific inventories, access controls, validation, operating procedures, and safety review.
- Backend triage may send alert content to configured external model/search services; review that data flow before enabling it.

## Full local service

The browser demo above is the recommended first run. For triage and fresh AlarmOps calculations, use Python 3.11+ and configure the required model/search settings.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m uvicorn triage.main:app --host 127.0.0.1 --port 8000
```

The full service requires the configured Nebius and Tavily credentials, model IDs, and admin token described in `.env.example`. Keep `.env` private.

## Live AI testing and real-factory boundary

The public browser demo does not require API keys. It uses simulated attacks, browser detection rules, and recorded results.

To test the live AI triage and fresh AlarmOps calculations locally:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m uvicorn triage.main:app --host 127.0.0.1 --port 8000
```

Before starting the service, configure the Nebius API key and model IDs, Tavily API key, and `APP_ADMIN_TOKEN` in `.env`. Review the external model and search data flow before enabling live AI requests.

SentinelOT Platform does not connect to or control a real factory. The plant, attacks, traffic, and process data are simulated. The optional ELK and passive Modbus adapters have not been validated against a live factory. Real-world use would require an isolated lab, site-specific approval, safety controls, inventories, credentials, and validation procedures.

## Tests and evidence

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt -r alarmops/requirements-dev.txt
.venv\Scripts\python -m pytest

Push-Location alarmops
..\.venv\Scripts\python -m pytest
Pop-Location
```

The repository tests cover API behavior, stubbed triage, alarm-limit replay, recorded alert data, process simulation, firewall reachability, reset/selection behavior, and browser layouts. Browser tests use Playwright when a supported browser is installed. Tests do not call external model or search APIs.

Evidence and methodology are in [`results/`](results/), [`docs/EVALUATION.md`](docs/EVALUATION.md), and [`docs/RUN_IT.md`](docs/RUN_IT.md). The numbers in this README refer only to the generated recorded dataset described by the repository.

## Further reading

- [How it works](docs/HOW_IT_WORKS.md)
- [Plant model](docs/TEST_PLANT.md)
- [Local setup](docs/RUN_IT.md)
- [Lab adapters](docs/LABSHOC.md)
- [Full manual](docs/MANUAL.md)
- [User manual — download Word](https://github.com/ToniGift/sentinelOT-platform/raw/refs/heads/main/docs/SentinelOT-User-Manual.docx)
- [Evaluation](docs/EVALUATION.md)

## Roadmap

- Connect the documented lab adapters to a controlled, isolated lab and validate the integration boundary.
- Expand protocol-aware evidence and operator workflows without implying live control.
- Keep improving the evaluation methodology, test coverage, and explanation of simulated versus observed data.

## History

**SentinelOT** began as the hackathon project. **SentinelOT Platform** is the expanded system: a simulated plant, Purdue-style network model, AlarmOps alarm-limit gate, firewall/segmentation behavior, recorded evidence, and optional alert-triage service. The history is preserved in the [SentinelOT repository](https://github.com/ToniGift/sentinelOT).

## Contact

Anthony Afonughe · based in Poland

- [Email](mailto:anthonygift2019@gmail.com)

## Credits and license

Built by **Anthony Afonughe**, an OT/ICS security engineer.

The project combines [SentinelOT](https://github.com/ToniGift/sentinelOT), [AlarmOps](https://github.com/ToniGift/AlarmOps), MITRE ATT&CK for ICS, three.js, FastAPI, Nebius-hosted models, and Tavily. MITRE does not endorse this project.

Released under the [MIT license](LICENSE). See [NOTICE.md](NOTICE.md) for attribution and third-party terms.
