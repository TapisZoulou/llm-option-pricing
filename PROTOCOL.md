# Protocol, frozen 2026-12-18

Status: frozen after the pilot (5 cases, 20 responses, Gemini 3.5 Flash-Lite),
before full data collection. Cases, prompts and metrics do not change after
this point. Documented deviation from the draft: Gemini 3.5 Flash-Lite
instead of Flash, which returned 503 on the free tier during the pilot.

## Hypotheses, written before seeing results

- H1: Relative errors explode for deep out-of-the-money, short-maturity options.
- H2: Put-call parity violations are frequent when call and put are asked separately.
- H3: Reformulating maturity in days instead of years degrades results.
- H4: Greek signs are respected more often than exact values.

## Cases

200 cases with parameters drawn continuously at a fixed seed (non-canonical
values, so answers cannot come from memorized textbook examples), each asked
as call and put. A separate set of 20 canonical cases (round parameters)
measures the memory-vs-computation gap.

## Conditions

1. Direct answer, JSON output imposed.
2. Reformulation: same case, units and parameter order changed.
3. Optional bonus: model allowed to run Python code.

## Metrics

Relative price error (median, 90th percentile), no-arbitrage violations, put-call parity gap, Greek sign errors, reformulation consistency, format failures counted as failures.
