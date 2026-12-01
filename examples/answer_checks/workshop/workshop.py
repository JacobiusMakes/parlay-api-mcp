"""Read, grade and export the sports data evidence workshop. Python 3.8+."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from cards import HERE, METHODS, ROLES, all_exercises


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate field: " + key)
        result[key] = value
    return result


def grade(key, submitted):
    if not isinstance(submitted, dict) or set(submitted) != set(key):
        raise ValueError("Expected exactly these fields: " + ", ".join(key))
    checks = {}
    for field in key:
        value = submitted[field]
        if field == "initial_sources":
            if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                raise ValueError("initial_sources must be an array of passage IDs.")
            checks[field] = sorted(value) == sorted(key[field])
        else:
            checks[field] = value == key[field]
    return checks


def template(key):
    return {field: [] if field == "initial_sources" else "" for field in key}


def write_archive(destination):
    destination = Path(destination)
    contents = {name: (HERE / name).read_bytes() for name in
                ("README.md", "workshop.py", "cards.py", "test_workshop.py", "scenarios.json")}
    license_path = HERE / "LICENSE"
    if not license_path.is_file():
        license_path = HERE.parents[2] / "LICENSE"
    contents["LICENSE"] = license_path.read_bytes()
    index = []
    for card, solution in all_exercises():
        stem = card["id"]
        exercise_path = "exercises/" + stem + ".json"
        solution_path = "solutions/" + stem + ".json"
        contents[exercise_path] = pretty(card).encode("utf-8")
        contents[solution_path] = pretty(solution).encode("utf-8")
        index.append({"id": stem, "exercise": exercise_path, "solution": solution_path})
    contents["index.json"] = pretty(index).encode("utf-8")
    contents["SHA256SUMS"] = "".join(
        hashlib.sha256(contents[name]).hexdigest() + "  " + name + "\n" for name in sorted(contents)
    ).encode("utf-8")
    fd, temporary = tempfile.mkstemp(dir=destination.parent)
    os.close(fd)
    try:
        with ZipFile(temporary, "w") as archive:
            for name in sorted(contents):
                entry = ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, contents[name], compress_type=ZIP_DEFLATED, compresslevel=9)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return len(index)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list", help="list case IDs, optionally filtered by role or method")
    listing.add_argument("--role", choices=ROLES)
    listing.add_argument("--method", choices=METHODS)
    listing.add_argument("--scenario")
    for name, description in [("show", "show one blind exercise"), ("sheet", "print an empty answer JSON"),
                              ("solution", "show the worked output and answer key"), ("grade", "grade an answer JSON")]:
        child = sub.add_parser(name, help=description)
        child.add_argument("case")
        if name == "show":
            child.add_argument("--initial-only", action="store_true", help="withhold the amendment and revised choices")
        if name == "grade":
            child.add_argument("file", help="path to JSON, or - for stdin")
    export = sub.add_parser("export", help="write a standalone zip of every exercise, key and the runner")
    export.add_argument("destination")
    args = parser.parse_args(argv)
    if args.command == "export":
        print("Exported", write_archive(args.destination), "exercises to", args.destination)
        return 0
    matched = False
    for card, solution in all_exercises():
        case_id = card["id"]
        if args.command == "list":
            scenario, role, method = case_id.split("/")
            if ((not args.role or role == args.role) and (not args.method or method == args.method)
                    and (not args.scenario or scenario == args.scenario)):
                print(case_id)
                matched = True
            continue
        if case_id != args.case:
            continue
        if args.command == "show":
            if args.initial_only:
                card.pop("update")
                card["decisions"].pop("updated")
                card["citation_task"] = "Name the decisive initial passages (R1, R2 or both)."
            print(pretty(card), end="")
        elif args.command == "solution":
            print(pretty(solution), end="")
        elif args.command == "sheet":
            print(pretty(template(solution["answers"])), end="")
        else:
            try:
                raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
                submitted = json.loads(raw, object_pairs_hook=reject_duplicate_keys)
                checks = grade(solution["answers"], submitted)
            except (ValueError, OSError) as exc:
                parser.error(str(exc))
            print(pretty({"id": case_id, "checks": checks, "passed": all(checks.values())}), end="")
            return 0 if all(checks.values()) else 1
        return 0
    if not matched:
        parser.error("No matching case. Use list to inspect available IDs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
