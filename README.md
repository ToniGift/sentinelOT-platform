# SentinelOT Platform

**A human-in-the-loop OT security and alarm-validation prototype for a simulated packaging plant.**

## Try the live demo first

**[Open the live demo](http://sentinelot.213-239-174-15.sslip.io/)** · [backup address](http://213.239.174.15) · no login required

The demo is based in the browser: a 3D plant, simulated Modbus/TCP activity,
network segmentation, recorded alert evidence and AlarmOps limit checks. Every
plant, host, packet, alarm and verdict is simulated. SentinelOT recommends what
an operator should review; it never sends a control command to real equipment.

![SentinelOT showing a simulated unauthorized setpoint write, its path through the plant and the resulting alarm](docs/images/plant-demo.png)

*The simulated office workstation writes a 240 °C sealer setpoint. The red path
shows the route to PLC-Line1 and the resulting alarm.*

### A two-minute tour

1. Open **Live attack** and choose **Raise the sealer setpoint**. Watch the 3D
   trace, Modbus/TCP log, alarm and process value change.
2. Click **Reset demo** in the annunciator. It returns the attack, process,
   alarms and trace to the clean starting state in one click; no Ack, Restore or
   waiting for the sealer to cool is needed.
3. Open **Recorded**, select an alert, and read the original input, verdict,
   evidence and plant trace. Use **Reset demo** to clear the selection.
4. Open **Segmentation**, switch a rule to **DENY**, then run an attack. The
   attempt stops at the simulated firewall and the controller stays unchanged.
5. Open **Limits** and try **Widen the sealer high limit to 250 °C**. The
   generated replay shows why AlarmOps blocks a change that would hide faults.

The 3D view follows Purdue levels 0–5, including a DMZ at level 3.5. The other
views cover a What-if process sandbox, twelve recorded synthetic scenarios and a
separately sourced public incident reference. The navigation stays intentionally
small: Plant, Tags, Method and About.

## Architecture

The static showcase works without API keys. The Python service adds fresh AI
triage and live AlarmOps calculations.

```mermaid
flowchart TD
    Site["site/index.html\nstatic showcase"] --> Browser["Browser\n3D plant + simulation + recorded evidence"]
    Browser -. "optional limit requests" .-> API
    UI["static/index.html\ntriage interface"] --> API
    subgraph Service["Python service"]
      API["FastAPI"] --> Pipeline["five-agent triage"]
      Pipeline --> Checks["schema, evidence and safety checks"]
      Checks --> Store[(SQLite results)]
      API --> AlarmOps["AlarmOps replay + change gate"]
    end
    Inventory["asset inventory + ATT&CK for ICS"] --> Pipeline
    Pipeline <--> Models["Nebius model API"]
    Pipeline <--> Search["Tavily search"]
    Data["generated sensor data + alarm rules"] --> AlarmOps
```

The live browser attack uses fixed, visible detection rules. Its analyst note is
prewritten when live AI is unavailable. The recorded alerts come from the full
five-agent pipeline, with code checks for evidence references, technique IDs and
priority consistency. AlarmOps replays generated sensor readings against current
and proposed limits. Optional ELK and passive Modbus adapters are included but
have not been validated against a live lab.

## Security, limits and evidence

- This is a **simulated-only** demonstration. It is not a plant controller,
  IDS, safety system or production recommendation.
- The live page models traffic and process consequences in JavaScript; it does
  not open a Modbus connection or write to a PLC.
- All alert inputs, plant assets, packet logs, fault labels and evaluation data
  are synthetic. The public incident entry is linked to its publisher and is
  not presented as a SentinelOT-captured alert.
- Backend triage can send alert content to configured model and search services.
  Keep `.env` and API credentials private. Public demo requests are rate-limited
  per visitor and per day.
- Results are evidence for a prototype, not a claim of detection performance on
  real industrial networks. A real deployment needs site-specific inventories,
  access control, change management, validation and operating procedures.

## Run locally

For the browser-only demo, no API keys or Python packages are needed:

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open **http://localhost:8080**. The 3D view needs a WebGL-capable browser and
the three.js CDN. The same page can be opened directly, but a local server gives
the most consistent browser behavior.

For the full platform, use Python 3.11+, a Nebius API key, a Tavily API key and
the model IDs configured in `.env`:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m uvicorn triage.main:app --host 127.0.0.1 --port 8000
```

Then use `/sentinelot.html` for the 3D page, `/` for triage, `/api/health` for
health and `/docs` for the API reference. Docker instructions and deployment
notes are in [docs/RUN_IT.md](docs/RUN_IT.md) and [docs/DEPLOY.md](docs/DEPLOY.md).

## Tests and evidence

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt -r alarmops/requirements-dev.txt
.venv\Scripts\python -m pytest
Push-Location alarmops
..\.venv\Scripts\python -m pytest
Pop-Location
```

The test suite covers API behavior, stubbed triage, AlarmOps replay and gates,
recorded data, the 3D plant model, browser layouts, simulated attacks, firewall
reachability, palette contrast and the one-click Reset demo flow. Browser tests
use an installed Edge or Chrome and skip explicitly when no browser is present.
They do not call external model or search APIs.

Recorded synthetic evaluation files are in [`results/`](results/). The detailed
methodology and limitations are in [docs/EVALUATION.md](docs/EVALUATION.md).
The screenshot in this README is generated from the static showcase with
`scripts/capture_readme.py`.

## Links

- [How it works](docs/HOW_IT_WORKS.md) · [Test plant](docs/TEST_PLANT.md) ·
  [Examples](docs/EXAMPLES.md) · [Full manual](docs/MANUAL.md)
- [Testing the demo](docs/TESTING.md) · [Local setup](docs/RUN_IT.md) ·
  [Lab adapters](docs/LABSHOCK.md) · [Evaluation](docs/EVALUATION.md)
- [User manual — Word download](https://github.com/ToniGift/sentinelOT-platform/raw/main/docs/SentinelOT-User-Manual.docx)
- [MIT license](LICENSE) · [third-party notices](NOTICE.md)

## Contact

Built by **Anthony Afonughe**, an OT/ICS security engineer based in Bydgoszcz,
Poland.

[Email](mailto:anthonygift2019@gmail.com) ·
[LinkedIn](https://www.linkedin.com/in/anthony-afonughe/) ·
[GitHub](https://github.com/ToniGift)

The project combines [SentinelOT](https://github.com/ToniGift/sentinelOT) and
[AlarmOps](https://github.com/ToniGift/AlarmOps). It uses MITRE ATT&CK for ICS,
three.js, FastAPI, Nebius-hosted models and Tavily. MITRE does not endorse this
project.
