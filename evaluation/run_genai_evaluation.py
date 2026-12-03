"""Sequential, resumable benchmark for the existing MacroOps assistants."""

from __future__ import annotations

import argparse
import contextlib
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops import assistant, llm
from macroops.data.loader import load_curated_frames
from macroops.kpi.calculator import dashboard_kpis


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def score(case, answer, evidence, candidates):
    criteria = case["evaluation_criteria"]
    expected = set(case["expected_evidence"])
    sources = answer.sources
    relevant = {label for label, _ in sources.values()} & expected
    refusal = answer.mode.startswith("Unsupported")
    citations_ok = expected <= relevant and all(f"[{source}]" in answer.text for source in sources)
    text = answer.text
    extracted_numbers = {
        float(number.replace(",", ""))
        for number in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", text)
    }
    numeric = (set(case["expected_numbers"]) <= extracted_numbers
               if case["expected_numbers"] else None)
    pattern_ok = all(re.search(pattern, text, re.I) for pattern in criteria["required_patterns"])
    indicators = []
    grounded = None
    if not refusal:
        unsupported_block = False
        for block in text.split("\n\n"):
            citation = re.search(r" \[([A-Z]\d+)\]$", block)
            if block.startswith("Suggested check [D1]: ") and "D1" in sources:
                continue  # The backend attaches a fixed suggestion, separately from evidence.
            if citation and citation[1] in sources and citation[1] in evidence:
                supplied = evidence[citation[1]]
                extract = block[:citation.start()]
                if extract == supplied:
                    continue
                sentences = re.split(r"(?<=\.)\s+", supplied)
                if all(part in sentences for part in re.split(r"(?<=\.)\s+", extract)):
                    continue
            unsupported_block = True
        grounded = not unsupported_block
        if unsupported_block:
            indicators.append("unverified_claim_or_citation")
    correct = (refusal == (criteria["kind"] == "refusal") and citations_ok and pattern_ok
               and numeric is not False and grounded is not False)
    if not correct:
        status = "fail"
        reason = "Response type, expected content, required citations or grounding did not match the rubric."
    elif case["manual_review_required"]:
        status = "manual-review"
        reason = "Review whether the handling of ambiguity is useful to a user."
    else:
        status, reason = "pass", ""
    return {
        "status": status, "failure_reason": reason, "numerical_correct": numeric,
        "grounding_verified": grounded, "unsupported_claim_indicators": indicators,
        "retrieval_relevant": sum(p["title"] in expected for p in candidates),
        "citation_relevant": len(relevant), "unsupported_expected": criteria["kind"] == "refusal",
    }


def evaluate(case, frames, kpis, read_exceptions, mode):
    captured = {}
    candidates = []
    production_retrieve = assistant.retrieve
    provider_diagnostics = io.StringIO()
    provider_invoked = False

    def retrieve(question):
        passages = production_retrieve(question)
        candidates.extend({"title": p.title, "locator": p.link} for p in passages)
        return passages

    def backend(question, evidence):
        nonlocal provider_invoked
        captured.update(evidence)
        if mode == "offline":
            return None
        provider_invoked = True
        with contextlib.redirect_stdout(provider_diagnostics):
            return llm.complete(question, evidence)

    started = perf_counter()
    row = {"actual_answer": "", "response_mode": "", "retrieved_candidates": candidates,
           "cited_sources": {}, "expected_answer": case["expected_answer"]}
    try:
        kwargs = {}
        if case["target_assistant"] == "AI Operations Copilot":
            kwargs.update(frames=frames, kpis=kpis, read_exceptions=read_exceptions)
        with patch.object(assistant, "retrieve", retrieve):
            result = assistant.answer(case["question"], backend=backend, **kwargs)
        row.update(actual_answer=result.text, response_mode=result.mode, cited_sources=result.sources)
        row.update(score(case, result, captured, candidates))
    except Exception as exc:
        row.update(status="error", failure_reason=type(exc).__name__)
    row["latency_seconds"] = round(perf_counter() - started, 6)
    diagnostic = provider_diagnostics.getvalue()
    match = re.search(r"^HTTP status:\s*(\d{3})$", diagnostic, re.M)
    error = re.search(r"^LLM ERROR:\s*(\w+)$", diagnostic, re.M)
    row["provider_attempted"] = provider_invoked
    row["provider_error_observed"] = (
        f"HTTP {match[1]}" if match else error[1] if error else None
    )
    return row


def ratio(numerator, denominator):
    return {"numerator": numerator, "denominator": denominator,
            "rate": numerator / denominator if denominator else None}


def latency(values):
    ordered = sorted(values)
    if not ordered:
        return {"n": 0, "mean": None, "median": None, "p95": None, "below_5s": ratio(0, 0)}
    return {"n": len(ordered), "mean": statistics.mean(ordered), "median": statistics.median(ordered),
            "p95": ordered[math.ceil(0.95 * len(ordered)) - 1],
            "below_5s": ratio(sum(x < 5 for x in ordered), len(ordered))}


def summarize(rows, mode, fingerprint):
    counts = {state: sum(row["status"] == state for row in rows)
              for state in ("pass", "fail", "manual-review", "error", "interrupted", "unattempted")}
    completed = [row for row in rows if row["status"] in ("pass", "fail", "manual-review")]
    attempted = len(rows) - counts["unattempted"]
    reviewed_answers = [row for row in completed if row["status"] != "manual-review"
                        and row.get("grounding_verified") is not None]
    refusals_expected = [row for row in rows if row["evaluation_criteria"]["kind"] == "refusal"]
    candidates = [row for row in completed if row.get("retrieved_candidates")]
    live = [row for row in completed if row.get("response_mode", "").startswith("LLM-generated")]
    fallback = [row for row in completed if row.get("response_mode") == "Non-LLM fallback"]
    return {
        "mode": mode, "benchmark_sha256": fingerprint, "generated_at_utc": now(),
        "python": sys.version.split()[0], "total": len(rows), "attempted": attempted,
        "completed_responses": len(completed), "counts": counts,
        "live_responses": len(live), "fallback_responses": len(fallback),
        "intentional_refusals": sum(row.get("response_mode", "").startswith("Unsupported") for row in completed),
        "provider_errors_observed": sum(bool(row.get("provider_error_observed")) for row in rows),
        "provider_calls_observed": sum(bool(row.get("provider_attempted")) for row in rows),
        "accuracy_conservative": ratio(counts["pass"], len(rows)),
        "accuracy_completed_reviewed": ratio(counts["pass"], counts["pass"] + counts["fail"]),
        "groundedness_extract_check": ratio(sum(row["grounding_verified"] for row in reviewed_answers),
                                           len(reviewed_answers)),
        "unsupported_claim_indicators": sum(bool(row.get("unsupported_claim_indicators")) for row in completed),
        "hallucination_rate": None,
        "retrieval_candidate_precision": ratio(sum(row["retrieval_relevant"] for row in candidates),
                                                sum(len(row["retrieved_candidates"]) for row in candidates)),
        "citation_relevance": ratio(sum(row.get("citation_relevant", 0) for row in completed),
                                    sum(len(row.get("cited_sources", {})) for row in completed)),
        "live_success_per_provider_call": ratio(len(live), sum(bool(row.get("provider_attempted")) for row in rows)),
        "fallback_per_completed_response": ratio(len(fallback), len(completed)),
        "unsupported_handling": ratio(sum(row["status"] == "pass" for row in refusals_expected),
                                        len(refusals_expected)),
        "execution_error_per_attempt": ratio(counts["error"], attempted),
        "completion": ratio(len(completed), len(rows)),
        "latency_pass": latency([row["latency_seconds"] for row in completed if row["status"] == "pass"]),
        "latency_failed": latency([row["latency_seconds"] for row in rows if row["status"] in ("fail", "error")
                                   and "latency_seconds" in row]),
        "latency_manual_review": latency([row["latency_seconds"] for row in completed if row["status"] == "manual-review"]),
        "latency_fallback": latency([row["latency_seconds"] for row in fallback]),
        "latency_live": latency([row["latency_seconds"] for row in live]),
        "satisfaction": "PENDING UAT",
    }


def export(cases, output, journal, mode, fingerprint):
    rows = []
    for case in cases:
        stem = journal / case["id"]
        attempted = stem.with_suffix(".attempt")
        result = stem.with_suffix(".json")
        row = {**case, "status": "unattempted", "failure_reason": "No attempt recorded."}
        if attempted.exists():
            row.update(status="interrupted", failure_reason="Attempt was reserved without a result. Never replay automatically.")
        if result.exists():
            row.update(json.loads(result.read_text(encoding="utf-8")))
        rows.append(row)
    fields = list(dict.fromkeys(key for row in rows for key in row))
    temporary = output / "genai_results.tmp"
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=True) if isinstance(v, (list, dict)) else v
                             for k, v in row.items()})
    temporary.replace(output / "genai_results.csv")
    write_json(output / "genai_summary.json", summarize(rows, mode, fingerprint))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "live"), default="offline")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--confirm-free-authorized", action="store_true",
                        help="Confirm provider usage and transmission of fixed public-safe aggregates are authorized.")
    args = parser.parse_args()
    base = ROOT / "reports/evaluation"
    output = args.output or (base / "live" if args.mode == "live" else base)
    if args.mode == "live":
        endpoint = os.getenv("MACROOPS_LLM_BASE_URL", "").strip().rstrip("/")
        model = os.getenv("MACROOPS_LLM_MODEL", "").strip()
        if (endpoint != "https://api.groq.com/openai/v1" or model != "openai/gpt-oss-20b"
                or not os.getenv("MACROOPS_LLM_API_KEY", "").strip() or not args.confirm_free_authorized):
            parser.exit(2, "Live evaluation blocked. Configure the existing Groq variables and confirm authorized no-cost use.\n")
    benchmark = (ROOT / "evaluation/genai_benchmark.json").read_bytes()
    fingerprint = hashlib.sha256(benchmark).hexdigest()
    cases = json.loads(benchmark)["cases"]
    journal = output / "_attempts"
    journal.mkdir(parents=True, exist_ok=True)
    identity = journal / "identity.json"
    expected = {"mode": args.mode, "benchmark_sha256": fingerprint}
    try:
        with identity.open("x", encoding="utf-8") as handle:
            json.dump(expected, handle)
    except FileExistsError:
        if json.loads(identity.read_text(encoding="utf-8")) != expected:
            parser.exit(2, "Output contains a different benchmark or mode. Use its matching journal.\n")
    export(cases, output, journal, args.mode, fingerprint)
    frames = load_curated_frames()
    kpis = dashboard_kpis(frames)
    detected = None

    def read_exceptions():
        nonlocal detected
        if detected is None:
            detected = assistant.detected_counts(frames)
        return detected

    for case in cases:
        stem = journal / case["id"]
        try:
            with stem.with_suffix(".attempt").open("x", encoding="utf-8") as handle:
                handle.write(now() + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        except FileExistsError:
            continue
        row = evaluate(case, frames, kpis, read_exceptions, args.mode)
        write_json(stem.with_suffix(".json"), row)
        export(cases, output, journal, args.mode, fingerprint)
        print(case["id"], row["status"], flush=True)


if __name__ == "__main__":
    main()

