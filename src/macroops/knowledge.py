"""Small, reviewed retrieval corpus with repository-relative citations."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Passage:
    title: str
    path: str
    anchor: str
    terms: str
    text: str

    @property
    def link(self) -> str:
        return f"{self.path}#{self.anchor}" if self.anchor else self.path


# Keep each brief traceable to its source. The historical project plan is not
# indexed wholesale because it contains superseded status and proposed work.
PASSAGES = (
    Passage("SLA cohort and breach rate", "docs/04_stage2_checkpoint.md", "automated-verification",
            "sla breach denominator rate delivered late orders cancelled canceled failed on time cohort",
            "The provisional SLA breach rate divides supplied breaches in the delivered cohort by all delivered orders. Cancelled and failed orders are excluded."),
    Passage("Delivery timestamps and delay", "docs/data/curated_data_dictionary.md", "1-orders_curatedcsv",
            "delay delivery timestamp actual promised minutes completion formula",
            "Timestamp-derived delay is order actual delivery time minus promised time. The supplied delay field is preserved separately."),
    Passage("Historical SLA near misses", "docs/04_stage2_checkpoint.md", "automated-verification",
            "sla near miss misses risk window threshold active prospective",
            "A historical near miss is an unbreached Delivered_On_Time order completed 0 through 60 minutes before the promise, inclusive. The window is provisional. The snapshot supports historical analysis."),
    Passage("Inventory variance and stockouts", "docs/data/curated_data_dictionary.md", "2-inventory_curatedcsv",
            "inventory variance accuracy stockout stockouts physical system stock",
            "Stock variance is physical stock minus system stock. Stockouts agree with zero physical stock. The inventory snapshot time is unknown."),
    Passage("Inventory discrepancy threshold", "configs/exceptions.yaml", "",
            "inventory discrepancy discrepancies threshold units exception",
            "The provisional inventory discrepancy rule flags absolute stock variance strictly greater than 10 units."),
    Passage("Picking and missing items", "docs/data/curated_data_dictionary.md", "3-picking_curatedcsv",
            "picking picker missing items fulfillment item",
            "A picking row flags missing items when items_missing is greater than zero. Picked plus missing items reconcile to the order item count."),
    Passage("Operational record coverage", "docs/04_stage2_checkpoint.md", "remaining-limitations",
            "coverage picking delivery linked assignment timeline limitation limitations snapshot",
            "Only 25,000 orders have both picking and delivery records. Completion timestamp authority and picking and assignment sequencing remain open."),
    Passage("SOP approval and escalation", "docs/02_project_readiness.md", "5-unresolved-business-rules",
            "sop policy procedure escalation escalate approved approval",
            "An approved SOP is unavailable. Business rules for escalation paths, severities and resolution states remain unresolved."),
)

POLICY = PASSAGES[-1]
DISCREPANCY = PASSAGES[4]


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def retrieve(question: str) -> list[Passage]:
    """Rank a bounded corpus by topic overlap, requiring specific evidence."""
    terms = tokens(question)
    matches = [(len(terms & tokens(p.terms)), p) for p in PASSAGES]
    ranked = sorted(matches, key=lambda match: match[0], reverse=True)
    if ranked[0][0] < 2:
        return []
    return [p for score, p in ranked if score >= max(2, ranked[0][0] - 1)][:2]
