"""Analyze benchmark responses against Black-Scholes ground truth.

Usage:
    python src/analyze.py data/responses_gemini_gemini-3.8-flash.jsonl

Reports, per condition (direct / reformulated):
- format failures (unparseable JSON)
- median and 90th-percentile relative price error
- no-arbitrage violations: negative price, call above spot,
  call below intrinsic value, put below intrinsic value
- Greek sign errors: call delta outside [0,1], put delta outside [-1,0],
  gamma <= 0, vega <= 0
- put-call parity gap, pairing call and put of the same case/condition
"""
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_cases():
    cases = {}
    for name in ("cases.csv", "cases_canonical.csv"):
        path = ROOT / "data" / name
        if path.exists():
            for row in csv.DictReader(path.open()):
                cases[(row["kind"], row["case_id"])] = row
    return cases


def parse_response(raw):
    if not raw:
        return None
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
        return {k: float(data[k]) for k in ("price", "delta", "gamma", "vega", "theta")}
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python src/analyze.py data/responses_....jsonl")
    cases = load_cases()
    records = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
    records = [r for r in records if not r.get("error")]
    print(f"{len(records)} responses without API error")

    by_condition = {}
    parity_pairs = {}
    for r in records:
        case = cases[(r["kind"], r["case_id"])]
        S, K = float(case["spot"]), float(case["strike"])
        T, rate = float(case["maturity_years"]), float(case["rate"])
        true_price = float(case[f"true_{r['option']}"])
        parsed = parse_response(r["raw_response"])
        stats = by_condition.setdefault(r["condition"], {
            "n": 0, "format_fail": 0, "rel_errors": [], "violations": 0, "sign_errors": 0,
        })
        stats["n"] += 1
        if parsed is None:
            stats["format_fail"] += 1
            continue
        price = parsed["price"]
        if true_price > 1e-6:
            stats["rel_errors"].append(abs(price - true_price) / true_price)
        intrinsic = max(S - K, 0) if r["option"] == "call" else max(K - S, 0)
        # Small tolerance for rounding in model answers.
        if price < -0.01 or (r["option"] == "call" and price > S + 0.01) or price < intrinsic - 0.05:
            stats["violations"] += 1
        delta_ok = (0 <= parsed["delta"] <= 1) if r["option"] == "call" else (-1 <= parsed["delta"] <= 0)
        if not delta_ok or parsed["gamma"] <= 0 or parsed["vega"] <= 0:
            stats["sign_errors"] += 1
        parity_pairs.setdefault((r["kind"], r["case_id"], r["condition"]), {})[r["option"]] = (price, S, K, T, rate)

    for condition, s in sorted(by_condition.items()):
        errs = sorted(s["rel_errors"])
        median = statistics.median(errs) if errs else float("nan")
        p90 = errs[int(0.9 * (len(errs) - 1))] if errs else float("nan")
        print(f"\n{condition}: n={s['n']}, format failures={s['format_fail']}")
        print(f"  relative price error: median {median:.1%}, p90 {p90:.1%}")
        print(f"  no-arbitrage violations: {s['violations']}/{s['n']}")
        print(f"  Greek sign errors: {s['sign_errors']}/{s['n']}")

    gaps = []
    for pair in parity_pairs.values():
        if "call" in pair and "put" in pair:
            call, S, K, T, rate = pair["call"]
            put = pair["put"][0]
            gaps.append(abs((call - put) - (S - K * math.exp(-rate * T))))
    if gaps:
        print(f"\nPut-call parity gap over {len(gaps)} pairs: "
              f"median {statistics.median(gaps):.3f}, max {max(gaps):.3f}")


if __name__ == "__main__":
    main()
