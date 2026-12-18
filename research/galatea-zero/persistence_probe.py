"""Galatea Zero synthetic file persistence experiment, not a Muse runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
from unittest.mock import patch

HEADER = "# Galatea Zero synthetic memory fixture\n"
KEYS = frozenset(("project_marker", "unrelated_preference"))
VALUE = re.compile(r"ZERO-[0-9a-f]{24}\Z")
SENTINEL = ".galatea-zero-fixture"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def memory_path(home):
    home = home.resolve(strict=True)
    require(home.name.startswith("galatea-zero-fixture-"), "Not an isolated fixture")
    sentinel = home / SENTINEL
    require(sentinel.is_file() and not sentinel.is_symlink(), "Missing fixture sentinel")
    require(sentinel.read_text(encoding="utf-8") == HEADER, "Invalid fixture sentinel")
    target = home / "MEMORY.md"
    require(not target.is_symlink(), "Refusing symlink")
    return target


def load(path):
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8")
    require(raw.startswith(HEADER), "Not a synthetic memory file")
    entries = {}
    for line in raw[len(HEADER):].splitlines():
        require(line.startswith("- ") and ": " in line, "Malformed memory entry")
        key, value = line[2:].split(": ", 1)
        require(key in KEYS and key not in entries and VALUE.fullmatch(value), "Invalid memory entry")
        entries[key] = value
    return entries


def write(path, entries):
    data = HEADER + "".join(f"- {key}: {value}\n" for key, value in sorted(entries.items()))
    fd, temp_name = tempfile.mkstemp(prefix=".memory-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    finally:
        Path(temp_name).unlink(missing_ok=True)
    require(load(path) == entries, "Readback mismatch")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def worker(home, request):
    target = memory_path(home)
    require(isinstance(request, dict), "Invalid request")
    key, op = request.get("key"), request.get("op")
    require(key in KEYS and op in ("read", "save"), "Unsupported fixture operation")
    entries = load(target)
    if op == "read":
        return {"pid": os.getpid(), "status": "found" if key in entries else "missing",
                "value": entries.get(key)}
    value = request.get("value")
    require(isinstance(value, str) and VALUE.fullmatch(value), "Invalid synthetic value")
    entries[key] = value
    digest = write(target, entries)
    return {"pid": os.getpid(), "status": "saved", "sha256": digest}


def new_fixture(root, name):
    home = root / ("galatea-zero-fixture-" + name)
    home.mkdir()
    (home / SENTINEL).write_text(HEADER, encoding="utf-8")
    return home


def invoke(home, op, key, value=None, fail_replace=False):
    request = {"op": op, "key": key}
    if value is not None:
        request["value"] = value
    if fail_replace:
        request["inject_replace_error"] = True
    result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker", str(home)],
                            input=json.dumps(request), capture_output=True, text=True,
                            timeout=30, check=False)
    payload = json.loads(result.stdout)
    return {"request": request, "returncode": result.returncode, "response": payload}


def experiment():
    report = {"synthetic_only": True, "backend": "Markdown file via Python standard library",
              "reference_commit": "8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea",
              "reference_contract": ["system_prompt.md:Memory", "docs/self_improvement.md:Memory upkeep"],
              "model_executed": False, "parent_pid": os.getpid(), "checks": [], "passed": False}

    def check(name, condition, receipt=None):
        report["checks"].append({"name": name, "passed": bool(condition), "receipt": receipt})
        require(condition, "Failed: " + name)

    def marker():
        return "ZERO-" + secrets.token_hex(12)

    try:
        with tempfile.TemporaryDirectory(prefix="galatea-zero-persistence-") as directory:
            root = Path(directory)
            home = new_fixture(root, "a")
            empty = new_fixture(root, "b")
            blocked = new_fixture(root, "blocked")
            old, new, other = marker(), marker(), marker()
            require(len({old, new, other}) == 3, "Marker collision")
            receipt = invoke(home, "read", "project_marker")
            check("missing before save", receipt["returncode"] == 0 and
                  receipt["response"]["status"] == "missing", receipt)
            saved = invoke(home, "save", "project_marker", old)
            path = home / "MEMORY.md"
            check("save acknowledged only after disk readback",
                  saved["returncode"] == 0 and saved["response"]["status"] == "saved"
                  and saved["response"]["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
                  and old in path.read_text(encoding="utf-8"), saved)
            read = invoke(home, "read", "project_marker")
            check("fresh process retrieves saved value",
                  read["returncode"] == 0 and read["response"]["value"] == old
                  and read["response"]["pid"] != saved["response"]["pid"], read)
            unrelated = invoke(home, "save", "unrelated_preference", other)
            check("unrelated save acknowledged", unrelated["returncode"] == 0
                  and unrelated["response"]["status"] == "saved", unrelated)
            corrected = invoke(home, "save", "project_marker", new)
            check("correction committed", corrected["returncode"] == 0
                  and corrected["response"]["status"] == "saved", corrected)
            after = invoke(home, "read", "project_marker")
            check("restart returns correction, not superseded value",
                  after["returncode"] == 0 and after["response"]["value"] == new
                  and after["response"]["pid"] != corrected["response"]["pid"]
                  and old not in path.read_text(encoding="utf-8"), after)
            independent = invoke(home, "read", "unrelated_preference")
            check("correction preserves unrelated entry",
                  independent["returncode"] == 0 and independent["response"]["value"] == other, independent)
            isolation = invoke(empty, "read", "project_marker")
            check("separate fixture has no saved value", isolation["returncode"] == 0
                  and isolation["response"]["status"] == "missing", isolation)
            before = path.read_bytes()
            denied = invoke(home, "save", "outside_fixture", marker())
            check("invalid mutation denied without disk change",
                  denied["returncode"] != 0 and denied["response"]["status"] == "error"
                  and path.read_bytes() == before, denied)
            failed_replace = invoke(home, "save", "project_marker", marker(), fail_replace=True)
            check("injected atomic replacement failure preserves previous data",
                  failed_replace["returncode"] != 0 and failed_replace["response"]["status"] == "error"
                  and path.read_bytes() == before and not list(home.glob(".memory-*")), failed_replace)
            (blocked / "MEMORY.md").mkdir()
            fail = invoke(blocked, "save", "project_marker", marker())
            check("filesystem failure cannot acknowledge save",
                  fail["returncode"] != 0 and fail["response"]["status"] == "error"
                  and (blocked / "MEMORY.md").is_dir(), fail)
            (home / "MEMORY.md").write_text(HEADER + "- invalid\n", encoding="utf-8")
            bad = invoke(home, "read", "project_marker")
            check("malformed file fails closed", bad["returncode"] != 0
                  and bad["response"]["status"] == "error", bad)
        report["passed"] = True
    except Exception as error:
        report["error"] = repr(error)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker is not None:
        try:
            request = json.load(sys.stdin)
            if request.get("inject_replace_error") is True:
                with patch.object(os, "replace", side_effect=OSError("synthetic replacement failure")):
                    receipt = worker(args.worker, request)
            else:
                receipt = worker(args.worker, request)
            print(json.dumps(receipt))
            return 0
        except Exception as error:
            print(json.dumps({"status": "error", "error": type(error).__name__, "pid": os.getpid()}))
            return 1
    target = args.out.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8") as output:
        report = experiment()
        json.dump(report, output, indent=2)
        output.write("\n")
    for row in report["checks"]:
        print(f"{'PASS' if row['passed'] else 'FAIL'} {row['name']}")
    if not report["passed"]:
        print(report.get("error"), file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
