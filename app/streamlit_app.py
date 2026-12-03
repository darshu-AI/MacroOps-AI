"""Streamlit interface for the MacroOps AI historical operations workspace."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
import sys

if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from macroops.data.loader import load_curated_frames  # noqa: E402
from macroops.assistant import answer, detected_counts  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402
from macroops.kpi.calculator import dashboard_kpis  # noqa: E402
from macroops.kpi.reconcile import reconcile_pandas_vs_sqlite  # noqa: E402
from macroops.sla.monitor import sla_summary, filter_sla_orders  # noqa: E402
from macroops.exceptions.detector import detect_exceptions, exception_summary  # noqa: E402
from macroops.exceptions.rules import load_exception_rules  # noqa: E402
from macroops.exceptions.resolution_log import (  # noqa: E402
    upsert_exceptions,
    update_status,
    resolution_statuses,
    get_exception,
)

PATHS = ProjectPaths.from_config()
APP_SECTIONS = {
    "Workspace": (
        "Overview", "Operations Command Center", "Order & SLA Intelligence",
        "Exception Resolution",
    ),
    "AI Intelligence": ("AI Knowledge Assistant", "AI Operations Copilot"),
}
SNAPSHOT = "September 2026 historical snapshot"
SEVERITY_COLORS = {"critical": "red", "high": "orange", "medium": "violet", "low": "blue", "info": "gray"}
STATUS_COLORS = {"OPEN": "orange", "ESCALATED": "red", "RESOLVED": "green", "DISMISSED": "gray"}


def _page_header(title: str, subtitle: str) -> None:
    with st.container(key="page-header"):
        st.title(title)
        st.caption(subtitle)


def _render_home(kpis: dict) -> None:
    _page_header("Overview", "Intelligent Fulfillment & Last-Mile Operations")
    volume = kpis["order_volume"]
    delivery = kpis["delivery_performance"]
    columns = st.columns(4)
    columns[0].metric("Total orders", f"{volume['total_orders']:,}")
    columns[1].metric("Delivered orders", f"{volume['delivered_cohort_size']:,}")
    columns[2].metric("Delivered SLA breach rate", f"{delivery['sla_breach_rate']:.2%}")
    columns[3].metric("On-time delivery", f"{delivery['sla_on_time_rate']:.2%}")

    left, right = st.columns(2)
    with left.container(border=True):
        st.subheader("Dataset coverage")
        st.metric("Orders with picking and delivery", f"{volume['orders_with_both_picking_and_delivery']:,}")
        st.caption(f"{volume['orders_order_only']:,} orders have order records only.")
    with right.container(border=True):
        st.subheader("SLA reporting scope")
        st.metric("Cancelled or failed orders", f"{volume['exception_cohort_size']:,}")
        st.caption("The delivered SLA denominator excludes these orders pending approval of their SLA treatment.")

    with st.expander("Data lineage and open business rules"):
        st.write("All records are synthetic. Inventory snapshot timing, delivery timestamp authority, "
                 "pick and assignment sequencing, and exception thresholds remain provisional or unresolved.")
        st.text("Raw checksum manifest · docs/data/raw_manifest.sha256")
        st.text("Curated lineage · reports/stage1/transform_log.json")
        st.text("Business-rule register · docs/02_project_readiness.md")
        st.text("Curated files · Datasets/processed/  |  Analytics · reports/data/analytics.sqlite")


EXCEPTION_SEVERITY_ORDER = ["critical", "high", "medium", "low", "info"]
RESOLUTION_STATUSES = ["OPEN", "ESCALATED", "RESOLVED", "DISMISSED"]
SLA_COLUMNS = [
    "order_id",
    "store_id",
    "status",
    "sla_breached",
    "order_time",
    "promised_time",
    "actual_delivery_time",
    "timestamp_delay_minutes",
    "delivery_delay_minutes",
    "sla_cohort",
    "ops_record_coverage",
]
EXCEPTION_COLUMNS = [
    "exception_id",
    "rule",
    "severity",
    "entity_type",
    "entity_id",
    "order_id",
    "store_id",
    "status",
    "detail",
    "detected_at",
]


def _horizontal_bars(data, category, value, axis_title, height, colors=None, accent="#00D4AA"):
    encoding = {
        "y": {
            "field": category, "type": "nominal", "sort": None, "title": None,
            "axis": {"labelLimit": 270, "labelFontSize": 12, "labelColor": "#E6EDF3",
                     "labelOverlap": False, "ticks": False, "domain": False},
        },
        "x": {"field": value, "type": "quantitative", "title": axis_title,
              "axis": {"tickCount": 5, "gridColor": "#243047",
                       "labelColor": "#8FA0BA", "titleColor": "#E6EDF3"}},
        "tooltip": [{"field": category, "type": "nominal"},
                    {"field": value, "type": "quantitative", "title": axis_title, "format": ",.4~f"}],
    }
    if colors:
        encoding["color"] = {"field": category, "type": "nominal", "legend": None,
                             "scale": {"domain": list(colors), "range": list(colors.values())}}
    st.vega_lite_chart(data, {
        "height": height,
        "mark": {"type": "bar", "color": accent, "size": 12, "cornerRadiusEnd": 3},
        "encoding": encoding,
        "config": {"view": {"stroke": None}},
    }, width="stretch")


@st.cache_data(show_spinner=False)
def _load_frames() -> dict[str, pd.DataFrame]:
    return load_curated_frames(PATHS)


@st.cache_data(show_spinner=False)
def _compute_kpis(orders, inventory, picking, delivery) -> dict:
    return dashboard_kpis(
        {
            "orders": orders,
            "inventory": inventory,
            "picking": picking,
            "delivery": delivery,
        }
    )
def _render_dashboard(frames: dict[str, pd.DataFrame], kpis: dict) -> None:
    _page_header("Operations Command Center",
                 "Delivered orders form the SLA denominator. Cancelled and failed orders are tracked separately.")

    vol = kpis["order_volume"]
    dlv = kpis["delivery_performance"]
    pick = kpis["picking"]
    inv = kpis["inventory"]
    tl = kpis["operational_timeline"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total orders", f"{vol['total_orders']:,}")
    c2.metric("Delivered orders", f"{vol['delivered_cohort_size']:,}")
    c3.metric("Exception cohort", f"{vol['exception_cohort_size']:,}")
    c4.metric("SLA breach rate", f"{dlv['sla_breach_rate']:.2%}")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Avg delay (min)", f"{dlv['avg_timestamp_delay_minutes']}")
    c6.metric("Picking records", f"{pick['picking_records']:,}")
    c7.metric("Missing-item orders", f"{pick['orders_with_missing_items']:,}")
    c8.metric("Inventory discrepancies", f"{inv['discrepancy_rows']:,}", help="Rows with a stock discrepancy above 10 units.")

    status_df = pd.DataFrame(
        [{"status": k, "orders": v} for k, v in sorted(vol["orders_by_status"].items())]
    )
    volume_col, delay_col = st.columns(2)
    with volume_col.container(border=True):
        st.subheader("Orders by status")
        status_df["Status"] = status_df["status"].str.replace("_", " ")
        _horizontal_bars(status_df, "Status", "orders", "Orders", 172)
    with delay_col.container(border=True):
        st.subheader("Delivery vs promise")
        delay_df = pd.DataFrame({
            "Measure": ["Minimum", "Average", "Maximum"],
            "Minutes": [dlv["min_timestamp_delay_minutes"], dlv["avg_timestamp_delay_minutes"],
                        dlv["max_timestamp_delay_minutes"]],
        })
        _horizontal_bars(delay_df, "Measure", "Minutes", "Delay in minutes · delivered orders", 172)

    picking_col, inventory_col = st.columns(2)
    with picking_col.container(border=True):
        st.subheader("Picking performance")
        st.metric("Average pick duration", f"{pick['avg_pick_duration_minutes']:.2f} min")
        st.caption(f"{pick['orders_with_missing_items']:,} orders with missing items across "
                   f"{pick['picking_records']:,} picking records.")
    with inventory_col.container(border=True):
        st.subheader("Inventory accuracy")
        st.metric("Mean reported accuracy", f"{inv['mean_inventory_accuracy_pct']:.2f}%")
        st.caption(f"{inv['stockout_rows']:,} stockout rows · "
                   f"{inv['discrepancy_rows']:,} discrepancies above the provisional threshold.")

    with st.expander("Picking, inventory and timeline details"):
        pcol, icol = st.columns(2)
        pcol.markdown("**Picking**")
        pcol.json(pick)
        icol.markdown("**Inventory**")
        icol.json(inv)
        st.markdown("**Operational timeline flags**")
        st.json(tl)

    with st.expander("KPI reconciliation: pandas vs SQLite (dual calculation)"):
        import sqlite3

        uri = PATHS.analytics_db.resolve().as_uri() + "?mode=ro"
        with sqlite3.connect(uri, uri=True) as con:
            reconciliation = reconcile_pandas_vs_sqlite(frames, con)
        st.write("Reconciled:", bool(reconciliation.get("reconciled")))
        for group, detail in reconciliation.get("checks", {}).items():
            st.markdown(
                f"**{group}** — all checks pass: {bool(detail.get('all_pass'))}"
            )
            st.json(detail)


def _render_sla_monitoring(frames: dict[str, pd.DataFrame]) -> None:
    _page_header("Order & SLA Intelligence",
                 "Compare promised and actual delivery times for the historical snapshot.")

    orders = frames["orders"]
    summary = sla_summary(orders)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total orders", f"{summary['total_orders']:,}")
    c2.metric("Delivered cohort", f"{summary['delivered_cohort_size']:,}")
    c3.metric("Exception cohort (excluded)", f"{summary['exception_cohort_size']:,}")
    c4.metric("SLA breach rate (delivered)", f"{summary['sla_breach_rate']:.2%}")

    st.subheader("Breach rate by order status")
    by_status = summary["breach_rate_by_status"]
    status_rows = [
        {
            "status": k,
            "total": v["total"],
            "breached": v["breached"],
            "breach_rate_pct": None if v["breach_rate"] is None else 100 * v["breach_rate"],
        }
        for k, v in sorted(by_status.items())
    ]
    st.dataframe(
        pd.DataFrame(status_rows),
        width="stretch",
        hide_index=True,
        column_config={
            "status": st.column_config.TextColumn("Order status", width="medium"),
            "total": "Orders",
            "breached": "Labelled breached",
            "breach_rate_pct": st.column_config.NumberColumn("Breach rate (%)", format="%.2f"),
        },
    )

    with st.expander("SLA definitions and timestamp assumptions"):
        st.write("Delivered_Late and Delivered_On_Time form the SLA denominator. Cancelled and Failed "
                 "remain in the exception cohort pending B-01/B-02. Completion uses "
                 "`orders.actual_delivery_time`, which agrees with the supplied breach label on all "
                 f"{summary['total_orders']:,} orders. Timestamp authority remains open under B-03.")
        st.caption("A near miss describes a completed on-time order close to its promise. "
                   "The snapshot contains only terminal order statuses.")
    st.subheader("Filter orders")
    st.caption("Dates are inclusive. An empty Store or Status selection includes all values.")
    store_options = sorted(orders["store_id"].unique().tolist())
    status_options = sorted(orders["status"].unique().tolist())
    fcol1, fcol2, fcol3, fcol4 = st.columns(4)
    stores = fcol1.multiselect("Store", store_options, default=[])
    statuses = fcol2.multiselect("Status", status_options, default=[])
    cohort = fcol3.selectbox(
        "Cohort", ["All", "DELIVERED_STATUS_COHORT_PROVISIONAL", "EXCEPTION_COHORT_UNRESOLVED"], index=0
    )
    breached = fcol4.selectbox("SLA label", ["All", "Breached (1)", "Not breached (0)"], index=0)

    order_times = pd.to_datetime(orders["order_time"], errors="coerce")
    min_date = order_times.min().date()
    max_date = order_times.max().date()
    fcol5, fcol6 = st.columns(2)
    from_date = fcol5.date_input("From order date", value=min_date)
    to_date = fcol6.date_input("To order date", value=max_date)

    filtered = filter_sla_orders(
        orders,
        stores=stores or None,
        statuses=statuses or None,
        cohorts=[cohort] if cohort != "All" else None,
        breached_only=(None if breached == "All" else breached.startswith("Breached")),
        from_order_time=str(from_date),
        to_order_time=str(to_date),
    )

    st.markdown(
        f"**{len(filtered):,} orders match** (of {summary['total_orders']:,} total). "
        "Supplied `sla_breached` labels are preserved unchanged."
    )
    if filtered.empty:
        st.info("No orders match these filters. Change the store, status, cohort, SLA label or date range.")
    display = filtered[SLA_COLUMNS].copy()
    for column in ("sla_breached", "delivery_delay_minutes"):
        display[column] = pd.to_numeric(display[column], errors="raise")
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        height=350,
        row_height=34,
        column_config={
            "order_id": "Order ID", "store_id": "Store", "status": "Order status",
            "order_time": "Order time", "promised_time": "Promised time",
            "actual_delivery_time": "Actual delivery", "sla_cohort": "SLA cohort",
            "ops_record_coverage": "Operations coverage",
            "sla_breached": st.column_config.NumberColumn("Breach label", format="%d"),
            "timestamp_delay_minutes": st.column_config.NumberColumn("Timestamp delay (min)", format="%.2f"),
            "delivery_delay_minutes": st.column_config.NumberColumn("Supplied delay (min)", format="%.2f"),
        },
    )

    csv = display.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered SLA orders (CSV)",
        data=csv,
        file_name="sla_orders_filtered.csv",
        mime="text/csv",
    )

@st.cache_data(show_spinner="Checking exception rules...")
def _detected_register(_frames, rules_config):
    """Cache snapshot detections, including historical near misses, for this ruleset."""
    exceptions = detect_exceptions(_frames, rules_config)
    upsert_exceptions(PATHS.analytics_db, exceptions)
    return pd.DataFrame(exceptions, columns=EXCEPTION_COLUMNS), exception_summary(exceptions)


def _render_exception_management(frames: dict[str, pd.DataFrame]) -> None:
    _page_header("Exception Resolution", "Review detected cases and update their resolution records.")
    if "saved_resolution" in st.session_state:
        st.success(st.session_state.pop("saved_resolution"))
    st.caption("Review flagged records and track their resolution. Rule thresholds are provisional.")

    rules_config = load_exception_rules()
    db_path = PATHS.analytics_db
    if not db_path.is_file():
        st.warning("analytics.sqlite not found; resolution log is unavailable.")
        return
    ex_df, summary = _detected_register(frames, rules_config)
    ex_df["status"] = ex_df["exception_id"].map(resolution_statuses(db_path))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total exceptions", f"{summary['total']:,}")
    c2.metric("Critical", f"{summary['by_severity'].get('critical', 0):,}")
    c3.metric("High", f"{summary['by_severity'].get('high', 0):,}")
    c4.metric("Open", f"{ex_df['status'].eq('OPEN').sum():,}")

    rule_chart, severity_chart = st.columns(2)
    with severity_chart.container(border=True):
        st.subheader("Exceptions by severity")
        severity_df = pd.DataFrame([
            {"Severity": severity.title(), "Cases": summary["by_severity"].get(severity, 0)}
            for severity in EXCEPTION_SEVERITY_ORDER
        ])
        _horizontal_bars(severity_df, "Severity", "Cases", "Detected cases", 194,
                         {"Critical": "#FF5C5C", "High": "#FFB020", "Medium": "#A78BFA",
                          "Low": "#4C8DFF", "Info": "#8FA0BA"})
    with rule_chart.container(border=True):
        st.subheader("Exceptions by rule")
        if summary["by_rule"]:
            rule_df = pd.DataFrame(
                [{"rule": k, "count": v} for k, v in sorted(summary["by_rule"].items())]
            )
            rule_df["Rule"] = rule_df["rule"].str.replace("_", " ").str.capitalize().str.replace("Sla ", "SLA ")
            _horizontal_bars(rule_df, "Rule", "count", "Exceptions", 250)
        else:
            st.info("No exceptions detected with the current rule configuration.")

    with st.expander("Exception rules and resolution log"):
        st.write("SLA near misses describe completed on-time deliveries close to their promise. "
                 "The snapshot contains no active orders for a prospective risk assessment.")
        st.write("Thresholds come from `configs/exceptions.yaml` pending B-09. New detections "
                 "are inserted on first load. Existing records retain their saved status in "
                 "`stage2_exception_resolution_log` in SQLite.")
    st.subheader("Exception register")
    rule_col, severity_col, status_col = st.columns(3)
    rule_filter = rule_col.multiselect(
        "Filter by rule", sorted(ex_df["rule"].unique().tolist()), default=[]
    )
    severity_filter = severity_col.multiselect(
        "Filter by severity", EXCEPTION_SEVERITY_ORDER, default=[]
    )
    status_filter = status_col.multiselect(
        "Filter by status", RESOLUTION_STATUSES, default=[]
    )
    search = st.text_input("Search by exception, order, store or entity ID", max_chars=100).strip()
    filtered_ex = ex_df
    if search:
        needle = search.casefold()
        matches = ex_df["exception_id"].str.casefold().str.contains(needle, regex=False, na=False)
        for field in ("order_id", "store_id", "entity_id"):
            matches |= ex_df[field].str.casefold().str.contains(needle, regex=False, na=False)
        filtered_ex = ex_df[matches]
    if rule_filter:
        filtered_ex = filtered_ex[filtered_ex["rule"].isin(rule_filter)]
    if severity_filter:
        filtered_ex = filtered_ex[filtered_ex["severity"].isin(severity_filter)]
    if status_filter:
        filtered_ex = filtered_ex[filtered_ex["status"].isin(status_filter)]

    if filtered_ex.empty:
        st.info("No matching exceptions.")
        return
    page_size = 100
    pages = (len(filtered_ex) + page_size - 1) // page_size
    page = st.number_input("Register page", 1, pages, 1)
    visible = filtered_ex.iloc[(page - 1) * page_size : page * page_size]
    st.caption(f"{len(filtered_ex):,} matching exceptions · page {page} of {pages:,}")
    st.dataframe(
        visible,
        width="stretch",
        hide_index=True,
        height=350,
        row_height=34,
        column_config={
            "exception_id": st.column_config.TextColumn("Exception ID", width="large"),
            "rule": "Rule", "severity": "Severity", "entity_type": "Entity type",
            "entity_id": "Entity ID", "order_id": "Order ID", "store_id": "Store",
            "status": "Status", "detail": "Detail", "detected_at": "Detected at",
        },
    )

    st.subheader("Resolution actions")
    st.caption("Update an exception's resolution-log status. Escalated = critical/high severity.")
    action_col1, action_col2, action_col3 = st.columns([2, 2, 3])
    exception_ids = visible["exception_id"].tolist()
    selected_id = action_col1.selectbox("Exception ID", exception_ids)
    record = get_exception(db_path, selected_id) if db_path.is_file() else None
    if record:
        case = visible.loc[visible["exception_id"].eq(selected_id)].iloc[0]
        with st.container(border=True):
            st.write(f"**{case['rule'].replace('_', ' ').capitalize()}** · {record['entity_type']} / {record['entity_id']}")
            badge_left, badge_right = st.columns(2)
            badge_left.badge(f"{record['severity'].title()} severity", color=SEVERITY_COLORS.get(record["severity"], "gray"))
            badge_right.badge(record["status"].title(), color=STATUS_COLORS.get(record["status"], "gray"))
            st.write(case["detail"])
            st.caption("Critical and high severity cases are flagged for escalation review.")
        new_status = action_col2.selectbox(
            "New status", RESOLUTION_STATUSES, key=f"status-{selected_id}",
            index=RESOLUTION_STATUSES.index(record["status"]) if record["status"] in RESOLUTION_STATUSES else 0,
        )
        notes = action_col3.text_input("Resolution notes", value=record["notes"] or "", key=f"notes-{selected_id}")
        if st.button("Save status"):
            if update_status(db_path, selected_id, new_status, notes=notes):
                st.session_state["saved_resolution"] = f"Saved {selected_id} → {new_status}"
                st.rerun()
            st.error("Update failed")
    else:
        st.info("Select an exception to view and update its resolution-log record.")

@st.cache_data(show_spinner=False)
def _assistant_exception_counts(_frames, rules_config):
    return detected_counts(_frames, rules_config)


def _render_chat_turn(question, result, elapsed):
    with st.chat_message("user"):
        st.text(question)
    with st.chat_message("assistant"):
        st.caption(f"{result.mode} · {elapsed:.2f} s")
        for paragraph in result.text.split("\n\n"):
            if paragraph.endswith(" [D1]") and "D1" in result.sources:
                finding = paragraph.removesuffix(" [D1]").replace("|", "\\|")
                rows = "\n".join(f"| {line} |" for line in finding.splitlines())
                st.markdown(f"**[D1] {result.sources['D1'][0]}**\n\n| Operational result |\n| --- |\n{rows}")
            else:
                st.write(paragraph)
        if result.sources:
            with st.expander("Sources"):
                for key, (title, locator) in result.sources.items():
                    st.text(f"[{key}] {title}" + (f" · {locator}" if locator else " · curated snapshot"))


def _render_assistant(page, *, frames=None, kpis=None):
    copilot = frames is not None
    subtitle = ("Ask about verified counts and operational KPIs."
                if copilot else "Ask about documented KPI definitions and exception rules.")
    _page_header(page, subtitle)
    st.caption("Each question is answered independently. Dashboard filters apply only to their own pages. "
               "Include a supported store or date scope in a Copilot question.")
    history_key = f"history-{page}"
    history = st.session_state.setdefault(history_key, [])
    suggestions = (
        ("How many orders were late at ST009?", "How many historical SLA near misses?")
        if copilot else
        ("How is the SLA breach rate calculated?", "How is inventory stock variance defined?")
    )
    clear_col, first, second = st.columns([1, 3, 3], vertical_alignment="center")
    if clear_col.button("Clear chat", key=f"clear-{page}", disabled=not history):
        history.clear()
    suggested = None
    for column, question in zip((first, second), suggestions):
        if column.button(question, key=f"{page}-{question}", width="stretch"):
            suggested = question

    for message in history:
        _render_chat_turn(*message)
    typed = st.chat_input("Ask about the historical snapshot", key=f"ask-{page}", max_chars=500)
    prompt = (typed or suggested or "").strip()
    if prompt:
        with st.spinner("Checking available evidence..."):
            start = perf_counter()
            result = answer(
                prompt, frames=frames, kpis=kpis,
                read_exceptions=lambda: _assistant_exception_counts(frames, load_exception_rules()),
            )
            elapsed = perf_counter() - start
        history.append((prompt, result, elapsed))
        st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="MacroOps AI | Operations Intelligence",
        page_icon=":material/warehouse:",
        layout="wide",
    )
    st.html(Path(__file__).with_name("operations.css"))

    page = st.session_state.setdefault("workspace_page", "Overview")
    with st.sidebar:
        st.title("MacroOps AI")
        st.caption("Fulfillment & Last-Mile Operations")
        st.badge(SNAPSHOT, color="blue")
        for section, destinations in APP_SECTIONS.items():
            st.caption(section.upper())
            for destination in destinations:
                st.button(
                    destination, key=f"nav-{destination}", width="stretch",
                    type="primary" if destination == page else "secondary",
                    on_click=st.session_state.__setitem__, args=("workspace_page", destination),
                )
        st.warning("Synthetic demonstration data", icon=":material/warning:")
        with st.expander("Data context"):
            st.caption("Raw files are read-only and checksum-protected. Analytics use "
                       "curated records and provisional rules in configs/exceptions.yaml.")

    if page == "AI Knowledge Assistant":
        _render_assistant(page)
        return
    frames = _load_frames()
    if page == "Order & SLA Intelligence":
        _render_sla_monitoring(frames)
    elif page == "Exception Resolution":
        _render_exception_management(frames)
    else:
        kpis = _compute_kpis(
            frames["orders"], frames["inventory"], frames["picking"], frames["delivery"]
        )
        if page == "Overview":
            _render_home(kpis)
        elif page == "Operations Command Center":
            _render_dashboard(frames, kpis)
        elif page == "AI Operations Copilot":
            _render_assistant(page, frames=frames, kpis=kpis)


if __name__ == "__main__":
    main()
