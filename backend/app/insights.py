"""Serves the chart data that scripts/build_insights.py prepared."""
import json
from pathlib import Path

INSIGHTS = json.loads((Path(__file__).resolve().parents[1] / "data/insights.json").read_text(encoding="utf-8"))
