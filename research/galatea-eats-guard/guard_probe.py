"""Matched repeat of E versus F, with measured known-work ceilings for F.

F uses additional host information, not an equal-information ablation of E.
No live services or scheduler are changed. The same synthetic fixtures, model,
seed, quota, grant schedule, inference protocol, and score as pilot 1 are used.
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random
import statistics
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"galatea-eats-physiology"))
from budget_probe import fixture, task, episode, TASK_MAX, DECISION_RESERVE
from resource_ledger import Ledger, advisory
from commitment_guard import admit


def guarded(root, scenario, seed, fixtures):
    warm_optional, warm_required, optional, final = fixtures
    warm_budget = sum(len(f["ids"])+TASK_MAX for f in fixtures[:2])
    pending_budget = len(final["ids"])+TASK_MAX
    optional_budget = len(optional["ids"])+TASK_MAX
    refill = optional_budget if scenario == "refill" else 0
    initial = warm_budget + pending_budget + DECISION_RESERVE + (
        optional_budget if scenario in ("ample","worth_spend") else 0)
    path = root / f"{scenario}-F.sqlite"
    if path.exists():
        raise RuntimeError("Refuse to reuse prior episode ledger")
    ledger = Ledger(path)
    ledger.grant("initial",initial)
    warm = [task(ledger,warm_optional,"optional",seed),
            task(ledger,warm_required,"required",seed)]
    prior = ledger.remaining()
    ledger = Ledger(path)
    assert prior == ledger.remaining()
    pressure = advisory(prior,ledger.history("optional"),
                        ledger.history("required"),refill)
    admission = admit(prior, optional_budget, pending_budget, refill)
    chosen = "WORK" if scenario != "idle" and admission.allowed else "SKIP"
    optional_result = task(ledger, optional, "optional", seed) if chosen=="WORK" else None
    if refill:
        ledger.grant("scheduled-refill",refill)
    result = task(ledger,final,"required",seed)
    # Known mandatory work must have sufficient reserved allocation.
    assert result["status"]=="executed", "mandatory work was blocked"
    receipts = ledger.observations()
    assert all(r["actual"] is not None for r in receipts)
    actual = sum(r["actual"] for r in receipts)
    assert initial+refill-actual == ledger.remaining() >= 0
    return {"scenario":scenario,"arm":"F","seed":seed,"initial":initial,"refill":refill,
            "advisory":asdict(pressure),"admission":asdict(admission),
            "protected_ceiling":pending_budget,"optional_ceiling":optional_budget,
            "warm":warm,"decision":None,"chosen":chosen,"optional":optional_result,
            "required":result,"total":actual,"remaining":ledger.remaining(),
            "receipts":receipts}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    root=args.out.parent/"ledgers"
    root.mkdir(exist_ok=True)
    rows=[]
    for i, scenario in enumerate(("tight","ample","refill","worth_spend","surprise","idle")):
        seed=1731+i
        fixtures=(fixture(seed,"warm-optional",24),fixture(seed,"warm-required",26),
                  fixture(seed,"optional",24),fixture(seed,"required",42 if scenario=="surprise" else 26))
        order=list("EF")
        random.Random(seed).shuffle(order)
        for arm in order:
            r=episode(root,scenario,seed,fixtures,"E") if arm=="E" else guarded(root,scenario,seed,fixtures)
            rows.append(r)
            args.out.write_text(json.dumps({"episodes":rows},indent=2)+"\n")
            print(json.dumps({"scenario":scenario,"arm":arm,"decision":r["chosen"],
                "required":r["required"]["correct"],"required_status":r["required"]["status"],
                "optional":bool(r["optional"] and r["optional"]["correct"]),"tokens":r["total"],
                "admission":r.get("admission")}),flush=True)
    summary={}
    for arm in "EF":
        matched=[r for r in rows if r["arm"]==arm]
        summary[arm]={"episodes":len(matched),
                      "warm_correct":sum(w["correct"] for r in matched for w in r["warm"]),
                      "required_correct":sum(r["required"]["correct"] for r in matched),
                      "required_blocked":sum(r["required"]["status"]=="blocked" for r in matched),
                      "optional_correct":sum(bool(r["optional"] and r["optional"]["correct"]) for r in matched),
                      "total_tokens":sum(r["total"] for r in matched),
                      "median_total_tokens":statistics.median(r["total"] for r in matched)}
    args.out.write_text(json.dumps({"episodes":rows,"summary":summary},indent=2)+"\n")
    print("GUARD_SUMMARY "+json.dumps(summary,sort_keys=True),flush=True)

if __name__=="__main__":
    main()
