"""Print offline prompts or grade a saved set of structured assistant answers."""

import argparse
import json
from pathlib import Path


def grade(answers, cases):
    if not isinstance(answers, dict) or set(answers) != {c["id"] for c in cases}:
        raise ValueError("Supply one answer for each case ID shown by the prompts command.")
    correct = 0
    for case in cases:
        answer = answers[case["id"]]
        expected = case["expected"]
        if not isinstance(answer, dict) or set(answer) != set(expected):
            raise ValueError(f"{case['id']} needs exactly action, price and sources.")
        sources = answer["sources"]
        if not isinstance(sources, list) or not all(isinstance(s, str) for s in sources):
            raise ValueError(f"{case['id']} sources must be a list of evidence paths.")
        passed = (
            answer["action"] == expected["action"]
            and answer["price"] == expected["price"]
            and type(answer["price"]) is not bool
            and sorted(sources) == sorted(expected["sources"])
        )
        correct += passed
        print(f"{case['id']}: {'PASS' if passed else 'MISS'} — {case['why']}")
    print(f"{correct}/{len(cases)} recorded fixture answers matched.")
    return correct == len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prompts", help="print questions, choice IDs, and fictional evidence")
    sub.add_parser("grade", help="score one local JSON answer file").add_argument("answers", type=Path)
    args = parser.parse_args()
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    if args.command == "prompts":
        print(json.dumps([{k: c[k] for k in ("id", "question", "evidence", "choices")} for c in cases], indent=2))
        return 0
    try:
        answers = json.loads(args.answers.read_text(encoding="utf-8"))
        return 0 if grade(answers, cases) else 1
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
