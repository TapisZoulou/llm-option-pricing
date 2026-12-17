# Protocol, to be frozen after the pilot

Status: draft, December 2026. Pilot on 20 cases, then this protocol is frozen before full data collection.

## Hypotheses, written before seeing results

- H1: Relative errors explode for deep out-of-the-money, short-maturity options.
- H2: Put-call parity violations are frequent when call and put are asked separately.
- H3: Reformulating maturity in days instead of years degrades results.
- H4: Greek signs are respected more often than exact values.

## Cases

Grid over spot (80, 100, 120), strike (80, 100, 120), maturity (1 week, 1 month, 6 months, 1 year), volatility (10%, 25%, 60%), rate (0%, 3%). Sample about 200 cases, each as call and put.

## Conditions

1. Direct answer, JSON output imposed.
2. Reformulation: same case, units and parameter order changed.
3. Optional bonus: model allowed to run Python code.

## Metrics

Relative price error (median, 90th percentile), no-arbitrage violations, put-call parity gap, Greek sign errors, reformulation consistency, format failures counted as failures.
