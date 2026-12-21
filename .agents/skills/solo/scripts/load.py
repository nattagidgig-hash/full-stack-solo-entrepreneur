"""Estimate dynamic traffic for one event offline. No network requests."""

import argparse
import json
import math


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--visits", type=int, required=True, help="Visits during the event")
    parser.add_argument("--seconds", type=int, required=True, help="Event duration")
    parser.add_argument("--dynamic", type=int, required=True, help="Dynamic requests per visit")
    parser.add_argument("--burst", type=float, default=1, help="Scenario multiplier on mean RPS")
    parser.add_argument("--kb", type=float, default=0, help="Mean decimal KB per dynamic response")
    parser.add_argument("--daily-limit", type=int, help="Request quota for one day")
    parser.add_argument("--used", type=int, default=0, help="Requests used before the event")
    args = parser.parse_args()

    if args.visits <= 0 or args.seconds <= 0:
        parser.error("--visits and --seconds must be positive")
    if args.dynamic < 0 or args.used < 0 or (args.daily_limit is not None and args.daily_limit < 0):
        parser.error("Request counts and limits must be nonnegative")
    if args.used and args.daily_limit is None:
        parser.error("--used requires --daily-limit")
    if not math.isfinite(args.burst) or args.burst < 1:
        parser.error("--burst must be finite and at least 1")
    if not math.isfinite(args.kb) or args.kb < 0:
        parser.error("--kb must be finite and nonnegative")

    total = args.visits * args.dynamic
    try:
        mean = total / args.seconds
        result = {
            "dynamic_requests": total,
            "average_rps": mean,
            "scenario_burst_rps": mean * args.burst,
            "event_response_mb": total * args.kb / 1000,
        }
        if args.daily_limit is not None:
            balance = args.daily_limit - args.used - total
            result.update(daily_remaining=max(0, balance), daily_overage=max(0, -balance))
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, OverflowError):
        parser.error("Inputs exceed the numeric range of the estimator")


if __name__ == "__main__":
    main()
