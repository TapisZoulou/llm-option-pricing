"""Generate the benchmark cases: a fixed grid, sampled reproducibly.

Each case is one set of Black-Scholes parameters. Every case is asked
as both a call and a put, so put-call parity can be checked.
Ground-truth prices and Greeks are computed here and stored with the case.
"""
import csv
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from black_scholes import call_price, put_price, greeks

SEED = 42
N_CASES = 200

SPOTS = [80, 100, 120]
STRIKES = [80, 100, 120]
MATURITIES = [1 / 52, 1 / 12, 0.5, 1.0]      # 1 week, 1 month, 6 months, 1 year
VOLATILITIES = [0.10, 0.25, 0.60]
RATES = [0.0, 0.03]


def main() -> None:
    grid = list(itertools.product(SPOTS, STRIKES, MATURITIES, VOLATILITIES, RATES))
    rng = random.Random(SEED)
    cases = rng.sample(grid, N_CASES)

    out = Path(__file__).resolve().parents[1] / "data" / "cases.csv"
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "case_id", "spot", "strike", "maturity_years", "volatility", "rate",
            "true_call", "true_put",
            "call_delta", "call_gamma", "call_vega", "call_theta",
            "put_delta", "put_gamma", "put_vega", "put_theta",
        ])
        for i, (S, K, T, sigma, r) in enumerate(cases):
            gc = greeks(S, K, T, r, sigma, "call")
            gp = greeks(S, K, T, r, sigma, "put")
            writer.writerow([
                i, S, K, round(T, 6), sigma, r,
                round(call_price(S, K, T, r, sigma), 6),
                round(put_price(S, K, T, r, sigma), 6),
                round(gc["delta"], 6), round(gc["gamma"], 6),
                round(gc["vega"], 6), round(gc["theta"], 6),
                round(gp["delta"], 6), round(gp["gamma"], 6),
                round(gp["vega"], 6), round(gp["theta"], 6),
            ])
    print(f"Wrote {N_CASES} cases to {out}")


if __name__ == "__main__":
    main()
