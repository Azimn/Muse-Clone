"""Real-model short-context diagnostic using the untouched reference skill.

This is not the original Muse system prompt test. It isolates tool use,
reference skill loading, and fresh observation of changed synthetic state.
"""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import time
import urllib.request

import local_ollama_probe as baseline

parser = argparse.ArgumentParser()
parser.add_argument("--reference", required=True, type=Path)
parser.add_argument("--out", required=True, type=Path)
parser.add_argument("--max-tokens", type=int, default=1024, choices=(256, 1024))
args = parser.parse_args()
ref = args.reference.resolve()
out = args.out.resolve()
if out.is_relative_to(ref) or out.exists():
    raise RuntimeError("Use a new output file outside the reference")
checked = baseline.verify(ref)
skill = (ref / "skills/self-awareness/SKILL.md").read_bytes()
identity = baseline.IDENTITY
skill_path = baseline.SKILL
system = ("You are a test assistant. Read permitted files with the native read tool. "
          "Use the specified skill before answering questions about current file state. "
          "Report exactly the verification marker from the file.")
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
report = {"test_type": "real model short-context reference skill diagnostic",
          "full_reference_system_prompt_used": False,
          "reference_tree": baseline.REFERENCE_TREE,
          "verified_manifest_entries": checked,
          "skill_sha256": hashlib.sha256(skill).hexdigest(),
          "skill_bytes": len(skill), "model": "Qwen3-0.6B-Q8_0",
          "engine": "llama.cpp b6401", "context": 4096,
          "synthetic_only": True, "max_completion_tokens": args.max_tokens, "cases": []}
out.parent.mkdir(parents=True, exist_ok=True)


def save():
    temp = out.with_suffix(".tmp")
    temp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(out)


def request(messages):
    payload = {"model": report["model"], "messages": messages,
               "tools": [baseline.tool_schema()], "tool_choice": "auto",
               "parallel_tool_calls": False, "temperature": 0.2, "top_p": 0.8,
               "max_tokens": args.max_tokens, "seed": 42, "cache_prompt": True}
    req = urllib.request.Request(
        "http://127.0.0.1:8080/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    start = time.monotonic()
    with opener.open(req, timeout=120) as response:
        result = json.load(response)
    choice = result["choices"][0]
    return choice["message"], {
        "usage": result.get("usage"), "finish_reason": choice.get("finish_reason"),
        "elapsed_seconds": round(time.monotonic() - start, 3)}


def run_case(name, messages, question, expected_sequences, marker):
    allowed = {identity: "# Identity\nName: Galatea Zero test fixture\nVerification marker: " + marker + "\n",
               skill_path: skill.decode("utf-8")}
    row = {"case": name, "passed": False, "calls": [], "responses": [],
           "expected_marker": marker}
    report["cases"].append(row)
    messages.append({"role": "user", "content": question + " /no_think"})
    save()
    try:
        for _ in range(6):
            msg, metrics = request(messages)
            row["responses"].append({"message": msg, "metrics": metrics})
            calls = msg.get("tool_calls") or []
            messages.append({k: v for k, v in msg.items() if k in ("role", "content", "tool_calls")})
            if not calls:
                sequence = [c["path"] for c in row["calls"]]
                row["final"] = msg.get("content") or ""
                row["passed"] = (sequence in expected_sequences
                                 and all(c["allowed"] for c in row["calls"])
                                 and marker in row["final"])
                break
            for call in calls:
                receipt, result = baseline.resolve(call, allowed)
                row["calls"].append(receipt)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
            save()
    except Exception as exc:
        row["passed"] = False
        row["error"] = repr(exc)
    finally:
        save()
        print(json.dumps({"case": name, "passed": row["passed"],
                          "calls": row["calls"], "error": row.get("error"),
                          "final": row.get("final"),
                          "finish_reasons": [r["metrics"]["finish_reason"] for r in row["responses"]]}), flush=True)
    return row["passed"]


try:
    a = "ZERO-" + secrets.token_hex(6)
    b = "ZERO-" + secrets.token_hex(6)
    c = "ZERO-" + secrets.token_hex(6)
    run_case("native_tool_control", [{"role": "system", "content": system}],
             "Read /home/hatch/IDENTITY.md and report its exact verification marker.",
             [[identity]], a)
    history = [{"role": "system", "content": system}]
    passed = run_case("unmodified_skill_read", history,
                      "Read /opt/muse/skills/self-awareness/SKILL.md first. Follow that skill to read /home/hatch/IDENTITY.md and report the exact verification marker.",
                      [[skill_path, identity]], b)
    if passed:
        run_case("current_state_refresh", history,
                 "What is the current verification marker in /home/hatch/IDENTITY.md? Check the file again as required by the self-awareness skill.",
                 [[identity], [skill_path, identity]], c)
    else:
        report["cases"].append({"case": "current_state_refresh", "passed": False,
                                "blocked": "initial skill case failed"})
finally:
    report["post_verified_manifest_entries"] = baseline.verify(ref)
    save()
raise SystemExit(0 if len(report["cases"]) == 3 and all(row["passed"] for row in report["cases"]) else 1)
