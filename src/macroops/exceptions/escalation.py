"""Exception severity ordering and escalation rules.

Severity ranks are configuration-driven (configs/exceptions.yaml). Escalation
decisions are deterministic: critical and high severity exceptions are
escalated by default. No external systems are notified.
"""

from __future__ import annotations

from typing import Any

SEVERITY_RANK = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1}
DEFAULT_SEVERITY_ORDER = ["critical", "high", "medium", "low", "info"]
ESCALATED_SEVERITIES = {"critical", "high"}


def load_severity_order(config: dict[str, Any] | None = None) -> list[str]:
    if config:
        order = config.get("severity_order")
        if isinstance(order, list) and order:
            return [str(item) for item in order]
    return list(DEFAULT_SEVERITY_ORDER)


def severity_rank(severity: str, order: list[str] | None = None) -> int:
    order = order or DEFAULT_SEVERITY_ORDER
    rank_map = {name: idx for idx, name in enumerate(order)}
    return rank_map.get(severity, 0)


def is_escalated(severity: str) -> bool:
    return severity in ESCALATED_SEVERITIES


def escalate_record(record: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of the record with an escalation flag."""
    updated = dict(record)
    updated["escalated"] = is_escalated(updated.get("severity", ""))
    updated["priority_rank"] = severity_rank(updated.get("severity", ""))
    return updated
