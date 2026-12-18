"""Offline deterministic wake-gap controller. No scheduler or network I/O."""
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
import sqlite3


@dataclass(frozen=True)
class Wake:
    # These fields must come from a host receipt verified by the caller.
    run_id: str
    completed_utc: int


class WakeGap:
    def __init__(self, file, *, gap=90 * 60):
        if type(gap) is not int or gap <= 0:
            raise ValueError("gap must be positive seconds")
        self.file, self.gap = file, gap
        with closing(sqlite3.connect(file)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS receipt (id TEXT PRIMARY KEY, time INTEGER NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS pager (anchor TEXT PRIMARY KEY, due INTEGER NOT NULL, "
                       "observed INTEGER NOT NULL, state TEXT NOT NULL, consumer TEXT)")

    @staticmethod
    def clock(t):
        if type(t) is not int or not 0 <= t <= 253402300799:
            raise ValueError("expected UTC Unix seconds")
        return t

    @staticmethod
    def utc(t):
        return datetime.fromtimestamp(t, timezone.utc).isoformat()

    def record(self, wake, *, now):
        """Admit verified completions, including genuinely quiet completions."""
        self.clock(now)
        self.clock(wake.completed_utc)
        if not isinstance(wake.run_id, str) or not wake.run_id.strip() or len(wake.run_id) > 128:
            raise ValueError("invalid run id")
        if wake.completed_utc > now:
            raise ValueError("future receipt")
        with closing(sqlite3.connect(self.file)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT time FROM receipt WHERE id=?", (wake.run_id,)).fetchone()
            if prior is not None:
                if prior[0] != wake.completed_utc:
                    raise ValueError("conflicting wake receipt")
                return False
            latest = db.execute("SELECT max(time) FROM receipt").fetchone()[0]
            db.execute("INSERT INTO receipt VALUES(?,?)", (wake.run_id, wake.completed_utc))
            if latest is None or wake.completed_utc > latest:
                db.execute("UPDATE pager SET state='superseded' WHERE state='pending'")
            return True

    def check(self, *, now, is_active=None, paused=False, permitted=True):
        """Queue at most one request per observed gap. Unknown activity abstains."""
        self.clock(now)
        with closing(sqlite3.connect(self.file)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            last = db.execute("SELECT id,time FROM receipt ORDER BY time DESC,rowid ASC LIMIT 1").fetchone()
            def note(state, age=None, request=None):
                return dict(time_utc=self.utc(now), state=state, seconds_since_verified_wake=age,
                            request_id=request, needs_user=False)
            if not last:
                return note("unknown_no_verified_baseline")
            anchor, time = last
            age = now-time
            if age < 0:
                return note("unknown_clock_before_receipt")
            if paused or not permitted:
                return note("suppressed_by_controls", age)
            if age < self.gap:
                return note("quiet", age)
            if is_active is not False:
                return note("active_or_activity_unknown", age)
            row = db.execute("SELECT state FROM pager WHERE anchor=?", (anchor,)).fetchone()
            if row:
                return note("already_"+row[0], age, "wake-gap:"+anchor)
            db.execute("INSERT INTO pager VALUES(?,?,?,'pending',NULL)", (anchor,time+self.gap,now))
            return note("request_queued", age, "wake-gap:"+anchor)

    def pending(self):
        """Read durable requests. Merely reading is not dispatch or recovery."""
        with closing(sqlite3.connect(self.file)) as db:
            return [{"id": "wake-gap:"+a, "due_utc": self.utc(d), "observed_utc": self.utc(t)}
                    for a,d,t in db.execute("SELECT anchor,due,observed FROM pager "
                                           "WHERE state='pending' ORDER BY observed,anchor")]

    def acknowledge(self, request_id, accepted_turn_id):
        """Only call after a verified receiver acceptance, never on a send attempt."""
        if not request_id.startswith("wake-gap:") or not accepted_turn_id:
            raise ValueError("verified acceptance needed")
        anchor=request_id[len("wake-gap:"):]
        with closing(sqlite3.connect(self.file)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT state,consumer FROM pager WHERE anchor=?", (anchor,)).fetchone()
            if row is None or row[0]=="superseded":
                return False
            if row[0]=="accepted":
                if row[1]!=accepted_turn_id:
                    raise ValueError("possible duplicate downstream delivery")
                return False
            db.execute("UPDATE pager SET state='accepted',consumer=? WHERE anchor=?",
                       (accepted_turn_id,anchor))
            return True
