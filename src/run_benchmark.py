"""Run the benchmark against one model, saving every raw response.

Usage:
    python src/run_benchmark.py --provider gemini --limit 20
    python src/run_benchmark.py --provider groq --model openai/gpt-oss-120b
    python src/run_benchmark.py --provider nvidia --model mistralai/mistral-large-...

Keys are read from a local .env file (never committed, see .gitignore)
or from environment variables. Temperature is fixed at 0.
Raw responses are appended to data/responses_<provider>_<model>.jsonl,
one JSON object per request, with timestamp and exact model name.
Already-answered requests are skipped, so the run can be resumed.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompts import direct_prompt, reformulated_prompt

ROOT = Path(__file__).resolve().parents[1]

# OpenAI-compatible endpoints for the three free providers.
PROVIDERS = {
    "gemini": {
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "key_env": "GEMINI_API_KEY",
        "default_model": "gemini-3.5-flash-lite",
    },
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key_env": "GROQ_API_KEY",
        "default_model": "openai/gpt-oss-120b",
    },
    "nvidia": {
        "url": "https://integrate.api.nvidia.com/v1/chat/completions",
        "key_env": "NVIDIA_API_KEY",
        "default_model": "mistralai/mistral-large-3-675b-instruct-2512",
    },
}


def load_env() -> None:
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                os.environ.setdefault(name.strip(), value.strip())


def call_model(provider: str, model: str, prompt: str) -> str:
    cfg = PROVIDERS[provider]
    key = os.environ.get(cfg["key_env"], "")
    if not key:
        raise SystemExit(f"Missing {cfg['key_env']} in .env or environment")
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        cfg["url"], data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    return data["choices"][0]["message"]["content"]


def load_done(out_file: Path) -> set:
    """Requests already answered successfully, keyed by (kind, case_id, ...).

    kind matters: cases.csv and cases_canonical.csv both number cases from 0,
    so without it a canonical run after the main run would skip everything.
    Error records do not count as done, so a quota outage can be resumed.
    """
    done = set()
    if out_file.exists():
        for line in out_file.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("error"):
                    done.add((r["kind"], r["case_id"], r["option"], r["condition"]))
    return done


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=PROVIDERS, required=True)
    parser.add_argument("--model", default=None)
    parser.add_argument("--limit", type=int, default=None, help="Only the first N cases (pilot)")
    parser.add_argument("--canonical", action="store_true", help="Use the canonical case set")
    parser.add_argument("--sleep", type=float, default=2.0, help="Seconds between requests")
    args = parser.parse_args()

    load_env()
    model = args.model or PROVIDERS[args.provider]["default_model"]
    cases_file = ROOT / "data" / ("cases_canonical.csv" if args.canonical else "cases.csv")
    cases = list(csv.DictReader(cases_file.open()))
    if args.limit:
        cases = cases[: args.limit]

    safe_model = model.replace("/", "_")
    out_file = ROOT / "data" / f"responses_{args.provider}_{safe_model}.jsonl"
    done = load_done(out_file)

    total = len(cases) * 2 * 2
    count = 0
    consecutive_errors = 0
    with out_file.open("a") as out:
        for case in cases:
            for option in ("call", "put"):
                for condition, prompt_fn in (
                    ("direct", direct_prompt),
                    ("reformulated", reformulated_prompt),
                ):
                    count += 1
                    key = (case["kind"], case["case_id"], option, condition)
                    if key in done:
                        continue
                    prompt = prompt_fn(case, option)
                    raw, error = None, None
                    for attempt in range(4):
                        try:
                            raw = call_model(args.provider, model, prompt)
                            error = None
                            break
                        except Exception as exc:  # retry transient 429/503, then record
                            error = str(exc)
                            if attempt < 3 and ("429" in error or "503" in error or "500" in error):
                                time.sleep(5 * (2 ** attempt))
                            else:
                                break
                    record = {
                        "case_id": case["case_id"],
                        "kind": case["kind"],
                        "option": option,
                        "condition": condition,
                        "provider": args.provider,
                        "model": model,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "prompt": prompt,
                        "raw_response": raw,
                        "error": error,
                    }
                    out.write(json.dumps(record) + "\n")
                    out.flush()
                    print(f"[{count}/{total}] case {case['case_id']} {option} {condition}"
                          + (f" ERROR {error}" if error else " ok"))
                    consecutive_errors = consecutive_errors + 1 if error else 0
                    if consecutive_errors >= 5:
                        raise SystemExit(
                            "5 errors in a row (quota or outage?): stopping here. "
                            "Rerun the same command later, answered requests are skipped."
                        )
                    time.sleep(args.sleep)
    print(f"Done. Raw responses in {out_file}")


if __name__ == "__main__":
    main()
