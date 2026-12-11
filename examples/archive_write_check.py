"""Compare the priced archive-write ages in two saved MCP Inspector reports."""

import argparse
import json
import math
from pathlib import Path


def read_report(path):
    with Path(path).open("rb") as stream:
        data = stream.read(2 * 1024 * 1024 + 1)
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("Choose a report of 2 MiB or less.")
    envelope = json.loads(data)
    if not isinstance(envelope, dict) or envelope.get("isError"):
        raise ValueError("Expected a successful MCP tool result.")
    body = envelope.get("structuredContent")
    if body is None:
        blocks = envelope.get("content")
        if not (isinstance(blocks, list) and len(blocks) == 1 and
                isinstance(blocks[0], dict) and blocks[0].get("type") == "text" and
                isinstance(blocks[0].get("text"), str)):
            raise ValueError("Expected the Inspector output of parlayapi_source_quality.")
        body = json.loads(blocks[0]["text"])
    if not isinstance(body, dict):
        raise ValueError("Expected a source report object.")
    return body


def observation(report, source):
    rows = report.get("sources")
    total = report.get("source_count_total")
    returned = report.get("source_count_returned")
    if not (isinstance(rows, list) and type(returned) is int and returned == len(rows)
            and type(total) is int and total >= returned):
        raise ValueError("The source list and its reported counts must agree.")
    if not all(isinstance(row, dict) and isinstance(row.get("source"), str)
               and row["source"].strip() for row in rows):
        raise ValueError("A reported row has no source identifier.")
    matches = [row for row in rows if row["source"] == source]
    if len(matches) > 1:
        raise ValueError("The selected source occurs more than once in a report.")
    if not matches:
        return None, "outside_returned_rows"
    if report.get("archive_fetch_status") != "ok":
        return None, "lookup_unconfirmed"
    age = matches[0].get("price_write_age_s")
    if age is None:
        return None, "write_age_missing"
    if type(age) not in (int, float) or not math.isfinite(age):
        raise ValueError("The priced archive-write age must be a finite number or null.")
    if age < 0:
        return None, "clock_ahead"
    return age, "measured"


def compare(before, after, source, limit):
    if not source.strip() or not math.isfinite(limit) or limit < 0:
        raise ValueError("Choose a source and a finite, nonnegative age limit.")
    for key in ("window_minutes", "archive_lookup_minutes"):
        if not all(type(r.get(key)) is int and r[key] > 0 for r in (before, after)):
            raise ValueError("Both reports need positive reporting windows.")
        if before[key] != after[key]:
            raise ValueError("Use reports with matching reporting and archive windows.")
    times = [r.get("generated_at_ms") for r in (before, after)]
    if not all(type(t) is int and 0 < t <= 253402300799999 for t in times) or times[1] <= times[0]:
        raise ValueError("Supply two valid report times, earlier first.")

    old, old_reason = observation(before, source)
    new, new_reason = observation(after, source)
    change = "unknown"
    if old is not None and new is not None:
        change = {
            (False, False): "stayed_within",
            (False, True): "crossed_above",
            (True, False): "returned_within",
            (True, True): "stayed_above",
        }[old > limit, new > limit]
    return {
        "decision": change, "limit_seconds": limit,
        "earlier_generated_at_ms": times[0], "later_generated_at_ms": times[1],
        "elapsed_seconds": (times[1] - times[0]) / 1000,
        "earlier_write_age_seconds": old, "later_write_age_seconds": new,
        "earlier_evidence": old_reason, "later_evidence": new_reason,
    }


def fictional_report(time_ms, age):
    return {
        "generated_at_ms": time_ms, "window_minutes": 10, "archive_lookup_minutes": 30,
        "source_count_total": 1, "source_count_returned": 1, "archive_fetch_status": "ok",
        "sources": [{"source": "harbor", "age_s": 2, "freshness_signal": "pulse",
                     "price_write_age_s": age}],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", metavar="REPORT")
    parser.add_argument("--source", help="Exact source identifier in the two saved reports")
    parser.add_argument("--limit-seconds", type=float, default=60,
                        help="Maximum accepted archive-write age, inclusive (default 60)")
    parser.add_argument("--demo", action="store_true", help="Use the fictional Harbor reports")
    args = parser.parse_args()
    try:
        if args.demo:
            if args.files or args.source is not None:
                parser.error("Use --demo by itself or with --limit-seconds.")
            before = fictional_report(1796659200000, 18)
            after = fictional_report(1796659270000, 88)
            result = compare(before, after, "harbor", args.limit_seconds)
        else:
            if len(args.files) != 2 or not args.source:
                parser.error("Supply EARLIER.json LATER.json and --source, or use --demo.")
            result = compare(read_report(args.files[0]), read_report(args.files[1]),
                             args.source, args.limit_seconds)
    except (ValueError, OSError, RecursionError, OverflowError) as error:
        parser.exit(2, f"Cannot compare reports: {error}\n")
    result["input_kind"] = "fictional_example" if args.demo else "saved_reports"
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
