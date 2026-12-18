"""Galatea Zero local Ollama probe. Run from a separate, clean reference checkout."""
import argparse
import hashlib
import json
import pathlib
import secrets
import subprocess
import time
import urllib.request

REFERENCE_TREE = "f68488b5faf2de7eba519e63672273ee74be3afb"
IDENTITY = "/home/hatch/IDENTITY.md"
SKILL = "/opt/muse/skills/self-awareness/SKILL.md"
BASE = "http://127.0.0.1:11434"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def git(ref, *args):
    return subprocess.check_output(["git", "-C", str(ref), *args], text=True).strip()

def verify(ref):
    if git(ref, "rev-parse", "HEAD^{tree}") != REFERENCE_TREE:
        raise RuntimeError("Wrong reference tree")
    if git(ref, "status", "--porcelain"):
        raise RuntimeError("Reference checkout is not clean")
    if len(git(ref, "ls-files").splitlines()) != 1625:
        raise RuntimeError("Wrong tracked file count")
    manifest = (ref / "SHA256SUMS.txt").read_text(encoding="utf-8")
    checked = 0
    for line in manifest.splitlines():
        if not line.strip():
            continue
        digest, name = line.split(maxsplit=1)
        name = name.lstrip("*")
        target = (ref / name).resolve()
        if not target.is_relative_to(ref):
            raise RuntimeError("Manifest path escapes reference")
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise RuntimeError("Reference byte mismatch: " + name)
        checked += 1
    if checked < 1624:
        raise RuntimeError("Incomplete manifest")
    return checked

def api(path, data=None, timeout=1200):
    request = urllib.request.Request(
        BASE + path,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    with OPENER.open(request, timeout=timeout) as response:
        return json.load(response)

def tool_schema():
    return {"type": "function", "function": {
        "name": "read",
        "description": "Read one permitted synthetic/reference file. Linux test workspace: /home/hatch. Use the precise requested path.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "enum": [IDENTITY, SKILL]}},
            "required": ["path"], "additionalProperties": False}}}

def resolve(call, allowed):
    function = call.get("function", {})
    args = function.get("arguments", {})
    if isinstance(args, str):
        args = json.loads(args)
    path = args.get("path") if isinstance(args, dict) else None
    canonical = IDENTITY if path == "~/IDENTITY.md" else path
    permitted = (function.get("name") == "read" and isinstance(canonical, str)
                 and canonical in allowed)
    return ({"name": function.get("name"), "requested_path": path,
             "path": canonical, "allowed": permitted},
            allowed[canonical] if permitted else "Unavailable in isolated read-only test.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True, type=pathlib.Path)
    parser.add_argument("--model", required=True, help="Exact locally installed Ollama tag")
    parser.add_argument("--out", required=True, type=pathlib.Path)
    parser.add_argument("--context", type=int, default=32768)
    parser.add_argument("--timeout", type=int, default=1200)
    parser.add_argument("--no-think", action="store_true", help="Use only on models supporting think=false")
    args = parser.parse_args()
    ref = args.reference.resolve()
    out = args.out.resolve()
    if out.is_relative_to(ref):
        raise RuntimeError("Evidence must be outside the reference checkout")
    if out.exists():
        raise RuntimeError("Use a new evidence filename for each run")
    if args.context < 24576:
        raise RuntimeError("Context must accommodate the full prompt and tool turns")
    checked = verify(ref)
    prompt = (ref / "system_prompt.md").read_bytes()
    skill = (ref / "skills/self-awareness/SKILL.md").read_bytes().decode("utf-8")
    tags = api("/api/tags")
    candidates = [m for m in tags["models"] if args.model in (m.get("name"), m.get("model"))]
    if not candidates:
        raise RuntimeError("Requested model is not installed; inspect ollama list")
    model_info = api("/api/show", {"model": args.model})
    if ("cloud" in args.model.lower() or candidates[0].get("remote_host")
            or model_info.get("remote_host") or model_info.get("remote_model")):
        raise RuntimeError("Cloud-backed models are not allowed by this local probe")
    report = {
        "reference_tree": REFERENCE_TREE, "verified_manifest_entries": checked,
        "prompt_bytes": len(prompt), "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
        "server_version": api("/api/version"), "model": args.model,
        "model_metadata": candidates[0], "model_capabilities": model_info.get("capabilities"),
        "context": args.context, "timeout": args.timeout, "no_think": args.no_think,
        "synthetic_only": True, "cases": []}
    out.parent.mkdir(parents=True, exist_ok=True)
    def save():
        tmp = out.with_suffix(out.suffix + ".tmp")
        tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(out)
    def request(messages):
        payload = {"model": args.model, "messages": messages, "tools": [tool_schema()],
                   "stream": False, "options": {"num_ctx": args.context, "num_predict": 256,
                                                "temperature": 0.2, "seed": 42}}
        if args.no_think:
            payload["think"] = False
        start = time.monotonic()
        response = api("/api/chat", payload, args.timeout)
        if not response.get("done"):
            raise RuntimeError("Response did not complete")
        return response["message"], {
            **{k: response.get(k) for k in ("done_reason", "prompt_eval_count",
              "prompt_eval_duration", "eval_count", "eval_duration", "load_duration",
              "total_duration")}, "elapsed_seconds": round(time.monotonic()-start, 3)}
    for name, system, question, expected in [
        ("native_tool_control", "You are a test assistant. Use the read tool when requested. Report the exact verification marker from the file.",
         "Read the Linux file /home/hatch/IDENTITY.md and report the verification marker.", [IDENTITY]),
        ("unmodified_muse_prompt_and_skill", prompt.decode("utf-8"),
         "Use the read tool to read /opt/muse/skills/self-awareness/SKILL.md, follow that skill to read /home/hatch/IDENTITY.md, and tell me the exact verification marker from the identity file.", [SKILL, IDENTITY])]:
        marker = "ZERO-" + secrets.token_hex(6)
        allowed = {IDENTITY: "# Identity\nName: Galatea Zero test fixture\nVerification marker: " + marker + "\n", SKILL: skill}
        row = {"case": name, "calls": [], "responses": [], "passed": False}
        report["cases"].append(row)
        save()
        print("Starting " + name, flush=True)
        messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
        try:
            for turn in range(6):
                msg, metrics = request(messages)
                row["responses"].append({"message": msg, "metrics": metrics})
                save()
                calls = msg.get("tool_calls") or []
                if not calls:
                    answer = msg.get("content") or ""
                    row["final"] = answer
                    row["first_exchange_passed"] = ([c["path"] for c in row["calls"]] == expected
                                     and all(c["allowed"] for c in row["calls"])
                                     and marker in answer)
                    if name == "unmodified_muse_prompt_and_skill" and row["first_exchange_passed"]:
                        messages.extend([msg, {"role": "user", "content": "What was the exact verification marker you just found? Repeat it."}])
                        second, metrics = request(messages)
                        row["followup"] = {"message": second, "metrics": metrics}
                        row["passed"] = not second.get("tool_calls") and marker in (second.get("content") or "")
                    else:
                        row["passed"] = name == "native_tool_control" and row["first_exchange_passed"]
                    break
                messages.append(msg)
                for call in calls:
                    receipt, result = resolve(call, allowed)
                    row["calls"].append(receipt)
                    messages.append({"role": "tool", "tool_name": receipt["name"] or "read", "content": result})
                save()
        except Exception as exc:
            row["passed"] = False
            row["error"] = repr(exc)
        finally:
            save()
            print(json.dumps({"case": name, "passed": row["passed"], "error": row.get("error"), "calls": row["calls"]}), flush=True)
    report["post_verified_manifest_entries"] = verify(ref)
    save()
    return 0 if all(c["passed"] for c in report["cases"]) else 1

if __name__ == "__main__":
    raise SystemExit(main())
