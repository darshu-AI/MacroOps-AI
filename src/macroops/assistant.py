"""Grounded answers and bounded, read-only operational question routing."""

import re
from dataclasses import dataclass
from datetime import date
from typing import Callable

from macroops.exceptions.detector import detect_exceptions, exception_summary
from macroops.knowledge import DISCREPANCY, POLICY, PASSAGES, Passage, retrieve, tokens
from macroops.llm import complete
from macroops.sla.monitor import filter_sla_orders, sla_summary


@dataclass(frozen=True)
class Answer:
    mode: str
    text: str
    sources: dict[str, tuple[str, str]]


def detected_counts(frames, rules_config=None):
    return exception_summary(detect_exceptions(frames, rules_config))


def operational_evidence(question, frames, kpis, read_exceptions):
    """Return evidence and a suggested investigation for supported queries."""
    words = tokens(question)
    stores = sorted(set(re.findall(r"\bST\d{3}\b", question.upper())))
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", question)
    remaining = re.sub(r"\b(?:ST\d{3}|\d{4}-\d{2}-\d{2})\b", "", question, flags=re.I)
    if re.search(r"\d", remaining) or words & {
        "yesterday", "tomorrow", "today", "week", "month", "region", "warehouse",
        "ranking", "rank", "highest", "lowest", "worst", "best", "top", "current",
        "live", "open", "resolved", "dismissed", "escalated", "compare", "january",
        "february", "march", "april", "may", "june", "july", "august", "september",
        "october", "november", "december", "each", "every", "trend", "per", "between",
    } - ({"between"} if len(dates) == 2 else set()):
        return None
    if ("store" in words and not stores) or "stores" in words:
        return None
    if words & {"why", "driver", "drivers", "revenue", "customer", "customers", "which",
                "correlation", "percentile", "median", "minimum", "maximum", "financial"}:
        return None
    scoped = bool(stores or dates)
    if words & {"near", "exceptions", "exception"} and not (words & {"denominator", "cohort"}):
        if scoped:
            return None
        counts = read_exceptions()
        if "near" in words:
            fact = f"The detector found {counts['by_rule'].get('sla_near_miss', 0):,} historical SLA near misses."
            return fact, "Review the near-miss cases in Exception Management.", PASSAGES[2], "Exception detector"
        fact = f"The detector found {counts['total']:,} cases. Counts by rule: " + ", ".join(
            f"{rule} {count:,}" for rule, count in counts["by_rule"].items()
        ) + "."
        return fact, "Review higher-severity cases in Exception Management.", PASSAGES[2], "Exception detector"
    if words & {"inventory", "stockout", "stockouts", "discrepancies", "discrepancy"}:
        if scoped:
            return None
        inv = kpis["inventory"]
        fact = (f"The snapshot contains {inv['stockout_rows']:,} stockout rows and "
                f"{inv['discrepancy_rows']:,} inventory discrepancy rows above "
                f"{inv['discrepancy_threshold_units']:g} units of absolute variance.")
        return fact, "Compare physical and system counts on flagged rows.", DISCREPANCY, "Inventory KPIs"
    if words & {"picking", "missing"} and not words & {"sla", "late", "breach"}:
        if scoped:
            return None
        pick = kpis["picking"]
        fact = (f"Of {pick['picking_records']:,} picking records, "
                f"{pick['orders_with_missing_items']:,} report missing items.")
        return fact, "Review the flagged picking records and confirm order-level coverage.", PASSAGES[5], "Picking KPIs"
    if not words & {"sla", "late", "breach", "breaches", "orders", "delivered", "delay"}:
        return None
    orders = frames["orders"]
    if len(stores) > 1 or any(store not in set(orders["store_id"]) for store in stores):
        return None
    if dates:
        try:
            parsed = [date.fromisoformat(d) for d in dates]
        except ValueError:
            return None
        if len(parsed) != 2 or parsed[0] > parsed[1] or parsed[1].year >= 2262:
            return None
    scope = (f" for {stores[0]}" if stores else "") + (f" from {dates[0]} through {dates[1]}" if dates else "")
    if scoped:
        orders = filter_sla_orders(orders, stores=stores or None,
                                   from_order_time=dates[0] if dates else None,
                                   to_order_time=dates[1] if dates else None)
    result = sla_summary(orders)
    if "delay" in words:
        if scoped:
            return None
        delay = kpis["delivery_performance"]["avg_timestamp_delay_minutes"]
        return (f"Mean timestamp-derived delivery delay was {delay:g} minutes.",
                "Compare the provided and timestamp-derived delay fields in SLA Monitoring.",
                PASSAGES[1], "Delivery performance KPIs")
    statuses = [status for status, match in (
        ("Delivered_Late", "late" in words),
        ("Delivered_On_Time", "on time" in question.lower()),
        ("Cancelled", bool(words & {"cancelled", "canceled"})),
        ("Failed", "failed" in words),
    ) if match]
    if statuses and not words & {"rate", "percentage", "percent", "breach", "breaches"}:
        counts = result["breach_rate_by_status"]
        fact = "\n".join(f"Found {counts.get(status, {}).get('total', 0):,} {status} orders{scope} in the synthetic snapshot."
                         for status in statuses)
    elif statuses:
        return None
    else:
        rate = result["sla_breach_rate"]
        formatted = f"{rate:.2%}" if rate is not None else "unavailable without delivered orders"
        fact = (f"The snapshot{scope} contains {result['total_orders']:,} orders, "
                f"{result['delivered_cohort_size']:,} delivered and "
                f"{result['sla_breached_count']:,} delivered breaches. The delivered breach rate is {formatted}.")
    return fact, "Review promised and actual times for the matching orders.", PASSAGES[0], "Order SLA Monitoring calculations"


def answer(question: str, *, frames=None, kpis=None,
           read_exceptions: Callable | None = None, backend: Callable = complete) -> Answer:
    question = question.strip()
    words = tokens(question)
    refusal = Answer("Unsupported question",
                     "Available evidence cannot answer this question. Ask about a documented KPI, rule, or supported snapshot count.", {})
    if not question or len(question) > 500 or words & {
        "password", "credential", "ignore", "override", "predict", "forecast", "cause", "caused",
        "delete", "update", "dismiss", "resolve", "reopen", "sql", "dump",
    }:
        return refusal
    if words & {"sop", "procedure", "policy", "escalation", "escalate", "mandatory"}:
        related = [DISCREPANCY] if words & {"discrepancy", "discrepancies"} else []
        passages = [POLICY, *related]
        sources = {f"S{i}": (p.title, p.link) for i, p in enumerate(passages, 1)}
        return Answer("Unsupported procedure",
                      "\n\n".join(f"{p.text} [S{i}]" for i, p in enumerate(passages, 1)), sources)

    definition = bool(words & {"define", "definition", "formula", "denominator", "meaning", "calculated"})
    definition |= bool(re.search(r"\b(what is (a|an)|how (is|are) .* (defined|calculated))\b", question.lower()))
    tool_result = None
    if frames is not None and not definition:
        tool_result = operational_evidence(question, frames, kpis,
                                           read_exceptions or (lambda: detected_counts(frames)))
        if tool_result is None:
            return refusal
    if (frames is None or definition) and (
        re.search(r"\bST\d+\b|\b\d{4}-\d{2}-\d{2}\b", question, re.I)
        or words & {"count", "current", "today", "live", "revenue", "median", "forecast"}
        or "how many" in question.lower()
    ):
        return refusal
    if tool_result:
        fact, recommendation, passage, label = tool_result
        evidence = {"D1": fact, "S1": passage.text}
        sources = {"D1": (label, ""), "S1": (passage.title, passage.link)}
        suffix = f"\n\nSuggested check [D1]: {recommendation}"
    else:
        passages: list[Passage] = retrieve(question)
        if not passages:
            return refusal
        evidence = {f"S{i}": item.text for i, item in enumerate(passages, 1)}
        sources = {f"S{i}": (item.title, item.link) for i, item in enumerate(passages, 1)}
        suffix = ""
    completion = backend(question, evidence)
    if completion:
        model, payload = completion
        if isinstance(payload, dict) and "sources" in payload:
            ids = payload["sources"]
            if isinstance(ids, list) and all(
                isinstance(i, str) and i in evidence for i in ids
            ):
                ids = list(dict.fromkeys(ids))
                if not ids:
                    return refusal
                if not tool_result or {"D1", "S1"} <= set(ids):
                    return Answer(
                        f"LLM-generated extractive answer ({model})",
                        "\n\n".join(
                            f"{evidence[i]} [{i}]" for i in ids
                        ) + suffix,
                        {i: sources[i] for i in ids}
                    )
        extracts = payload.get("extracts") if isinstance(payload, dict) else None
        if extracts == []:
            return refusal
        if isinstance(extracts, list) and 1 <= len(extracts) <= 3:
            selected = {}
            for item in extracts:
                if not isinstance(item, dict):
                    break
                source, quote = item.get("source"), item.get("text")
                if (not isinstance(source, str) or not isinstance(quote, str) or source not in evidence
                        or quote not in [evidence[source], *re.split(r"(?<=\.)\s+", evidence[source])]):
                    break
                selected.setdefault(source, []).append(quote)
            else:
                if not tool_result or {"D1", "S1"} <= selected.keys():
                    return Answer(f"LLM-generated extractive answer ({model})",
                                  "\n\n".join(f"{' '.join(quotes)} [{key}]" for key, quotes in selected.items()) + suffix,
                                  {key: sources[key] for key in selected})
    return Answer("Non-LLM fallback",
                  "\n\n".join(f"{value} [{key}]" for key, value in evidence.items()) + suffix, sources)
