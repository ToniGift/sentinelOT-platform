"""Embed the original synthetic scenario inputs used by the Recorded tab.

Run this after changing a displayed scenario, then scripts/build_site.py.
Only scenario fields are embedded; no API keys or .env values are read here.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "triage"))
from scenarios import SCENARIOS  # noqa: E402
from scenarios_heldout import SCENARIOS as HELDOUT  # noqa: E402
from scenarios_heldout2 import SCENARIOS as HELDOUT2  # noqa: E402

ALL_SCENARIOS = {**SCENARIOS, **HELDOUT, **HELDOUT2}

PAGE = ROOT / "static" / "sentinelot.html"
IDS = ("s01", "s03", "s08", "s04", "s05", "s02", "s10", "s09", "s06", "h02", "x03", "x09")


def build():
    alerts = {sid: ALL_SCENARIOS[sid].model_dump() for sid in IDS}
    payload = json.dumps(alerts, ensure_ascii=False, indent=2).replace("</", "<\\/")
    page = PAGE.read_text(encoding="utf-8")
    pattern = r"(/\* BEGIN ORIGINAL ALERTS \*/\n).*?(\n/\* END ORIGINAL ALERTS \*/)"
    page, count = re.subn(pattern, lambda match: match[1] + "var REC_ALERTS=" + payload + ";" + match[2],
                          page, flags=re.DOTALL)
    if count != 1:
        raise ValueError("Expected exactly one original-alerts block")
    public = json.loads((ROOT / "data" / "public_alerts.json").read_text(encoding="utf-8"))
    payload = json.dumps(public, ensure_ascii=False, indent=2).replace("</", "<\\/")
    pattern = r"(/\* BEGIN PUBLIC ALERTS \*/\n).*?(\n/\* END PUBLIC ALERTS \*/)"
    page, count = re.subn(pattern, lambda match: match[1] + "var PUBLIC_ALERTS=" + payload + ";" + match[2],
                          page, flags=re.DOTALL)
    if count != 1:
        raise ValueError("Expected exactly one public-alerts block")
    PAGE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
    print("Updated original Recorded alerts in static/sentinelot.html")
