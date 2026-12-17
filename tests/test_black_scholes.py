import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from black_scholes import call_price, put_price, greeks


def test_known_value():
    # Classic textbook case: S=K=100, T=1, r=5%, sigma=20% -> call ~ 10.4506
    assert abs(call_price(100, 100, 1, 0.05, 0.20) - 10.4506) < 1e-3
    assert abs(put_price(100, 100, 1, 0.05, 0.20) - 5.5735) < 1e-3


def test_put_call_parity():
    for S, K, T, r, sigma in [(80, 100, 0.25, 0.03, 0.6), (120, 80, 1, 0.0, 0.1), (100, 100, 1/52, 0.03, 0.25)]:
        lhs = call_price(S, K, T, r, sigma) - put_price(S, K, T, r, sigma)
        rhs = S - K * math.exp(-r * T)
        assert abs(lhs - rhs) < 1e-9


def test_no_arbitrage_bounds():
    for S in (80, 100, 120):
        for K in (80, 100, 120):
            c = call_price(S, K, 0.5, 0.03, 0.25)
            p = put_price(S, K, 0.5, 0.03, 0.25)
            assert 0 <= c <= S
            assert 0 <= p <= K


def test_greek_signs():
    g_call = greeks(100, 100, 0.5, 0.03, 0.25, "call")
    g_put = greeks(100, 100, 0.5, 0.03, 0.25, "put")
    assert 0 < g_call["delta"] < 1
    assert -1 < g_put["delta"] < 0
    assert g_call["gamma"] > 0 and g_call["vega"] > 0
    assert g_call["theta"] < 0
