#!/usr/bin/env python3
"""Monte Carlo delivery forecast from historical throughput (no estimates needed).

Usage:
  python3 forecast.py --throughput 3,5,2,4,6 --remaining 40   # when will 40 items be done?
  python3 forecast.py --throughput 3,5,2,4,6 --periods 6      # how many items in 6 periods?
  python3 forecast.py --throughput-file done_per_week.txt --remaining 40 --start 2027-01-04 --json

Each throughput sample is the number of items finished in one period (default: one week).
Every trial replays randomly drawn past periods until the work is done; the script refuses
when the 95% line would pass MAX_PERIODS.
Answers are ranges with a confidence level, never a single date.

stdout: the forecast (text or JSON). stderr: warnings.
Exit codes: 0 ok, 2 bad arguments or unusable data.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from datetime import date, timedelta
from pathlib import Path

LEVELS = (50, 70, 85, 95)
MIN_SAMPLES = 5
GOOD_SAMPLES = 10
MAX_PERIODS = 10_000
MAX_TRIALS = 100_000


def parse_samples(text: str) -> list[int]:
    """Numbers separated by commas, semicolons, spaces, tabs or newlines (spreadsheet exports)."""
    parts = [p for p in re.split(r"[\s,;]+", text.lstrip("\ufeff")) if p]
    samples = []
    for part in parts:
        try:
            value = int(part)
        except ValueError:
            raise ValueError(f"not a whole number: {part!r}") from None
        if value < 0:
            raise ValueError(f"throughput cannot be negative: {value}")
        samples.append(value)
    return samples


def check_samples(samples: list[int]) -> list[str]:
    if len(samples) < MIN_SAMPLES:
        raise ValueError(f"need at least {MIN_SAMPLES} throughput samples, got {len(samples)}")
    if not any(samples):
        raise ValueError("every throughput sample is zero: nothing to forecast from")
    warnings = []
    if len(samples) < GOOD_SAMPLES:
        warnings.append(
            f"only {len(samples)} samples; ranges are wide until you have {GOOD_SAMPLES} or more"
        )
    return warnings


def nearest_rank(pct: float, n: int) -> int:
    return max(1, math.ceil(pct / 100 * n))


def percentile(sorted_values: list[int], pct: float) -> int:
    """Nearest-rank percentile on an ascending list."""
    return sorted_values[nearest_rank(pct, len(sorted_values)) - 1]


def periods_to_finish(
    samples: list[int], remaining: int, trials: int, rng: random.Random
) -> list[int]:
    if -(-remaining // max(samples)) > MAX_PERIODS:  # integer ceil: no float overflow
        raise ValueError(f"cannot finish {remaining} items within {MAX_PERIODS} periods")
    # Slow trials are recorded as MAX_PERIODS + 1. Refuse as soon as there are enough of
    # them to push the highest reported percentile past the cap.
    allowed = trials - nearest_rank(max(LEVELS), trials)
    results, capped = [], 0
    for _ in range(trials):
        done = periods = 0
        while done < remaining:
            done += rng.choice(samples)
            periods += 1
            if periods > MAX_PERIODS:
                capped += 1
                if capped > allowed:
                    raise ValueError(f"the {max(LEVELS)}% line is past {MAX_PERIODS} periods")
                break
        results.append(periods)
    return sorted(results)


def items_in_periods(
    samples: list[int], periods: int, trials: int, rng: random.Random
) -> list[int]:
    return sorted(sum(rng.choice(samples) for _ in range(periods)) for _ in range(trials))


def end_of_period(start: date, n: int, period_days: int) -> str:
    """Last day of the n-th period; the start date is day 1 of period 1."""
    try:
        return (start + timedelta(days=n * period_days - 1)).isoformat()
    except OverflowError:
        raise ValueError("forecast date is past the year 9999; check --period-days") from None


def when(samples, remaining, trials, rng, start, period_days):
    runs = periods_to_finish(samples, remaining, trials, rng)
    rows = []
    for level in LEVELS:
        n = percentile(runs, level)
        row = {"confidence": level, "periods": n}
        if start:
            row["date"] = end_of_period(start, n, period_days)
        rows.append(row)
    return {"question": "when", "remaining": remaining, "forecast": rows}


def how_many(samples, periods, trials, rng, start, period_days):
    runs = items_in_periods(samples, periods, trials, rng)
    # "85% confident we finish at least N" is the 15th percentile of the outcomes.
    rows = [{"confidence": level, "items": percentile(runs, 100 - level)} for level in LEVELS]
    result = {"question": "how_many", "periods": periods, "forecast": rows}
    if start:
        result["end_date"] = end_of_period(start, periods, period_days)
    return result


def render(result: dict, period_days: int) -> str:
    unit = "week" if period_days == 7 else f"{period_days}-day period"
    lines = []
    if result["question"] == "when":
        lines.append(f"Forecast for {result['remaining']} remaining items ({unit}s):")
        for row in result["forecast"]:
            when_text = f" (by {row['date']})" if "date" in row else ""
            lines.append(
                f"  {row['confidence']}% confident: {row['periods']} {unit}s or fewer{when_text}"
            )
    else:
        by = f" (until {result['end_date']})" if "end_date" in result else ""
        lines.append(f"Forecast for the next {result['periods']} {unit}s{by}:")
        for row in result["forecast"]:
            lines.append(f"  {row['confidence']}% confident: at least {row['items']} items")
    lines.append("Commit to the 85% line; re-run every period with fresh data.")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--throughput", help="comma-separated items finished per period, oldest first")
    src.add_argument(
        "--throughput-file",
        type=Path,
        help="file of numbers split by newlines, commas, tabs or semicolons ('-' for stdin)",
    )
    q = p.add_mutually_exclusive_group(required=True)
    q.add_argument("--remaining", type=int, help="items left to finish (asks: when?)")
    q.add_argument(
        "--periods",
        type=int,
        help=f"periods available, up to {MAX_PERIODS} (asks: how many items?)",
    )
    p.add_argument("--start", type=date.fromisoformat, help="first period start date, YYYY-MM-DD")
    p.add_argument("--period-days", type=int, default=7, help="days per period (default 7)")
    p.add_argument(
        "--trials",
        type=int,
        default=10_000,
        help=f"Monte Carlo trials, 100 to {MAX_TRIALS} (default 10000)",
    )
    p.add_argument("--seed", type=int, help="random seed for a reproducible run")
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.throughput is not None:
            text = args.throughput
        elif str(args.throughput_file) == "-":
            text = sys.stdin.read()
        else:
            text = args.throughput_file.read_text(encoding="utf-8-sig")
        samples = parse_samples(text)
        warnings = check_samples(samples)
        if args.remaining is not None and args.remaining <= 0:
            raise ValueError("--remaining must be greater than zero")
        if args.periods is not None and not 0 < args.periods <= MAX_PERIODS:
            raise ValueError(f"--periods must be between 1 and {MAX_PERIODS}")
        if args.period_days <= 0:
            raise ValueError("--period-days must be positive")
        if not 100 <= args.trials <= MAX_TRIALS:
            raise ValueError(f"--trials must be between 100 and {MAX_TRIALS}")
        rng = random.Random(args.seed)  # nosec B311
        if args.remaining is not None:
            result = when(samples, args.remaining, args.trials, rng, args.start, args.period_days)
        else:
            result = how_many(samples, args.periods, args.trials, rng, args.start, args.period_days)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    result["samples"] = len(samples)
    result["warnings"] = warnings
    print(json.dumps(result, indent=2) if args.json else render(result, args.period_days))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
