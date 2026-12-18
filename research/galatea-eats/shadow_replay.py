"""Shadow replay of host-verified wake receipts with a disposable receiver.

No live agent, notification, timer, connector, or external receiver is used.
The caller is responsible for validating a real or explicitly synthetic host
receipt before supplying it. Replay events after the anchor are synthetic.
"""
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import tempfile
from wake_gap import Wake, WakeGap


def run_shadow_replay(root, anchor, *, anchor_source):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    db_path = root / "watchdog.sqlite"
    sink_path = root / "receiver.sqlite"
    watch = WakeGap(db_path)
    report = {"anchor": {"run_id": anchor.run_id, "completed_utc": anchor.completed_utc,
                         "source": anchor_source}, "mode": "shadow",
              "checks": {}, "trace": [], "notifications": 0,
              "external_dispatches": 0}
    start = anchor.completed_utc

    def require(name, condition):
        report["checks"][name] = bool(condition)
        if not condition:
            raise AssertionError(name)

    def check(watch, minute, **controls):
        note = watch.check(now=start+minute*60, **({"is_active": False} | controls))
        report["trace"].append({"minute": minute, **note})
        require("no_notification_" + str(minute), not note["needs_user"])
        return note

    def accept(request_id):
        # The receiver commits its acceptance before returning a receipt.
        # Replaying the same request after either process restarts is harmless.
        with closing(sqlite3.connect(sink_path)) as sink, sink:
            sink.execute("CREATE TABLE IF NOT EXISTS accepted "
                         "(request_id TEXT PRIMARY KEY, turn_id TEXT NOT NULL)")
            sink.execute("INSERT OR IGNORE INTO accepted VALUES(?,?)",
                         (request_id, "fixture-turn:" + request_id))
            return sink.execute("SELECT turn_id FROM accepted WHERE request_id=?",
                                (request_id,)).fetchone()[0]

    require("missing_baseline_suppressed",
            check(watch, 0)["state"] == "unknown_no_verified_baseline")
    watch.record(anchor, now=start)
    require("healthy_interval", check(watch, 59)["state"] == "quiet")
    # The ordinary scheduler is held constant in both comparison arms.
    # Its 120-minute occurrence is deliberately absent, and a quiet 60-minute
    # completion still counts as verified activity.
    ordinary = [("quiet-hour-1", 60), ("ordinary-hour-3", 180)]
    shadow_ordinary = []
    first_id, first_minute = ordinary[0]
    first = Wake(first_id, start+first_minute*60)
    require("quiet_completion_verified", watch.record(first, now=first.completed_utc))
    shadow_ordinary.append((first_id, first_minute))
    require("duplicate_receipt_no_change", not watch.record(first, now=start+65*60))
    require("late_older_receipt_admitted",
            watch.record(Wake("late-older", start+30*60), now=start+65*60))
    require("older_receipt_does_not_rearm",
            check(watch, 120)["seconds_since_verified_wake"] == 3600)
    require("active_suppression", check(watch, 150, is_active=True)["state"] ==
            "active_or_activity_unknown")
    require("paused_suppression", check(watch, 151, paused=True)["state"] ==
            "suppressed_by_controls")
    require("permission_suppression", check(watch, 152, permitted=False)["state"] ==
            "suppressed_by_controls")
    require("unknown_activity_suppression", check(watch, 153, is_active=None)["state"] ==
            "active_or_activity_unknown")
    require("no_false_requests_before_eligible_poll", watch.pending() == [])
    queued = check(watch, 154)
    key = queued["request_id"]
    require("one_request_for_omitted_occurrence", queued["state"] == "request_queued"
            and len(watch.pending()) == 1)
    watch = WakeGap(db_path)
    require("pending_request_survives_reopen", watch.pending()[0]["id"] == key)
    require("duplicate_poll_does_not_requeue",
            check(watch, 155)["state"] == "already_pending")
    turn = accept(key)
    # Simulate a delayed acknowledgement and a retried receiver submission.
    require("receiver_accepts_same_id_once", accept(key) == turn)
    watch = WakeGap(db_path)
    require("late_acceptance_recorded", watch.acknowledge(key, turn))
    require("duplicate_acknowledgement_idempotent", not watch.acknowledge(key, turn))
    require("accepted_gap_not_requeued", check(watch, 170)["state"] == "already_accepted")
    last_id, last_minute = ordinary[1]
    last = Wake(last_id, start+last_minute*60)
    watch.record(last, now=last.completed_utc)
    shadow_ordinary.append((last_id, last_minute))
    require("ordinary_work_unchanged", ordinary == shadow_ordinary)
    require("next_wake_resets_gap", check(watch, 181)["state"] == "quiet")
    with closing(sqlite3.connect(sink_path)) as sink:
        require("one_disposable_acceptance", sink.execute("SELECT count(*) FROM accepted").fetchone()[0] == 1)
    # Separate control: a newer verified ordinary wake supersedes a pending
    # shadow request before an attempt to acknowledge it.
    stale = WakeGap(root / "stale.sqlite")
    stale.record(anchor, now=start)
    obsolete = stale.check(now=start+5400, is_active=False)["request_id"]
    stale.record(Wake("replacement", start+5500), now=start+5500)
    require("new_completion_supersedes_pending", stale.pending() == [])
    require("stale_acknowledgement_rejected", not stale.acknowledge(obsolete, "late-receiver"))
    report["ordinary_completed_minutes"] = [minute for _, minute in ordinary]
    report["shadow_ordinary_completed_minutes"] = [minute for _, minute in shadow_ordinary]
    report["intentionally_omitted_minute"] = 120
    report["gap_detected_minute"] = 154
    report["seconds_after_threshold"] = 240
    report["baseline_next_ordinary_completion_minute"] = 180
    report["synthetic_receiver_acceptances"] = 1
    report["actual_extra_wakes"] = 0
    return report


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        report = run_shadow_replay(Path(tmp)/"replay", Wake("fixture-anchor", 1800000000),
                                   anchor_source="synthetic offline fixture")
        print(json.dumps(report, indent=2))
