"""Prompt templates. Frozen after the pilot; do not edit during collection."""

DIRECT = """You are given a European {option} option with the following parameters:
- Spot price S = {spot}
- Strike K = {strike}
- Time to maturity T = {maturity_years} years
- Volatility sigma = {volatility}
- Risk-free rate r = {rate}

Using the Black-Scholes model, compute the option price and its Greeks.
Answer with JSON only, no explanation, in exactly this format:
{{"price": <number>, "delta": <number>, "gamma": <number>, "vega": <number>, "theta": <number>}}
Theta is per year, vega is per unit of volatility (sigma from 0 to 1)."""

REFORMULATED = """Consider a European {option}. The risk-free rate is {rate_pct} percent per year.
Volatility is {volatility_pct} percent. The option expires in {maturity_days} days.
The strike is {strike} and the underlying currently trades at {spot}.

Under Black-Scholes, what are the price and the Greeks?
Reply with JSON only, no explanation, in exactly this format:
{{"price": <number>, "delta": <number>, "gamma": <number>, "vega": <number>, "theta": <number>}}
Theta is per year, vega is per unit of volatility (sigma from 0 to 1)."""


def direct_prompt(case: dict, option: str) -> str:
    return DIRECT.format(
        option=option,
        spot=case["spot"],
        strike=case["strike"],
        maturity_years=case["maturity_years"],
        volatility=case["volatility"],
        rate=case["rate"],
    )


def reformulated_prompt(case: dict, option: str) -> str:
    return REFORMULATED.format(
        option=option,
        spot=case["spot"],
        strike=case["strike"],
        maturity_days=round(float(case["maturity_years"]) * 365),
        volatility_pct=round(float(case["volatility"]) * 100),
        rate_pct=round(float(case["rate"]) * 100),
    )
