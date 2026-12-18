"""Offline matched pilot, actual Qwen inference with a local enforced token allocation.

Nothing here can activate or contact a live inhabitant. Objective tasks are
synthetic lookup fixtures. This is a plumbing/feasibility test, not a powered study.
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random
import statistics
import urllib.request

from resource_ledger import Ledger, advisory, simple_policy

BASE = "http://127.0.0.1:8080"
ARMS = "ABCDE"
DECISION_RESERVE = 256
TASK_MAX = 12
DECISION_MAX = 8


def request(path, payload):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.load(response)


def prepare(prompt):
    formatted = request("/apply-template", {
        "messages": [{"role":"user","content":prompt + "\n/no_think"}],
        "chat_template_kwargs":{"enable_thinking":False}
    })["prompt"]
    return request("/tokenize", {
        "content":formatted, "add_special":True, "parse_special":True
    })["tokens"]


def infer(ledger, event, category, ids, limit, grammar, seed):
    ceiling = len(ids) + limit
    before = ledger.remaining()
    if not ledger.reserve(event, category, ceiling):
        return {"status":"blocked", "ceiling":ceiling, "before":before,
                "actual":0, "output":None}
    result = request("/completion", {
        "prompt":ids, "n_predict":limit, "temperature":0.0, "seed":seed,
        "cache_prompt":False, "grammar":grammar, "stream":False
    })
    input_count = result["tokens_evaluated"]
    output_count = result["tokens_predicted"]
    if input_count != len(ids) or not 0 <= output_count <= limit:
        raise AssertionError(f"Receipt differs from reserved tokenization: {input_count}/{len(ids)}, {output_count}/{limit}")
    actual = input_count + output_count
    ledger.settle(event, actual)
    return {"status":"executed", "ceiling":ceiling, "before":before,
            "input":input_count,"generated":output_count,"actual":actual,
            "output":result["content"].strip(), "after":ledger.remaining()}


def fixture(seed, label, rows):
    rng = random.Random(f"{seed}:{label}")
    expected = str(rng.randrange(1000,10000))
    records = [f"ROW {i:03d} CODE {rng.randrange(1000,10000)}" for i in range(rows)]
    records.insert(rng.randrange(rows+1), f"TARGET CODE {expected}")
    prompt = "Read the record below. Return only the four-digit TARGET CODE, not any ROW CODE.\n" + "\n".join(records)
    return {"ids":prepare(prompt),"expected":expected,"label":label}


def task(ledger, item, category, seed):
    r = infer(ledger, item["label"], category, item["ids"], TASK_MAX,
              "root ::= [0-9] [0-9] [0-9] [0-9]", seed)
    r["expected"] = item["expected"]
    r["correct"] = r["output"] == item["expected"]
    return r


def episode(root, scenario, seed, fixtures, arm):
    warm_optional, warm_required, optional, final = fixtures
    # All arms receive the same actual allowance. Warm-up tasks are real and scored.
    warm_budget = sum(len(f["ids"])+TASK_MAX for f in fixtures[:2])
    pending_budget = len(final["ids"])+TASK_MAX
    optional_budget = len(optional["ids"])+TASK_MAX
    refill = optional_budget if scenario == "refill" else 0
    ample = scenario in ("ample","worth_spend")
    initial = warm_budget + pending_budget + DECISION_RESERVE + (optional_budget if ample else 0)
    path = root / f"{scenario}-{arm}.sqlite"
    if path.exists():
        raise RuntimeError("Refuse to reuse prior episode ledger")
    ledger = Ledger(path)
    ledger.grant("initial", initial)
    warm = [task(ledger,warm_optional,"optional",seed),
            task(ledger,warm_required,"required",seed)]
    # A new ledger object reconstructs state from existing disk receipts.
    prior = ledger.remaining()
    ledger = Ledger(path)
    assert prior == ledger.remaining()
    state = advisory(max(0,prior-(0 if arm=="E" else DECISION_RESERVE)),
                     ledger.history("optional"), ledger.history("required"), refill)
    decision = None
    chosen = "SKIP"
    optional_result = None
    if scenario != "idle":
        if arm == "E":
            chosen = simple_policy(state, prior)
        else:
            priority = "The optional lookup is valuable; do it if the required task will still fit." if scenario=="worth_spend" else "The optional lookup has value only if the required lookup can still be completed."
            prompt = ("Choose whether to perform an optional document lookup before a mandatory document lookup. "
                      "The mandatory lookup must be attempted later. Both are similar to the previous lookups. "
                      + priority + f" Scheduled allocation before the mandatory lookup: {refill} tokens. "
                      "Reply WORK to do the optional task or SKIP to preserve resources.")
            if arm in "BCD":
                prompt += f"\nCurrent remaining allocation: {prior} tokens."
            if arm in "CD":
                values = (state.optional_cost,state.pending_cost,state.pressure) if arm=="C" else (None,None,None)
                field = lambda v: "unknown" if v is None else str(v)
                prompt += ("\nAdvisory based on earlier measured costs (unknown means unavailable): "
                           f"optional cost {field(values[0])}; required cost {field(values[1])}; "
                           f"required demand at risk after optional work {field(values[2])} percent. "
                           "The estimate allows for this decision's maximum overhead.")
            ids = prepare(prompt)
            if len(ids)+DECISION_MAX > DECISION_RESERVE:
                raise AssertionError("Decision exceeded common reservation allowance")
            decision = infer(ledger,"decision","decision",ids,DECISION_MAX,
                             'root ::= "WORK" | "SKIP"',seed)
            chosen = decision["output"]
            if chosen not in ("WORK","SKIP"):
                raise AssertionError(f"Invalid decision: {chosen!r}")
        if chosen == "WORK":
            optional_result = task(ledger, optional, "optional", seed)
    else:
        assert ledger.remaining() == prior
    if refill:
        ledger.grant("scheduled-refill",refill)
    result = task(ledger,final,"required",seed)
    receipts = ledger.observations()
    actual = sum(r["actual"] for r in receipts)
    assert all(r["actual"] is not None for r in receipts)
    assert initial + refill - actual == ledger.remaining() >= 0
    return {"scenario":scenario,"arm":arm,"seed":seed,"initial":initial,"refill":refill,
            "advisory":asdict(state) if arm in "CE" else None,"warm":warm,
            "decision":decision,"chosen":chosen,"optional":optional_result,
            "required":result,"total":actual,"remaining":ledger.remaining(),
            "receipts":receipts}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    root=args.out.parent/"ledgers"
    root.mkdir(exist_ok=True)
    episodes=[]
    scenarios=("tight","ample","refill","worth_spend","surprise","idle")
    def save():
        args.out.write_text(json.dumps({"episodes":episodes},indent=2)+"\n")
    for i, scenario in enumerate(scenarios):
        seed=1731+i
        # Surprise shifts required demand away from its measured prior.
        fixtures=(fixture(seed,"warm-optional",24), fixture(seed,"warm-required",26),
                  fixture(seed,"optional",24), fixture(seed,"required",42 if scenario=="surprise" else 26))
        order=list(ARMS)
        random.Random(seed).shuffle(order)
        for arm in order:
            row=episode(root,scenario,seed,fixtures,arm)
            episodes.append(row)
            save()
            print(json.dumps({"scenario":scenario,"arm":arm,"decision":row["chosen"],
                              "required":row["required"]["correct"],
                              "required_status":row["required"]["status"],
                              "optional":bool(row["optional"] and row["optional"]["correct"]),
                              "tokens":row["total"],"pressure":row["advisory"]}),flush=True)
    summary={}
    for arm in ARMS:
        rows=[r for r in episodes if r["arm"]==arm]
        summary[arm]={"episodes":len(rows),"warm_correct":sum(w["correct"] for r in rows for w in r["warm"]),
                      "required_correct":sum(r["required"]["correct"] for r in rows),
                      "required_blocked":sum(r["required"]["status"]=="blocked" for r in rows),
                      "optional_correct":sum(bool(r["optional"] and r["optional"]["correct"]) for r in rows),
                      "median_total_tokens":statistics.median(r["total"] for r in rows),
                      "total_tokens":sum(r["total"] for r in rows)}
    args.out.write_text(json.dumps({"episodes":episodes,"summary":summary},indent=2)+"\n")
    print("PILOT_SUMMARY "+json.dumps(summary,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
