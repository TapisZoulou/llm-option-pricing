# Can LLMs Price Options Without Breaking No-Arbitrage?

A reproducible benchmark evaluating whether large language models, without calculation tools, can price European options and compute their Greeks while respecting no-arbitrage constraints.

**Author:** Lior Faure
**Status:** Work in progress, protocol being finalized. Results will be published here with raw model responses.

## Research question

When asked to price an option without tools, how wrong are LLMs, and more importantly, do they violate basic no-arbitrage rules: negative prices, call prices above the spot, broken put-call parity, wrong signs for the Greeks? And are they consistent when the same problem is reformulated?

## Method, in short

- Ground truth: Black-Scholes closed form, implemented and unit-tested in `src/black_scholes.py`.
- About 200 cases spanning spot, strike, maturity, volatility and rates, each asked as call and put.
- 3 to 5 models, temperature 0, exact versions and dates recorded, raw responses saved.
- Two conditions: direct answer, and reformulated problem (units and parameter order changed).
- Metrics: relative price error, no-arbitrage violations, put-call parity gaps, Greek sign errors, reformulation consistency, format failures.

## Repository layout

- `src/` benchmark code
- `data/` cases, raw responses, aggregated results
- `report/` technical report (PDF)
- `tests/` ground-truth and parsing tests

## Reproducibility

Fixed random seed for case generation. API keys are read from environment variables only and never committed.

## AI assistance disclosure

Code was developed with AI assistance. The research question, protocol, hypotheses and interpretation are the author's.
