# SentinelOT Platform

**An interactive OT security and alarm-validation prototype for a simulated packaging plant.**

[Read the manual online](docs/MANUAL.md) · [Download the Word manual](https://github.com/ToniGift/sentinelOT-platform/raw/refs/heads/main/docs/SentinelOT-User-Manual.docx)

SentinelOT shows how an industrial alert relates to machines, network zones and
process conditions. It combines a browser-based 3D plant, an AI alert-triage
backend, and AlarmOps checks that identify alarm-limit changes which would hide
faults.

The plant and its traffic are simulated. The platform recommends actions for
human review; it does not send control commands to real equipment.

![SentinelOT showing a simulated unauthorized setpoint write, its path through the plant and the resulting alarm](docs/images/plant-demo.png)

*Current application screenshot: an office host writes a 240 °C sealer setpoint.
The red trace shows the simulated route to PLC-Line1.*

## What you can do

| View | What it demonstrates |
|---|---|
| **Live attack** | Simulated Modbus/TCP writes, a register scan, process consequences and operator alarm handling |
| **Recorded** | Twelve saved scenario verdicts, original alert fields and JSON, plus a separately sourced CISA public incident alert |
| **Limits** | How proposed alarm limits change fault detection, with live AlarmOps checks when the backend is available |
| **What-if** | A browser sandbox for sealer temperature, conveyor speed, tank level, pressure and flow |
| **Segmentation** | Firewall switches, zone-to-zone reachability and the difference between approved and unapproved network paths |

The 3D view follows Purdue levels 0–5, including a DMZ at level 3.5. Selecting an
asset or a recorded scenario connects its network position to the equipment it
affects. The simulation includes Modbus/TCP, DNP3, OPC UA and RDP scenarios; these
are demonstrations, not implementations of those protocol servers.

### Mobile-responsive interface

The plant interface adapts to desktop, tablet and phone screens. On smaller
screens, panels stack vertically, alert details are compact, and the 3D view
reduces label clutter. Touch gestures support plant navigation, and **Show trace**
returns you to the plant when a trace is active. Selecting a recorded alert
brings its result into view; **Back to alerts** and **Reset selection** work on
mobile too. Browser tests cover phone and desktop layouts.

## Architecture

The **static showcase** and **Python service** are separate ways to use the project.
Vercel can serve the showcase by itself. AI triage and fresh AlarmOps calculations
require the Python service.

```mermaid
flowchart TD
    Static["Static showcase: site/index.html"] --> Plant["Browser: 3D plant, simulation and recorded alerts"]
    Plant --> BrowserModel["JavaScript process and network models"]
    TriageUI["Triage interface: static/index.html"] --> API
    Plant -->|"Optional: live alarm-limit requests"| API

    subgraph Backend["Python service"]
        API["FastAPI routes"] --> Pipeline["Five-agent alert triage"]
        Pipeline --> Checks["Code validation and safety checks"]
        Checks --> Store[("SQLite saved results")]
        API -->|"Read saved results"| Store
        API --> AlarmOps["AlarmOps replay and change gate"]
    end

    Inventory["Asset inventory and ATT&CK for ICS catalogue"] --> Pipeline
    Pipeline <-->|"Model requests"| Models["Nebius model API"]
    Pipeline <-->|"Threat-intelligence search"| Search["Tavily API"]
    PlantData["Generated sensor data, fault labels and alarm rules"] --> AlarmOps
    Lab["Optional lab adapters: ELK and passive Modbus sniffer"] -.->|"Alert input; lab integration not validated"| API
```

The triage agents perform **intake, threat-intelligence analysis, ATT&CK mapping,
triage and advice**. Code checks validate model outputs, evidence references,
technique IDs and priority consistency. Saved results are stored in SQLite.

AlarmOps is bundled in `alarmops/` and imported as a library. The main platform
does not need a second AlarmOps web service. Its change gate replays generated
readings against current and proposed limits, then reports detection changes,
missed faults and gate violations.

The Live tab uses fixed browser detection rules. Its analyst explanation uses a
prewritten fallback when live AI is unavailable; this is separate from the
five-agent backend triage pipeline.

## Quick start: browser demo

Use this option to explore the plant without API keys or Python packages.
From the repository folder:

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open **http://localhost:8080**. Stop the server with **Ctrl+C**.

The 3D view needs a WebGL-capable browser and access to the three.js CDN. The
simulation also opens directly from `site/index.html`; a local HTTP server is
recommended for a consistent browser experience.

### Try the main flows

1. **Launch an attack.** On **Live attack**, choose **Raise the sealer setpoint**.
   Watch the plant trace, the alarm window and the process temperature.
2. **Read a saved verdict.** Open **Recorded** and select an alert. Its result is
   brought into view automatically. **Back to alerts** returns to the list;
   **Reset selection** clears the selected result and trace.
3. **Block a simulated path.** On a fresh page, set **FW-303 to DENY**, then launch
   an attack. The trace stops at the firewall and the controller is unchanged.
   The blocked-attempt message is informational, not a process alarm.
4. **Compare alarm limits.** On **Limits**, select **Widen the sealer high limit
   to 250 °C**. The saved result is **Blocked**: detection falls from 35/35 to
   30/35 faults in the generated dataset. Static hosting labels this **Recorded**.
5. **Explore process behavior.** Use **What-if** to vary the simulated process and
   compare current limits with proposed ones.

### Alert colors and Reset

The Recorded list is ordered by verdict:

| Color | Verdict | Priority | Scenarios |
|---|---|---|---:|
| Red | Escalate | P1 | 4 |
| Yellow | Investigate | P2 | 4 |
| Blue | Likely benign | P4 | 4 |

The **PLC switched from RUN to PROGRAM** scenario belongs to the red group.
The blue group includes routine polling and engineering activity judged likely
benign in the saved evaluations. Approved network access alone does not establish
that a process action is benign.

For **live alarms**, use **Ack all → Restore from HMI-Line1 → Reset**. The
temperature alarm may require time for the sealer to cool. Reset keeps alarms
whose conditions remain active and explains the remaining steps. It also clears
recorded selections and blocked-attempt information.

![A selected recorded PLC mode-change alert showing its Escalate P1 verdict, plant trace, original input and Reset selection control](docs/images/recorded-alert-result.png)

*Recorded scenario result. The original source fields remain visible alongside
the simplified plant trace.*

The separate **Real-world public alert** entry summarizes CISA's
[28 November 2023 Unitronics PLC incident alert](https://content.govdelivery.com/accounts/USDHSCISA/bulletins/37d467f).
It links to official sources. It was not captured or triaged by SentinelOT and
does not include an invented victim address, packet log, priority or plant trace.

## Run the full platform

Requirements: **Python 3.11+**, a Nebius API key, a Tavily API key and valid model
IDs for the five agent settings. Commands below are for PowerShell.

```powershell
git clone https://github.com/ToniGift/sentinelOT-platform.git
cd sentinelOT-platform
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

# Preserve an existing configuration.
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` before starting the server:

| Setting | Purpose |
|---|---|
| `NEBIUS_API_KEY`, `NEBIUS_BASE_URL` | Model API authentication and endpoint |
| `TAVILY_API_KEY` | Threat-intelligence search |
| `MODEL_INTAKE`, `MODEL_INTEL`, `MODEL_MAPPER`, `MODEL_TRIAGE`, `MODEL_ADVISOR` | Model IDs available in your account |
| `APP_ADMIN_TOKEN` | Token required by `POST /api/triage` through the `X-Admin-Token` header |
| `DEMO_PER_IP_HOUR`, `DEMO_DAILY_CAP` | Limits for demo triage requests |

Keep `.env` private; it is excluded from Git. The current backend initializes
model/search clients on import and requires those settings even if you only plan
to explore the plant. Use the static option when you do not need the backend.

```powershell
.venv\Scripts\python -m uvicorn triage.main:app --host 127.0.0.1 --port 8000
```

| Address | Purpose |
|---|---|
| http://localhost:8000/sentinelot.html | 3D plant with live AlarmOps routes available |
| http://localhost:8000/ | AI triage interface |
| http://localhost:8000/api/health | Server health check |
| http://localhost:8000/docs | API documentation |

On Linux/macOS, use `python3` to create the environment and
`.venv/bin/python` in place of `.venv\Scripts\python`.

### Docker

After configuring `.env`, run:

```powershell
docker compose up --build
```

Open **http://localhost/sentinelot.html** for the plant or **http://localhost/**
for triage. The Compose setup includes the app, Caddy and a persistent app-state
volume. Rebuild after page changes because the image contains copies of the files.
Stop with **Ctrl+C**, then `docker compose down`.

## Deploy the static demo to Vercel

Import **`ToniGift/sentinelOT-platform`** and use:

| Setting | Value |
|---|---|
| Framework Preset | **Other** |
| Root Directory | **`site`** |
| Build Command | Enable Override and leave empty |
| Output Directory | **`.`** |
| Environment Variables | None |

The plant, simulated attacks, firewall controls, recorded alerts and What-if
sandbox work on static hosting. Live AI triage and fresh AlarmOps calculations
need a backend; the static Limits view uses clearly labeled recorded results.
See [Vercel's static build configuration](https://vercel.com/docs/builds/configure-a-build).

After changing the plant page or its recorded data, rebuild before committing:

```powershell
.venv\Scripts\python scripts/build_recorded_alerts.py
.venv\Scripts\python scripts/build_site.py
```

`static/sentinelot.html` is the editable source. `site/index.html` must remain an
exact copy; the tests check this. Public incident references live in
`data/public_alerts.json`.

## Tests and screenshots

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt -r alarmops/requirements-dev.txt
.venv\Scripts\python -m pytest

Push-Location alarmops
..\.venv\Scripts\python -m pytest
Pop-Location
```

Tests cover API behavior, triage with stubbed model calls, alarm-limit replay,
recorded alert data, Reset and selection behavior, process simulations, firewall
reachability and light/dark color contrast. Browser tests use Playwright with an
installed Microsoft Edge or Chrome. Missing browser dependencies produce explicit
skips. Tests do not call the external model or search APIs.

To refresh the application pictures in this README:

```powershell
.venv\Scripts\python scripts/capture_readme.py
```

Recorded evaluation files are in [`results/`](results/). Their inputs are synthetic;
they do not establish detection performance on real industrial networks. See
[Evaluation](docs/EVALUATION.md) for the methodology and limitations.

## Repository guide

```text
sentinelOT-platform/
├── triage/       FastAPI service, AI agents, validation and optional lab adapters
├── static/       Editable plant page and backend triage interface
├── site/         Standalone static showcase for Vercel or another static host
├── alarmops/     Bundled AlarmOps library and original dataset
├── plant/        Shared generated plant dataset, alarm rules and gate configuration
├── data/         Asset inventory, ATT&CK catalogue and public incident references
├── results/      Recorded synthetic triage evaluations
├── tests/        Platform, browser, data and simulation checks
├── scripts/      Recorded-data, static-site, screenshot and manual builders
└── docs/         Detailed documentation and images
```

## Scope and further reading

SentinelOT is a prototype for learning, demonstration and experimentation. Its
live plant is simulated, its recorded scenario inputs are synthetic, and its
alarm-limit dataset is generated. The optional lab adapters are implemented and
unit tested, but have not been validated against a live lab. A real deployment
would require site-specific inventories, access controls, validation and operating
procedures. Backend triage sends alert content to external model/search services.

- [How it works](docs/HOW_IT_WORKS.md)
- [Plant model](docs/TEST_PLANT.md)
- [Local setup](docs/RUN_IT.md)
- [Lab adapters](docs/LABSHOCK.md)
- [Full manual — read online](docs/MANUAL.md)
- [User manual — download Word](https://github.com/ToniGift/sentinelOT-platform/raw/refs/heads/main/docs/SentinelOT-User-Manual.docx)
- [Evaluation](docs/EVALUATION.md)

## Credits and license

Built by **Anthony Afonughe**, an OT/ICS security engineer.

The project combines [SentinelOT](https://github.com/ToniGift/sentinelOT) and
[AlarmOps](https://github.com/ToniGift/AlarmOps). It uses MITRE ATT&CK for ICS,
three.js, FastAPI, Nebius-hosted models and Tavily. MITRE does not endorse this
project.

Released under the [MIT license](LICENSE). See [NOTICE.md](NOTICE.md) for attribution
and third-party terms.
