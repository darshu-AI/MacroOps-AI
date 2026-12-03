import sys
from pathlib import Path

sys.path.insert(0, "src")

from macroops.data.loader import load_curated_frames
from macroops.kpi.calculator import dashboard_kpis
from macroops.kpi.reconcile import reconcile_pandas_vs_sqlite
from macroops.sla.monitor import sla_summary, filter_sla_orders
from macroops.exceptions.detector import detect_exceptions, exception_summary
from macroops.exceptions.rules import load_exception_rules
import sqlite3
import json

frames = load_curated_frames()
print("FRAMES", {k: len(v) for k, v in frames.items()})
kpis = dashboard_kpis(frames)
print("VOL", json.dumps(kpis["order_volume"]))
print("DLV", json.dumps(kpis["delivery_performance"]))
print("PICK", json.dumps(kpis["picking"]))
print("INV", json.dumps(kpis["inventory"]))
print("TL", json.dumps(kpis["operational_timeline"]))
p = Path("reports/data/analytics.sqlite")
uri = p.resolve().as_uri() + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
rec = reconcile_pandas_vs_sqlite(frames, con)
print("RECONCILED", rec["reconciled"])
for g, d in rec["checks"].items():
    print(g, d["all_pass"])
rules = load_exception_rules()
excs = detect_exceptions(frames, rules)
print("EXC_COUNT", len(excs))
print("EXC_SUMMARY", json.dumps(exception_summary(excs)))
s = sla_summary(frames["orders"])
print("SLA", s["sla_breached_count"], s["sla_breach_rate"])
f = filter_sla_orders(frames["orders"], stores=["ST009"], statuses=["Delivered_Late"])
print("FILTERED", len(f))
