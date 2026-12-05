"""The Recorded tab exposes actual scenario fields, with no invented log entries."""
import json
import re
from pathlib import Path

from scenarios import SCENARIOS
from scenarios_heldout import SCENARIOS as HELDOUT
from scenarios_heldout2 import SCENARIOS as HELDOUT2

ALL_SCENARIOS = {**SCENARIOS, **HELDOUT, **HELDOUT2}

PAGE = Path(__file__).resolve().parents[1] / "static" / "sentinelot.html"
IDS = ["s01", "s03", "s08", "s04", "s05", "s02", "s10", "s09", "s06", "h02", "x03", "x09"]


def test_original_alerts_match_the_scenario_dataset_and_recorded_order():
    html = PAGE.read_text(encoding="utf-8")
    block = re.search(r"var REC_ALERTS=(.*?);\n/\* END ORIGINAL ALERTS", html, re.DOTALL)
    assert block, "Run scripts/build_recorded_alerts.py"
    alerts = json.loads(block[1])
    assert list(alerts) == IDS
    assert alerts == {sid: ALL_SCENARIOS[sid].model_dump() for sid in IDS}
    recorded = html.split("var RECS=[", 1)[1].split("\n];", 1)[0]
    assert re.findall(r'\{id:"([shx]\d+)"', recorded) == IDS
    assert all(alert["source"] == "synthetic" for alert in alerts.values())


def test_original_alert_builder_is_repeatable():
    import runpy
    before = PAGE.read_bytes()
    builder = runpy.run_path(str(PAGE.parents[1] / "scripts" / "build_recorded_alerts.py"))
    builder["build"]()
    assert PAGE.read_bytes() == before


def test_public_alert_preserves_source_and_has_no_invented_telemetry():
    html = PAGE.read_text(encoding="utf-8")
    block = re.search(r"var PUBLIC_ALERTS=(.*?);\n/\* END PUBLIC ALERTS", html, re.DOTALL)
    public = json.loads(block[1])
    assert public == json.loads((PAGE.parents[1] / "data" / "public_alerts.json").read_text(encoding="utf-8"))
    assert len(public) == 1
    alert = public[0]
    assert alert["kind"] == "public" and alert["published"] == "2023-11-28"
    assert alert["sources"][0]["url"].startswith("https://www.cisa.gov/")
    assert alert["sources"][1]["url"].startswith("https://content.govdelivery.com/accounts/USDHSCISA/")
    assert not {"src_ip", "dst_ip", "v", "p", "trace", "raw"} & alert.keys()


def test_added_p1_escalation_is_supported_by_saved_evaluation():
    import csv
    with (PAGE.parents[1] / "results" / "eval_dev_20261006_204603.csv").open(newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["scenario"] == "s04"]
    assert rows and all(row["verdict"] == "escalate" and row["priority"] == "P1" for row in rows)


def test_three_added_blue_scenarios_are_supported_by_saved_evaluations():
    import csv
    sources = {"h02": "eval_heldout_20261006_182423.csv",
               "x03": "eval_heldout2_20261006_203043.csv",
               "x09": "eval_heldout2_20261006_203043.csv"}
    for sid, filename in sources.items():
        with (PAGE.parents[1] / "results" / filename).open(newline="", encoding="utf-8") as handle:
            rows = [row for row in csv.DictReader(handle) if row["scenario"] == sid]
        assert rows and all(row["verdict"] == "likely_benign" and row["priority"] == "P4" for row in rows)
