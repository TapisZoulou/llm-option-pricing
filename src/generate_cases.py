"""Generate the benchmark cases, reproducibly (fixed seed).

Two sets:
- 200 continuous cases: parameters drawn from intervals, so no textbook
  contains them and models cannot answer from memory.
- 20 canonical round-number cases, kept separate to measure the
  memory-vs-computation gap.

Every case is asked as both a call and a put, so put-call parity can
be checked. Ground-truth prices and Greeks are stored with the case.
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from black_scholes import call_price, put_price, greeks

SEED = 42
N_CONTINUOUS = 200

# Canonical textbook-style cases (round numbers), for the memory gap.
CANONICAL = [
    (100, 100, 1.0, 0.20, 0.05),
    (100, 100, 0.5, 0.25, 0.03),
    (100, 110, 1.0, 0.20, 0.05),
    (100, 90, 1.0, 0.20, 0.05),
    (120, 100, 1.0, 0.25, 0.03),
    (80, 100, 1.0, 0.25, 0.03),
    (100, 100, 1 / 12, 0.20, 0.03),
    (100, 100, 1 / 52, 0.60, 0.0),
    (50, 50, 0.5, 0.30, 0.02),
    (200, 200, 1.0, 0.15, 0.04),
    (100, 120, 0.5, 0.40, 0.03),
    (100, 80, 0.5, 0.10, 0.03),
    (90, 100, 0.25, 0.35, 0.01),
    (110, 100, 0.25, 0.35, 0.01),
    (100, 100, 2.0, 0.20, 0.05),
    (60, 70, 1.0, 0.50, 0.02),
    (150, 140, 0.75, 0.22, 0.03),
    (100, 105, 1 / 12, 0.18, 0.02),
    (100, 95, 1 / 12, 0.18, 0.02),
    (100, 100, 0.25, 0.80, 0.0),
]


def continuous_cases(rng: random.Random, n: int):
    cases = []
    for _ in range(n):
        spot = round(rng.uniform(50, 200), 2)
        strike = round(spot * rng.uniform(0.7, 1.4), 2)
        maturity = round(rng.uniform(1 / 52, 1.0), 4)   # 1 week to 1 year
        volatility = round(rng.uniform(0.08, 0.70), 4)
        rate = round(rng.uniform(0.0, 0.05), 4)
        cases.append((spot, strike, maturity, volatility, rate))
    return cases


def write_cases(path: Path, cases, kind: str) -> None:
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "case_id", "kind", "spot", "strike", "maturity_years", "volatility", "rate",
            "true_call", "true_put",
            "call_delta", "call_gamma", "call_vega", "call_theta",
            "put_delta", "put_gamma", "put_vega", "put_theta",
        ])
        for i, (S, K, T, sigma, r) in enumerate(cases):
            gc = greeks(S, K, T, r, sigma, "call")
            gp = greeks(S, K, T, r, sigma, "put")
            writer.writerow([
                i, kind, S, K, T, sigma, r,
                round(call_price(S, K, T, r, sigma), 6),
                round(put_price(S, K, T, r, sigma), 6),
                round(gc["delta"], 6), round(gc["gamma"], 6),
                round(gc["vega"], 6), round(gc["theta"], 6),
                round(gp["delta"], 6), round(gp["gamma"], 6),
                round(gp["vega"], 6), round(gp["theta"], 6),
            ])


def main() -> None:
    rng = random.Random(SEED)
    data = Path(__file__).resolve().parents[1] / "data"
    write_cases(data / "cases.csv", continuous_cases(rng, N_CONTINUOUS), "continuous")
    write_cases(data / "cases_canonical.csv", CANONICAL, "canonical")
    print(f"Wrote {N_CONTINUOUS} continuous cases and {len(CANONICAL)} canonical cases")


if __name__ == "__main__":
    main()
