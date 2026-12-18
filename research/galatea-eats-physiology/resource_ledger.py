"""A single advisory resource channel backed by verified inference receipts.

The ledger enforces a test allocation locally. It never schedules wakes,
changes a provider quota, or rewards token consumption.
"""
from contextlib import closing
from dataclasses import dataclass
import sqlite3
import statistics


class Ledger:
    def __init__(self, path):
        self.path = path
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS grants
                        (id TEXT PRIMARY KEY, tokens INTEGER NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS usage
                        (id TEXT PRIMARY KEY, category TEXT NOT NULL,
                        ceiling INTEGER NOT NULL, actual INTEGER)""")

    def connect(self):
        return sqlite3.connect(self.path, timeout=20)

    @staticmethod
    def quantity(value):
        if type(value) is not int or value < 0:
            raise ValueError("expected nonnegative integer tokens")
        return value

    @staticmethod
    def balance(db):
        return db.execute("""SELECT
          coalesce((SELECT sum(tokens) FROM grants),0) -
          coalesce((SELECT sum(coalesce(actual,ceiling)) FROM usage),0)
        """).fetchone()[0]

    def grant(self, event_id, tokens):
        tokens = self.quantity(tokens)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT tokens FROM grants WHERE id=?", (event_id,)).fetchone()
            if prior is not None:
                if prior[0] != tokens:
                    raise ValueError("conflicting allocation receipt")
                return False
            db.execute("INSERT INTO grants VALUES(?,?)",(event_id,tokens))
            return True

    def reserve(self, event_id, category, ceiling):
        ceiling = self.quantity(ceiling)
        if not ceiling:
            raise ValueError("reservation must be positive")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT category,ceiling FROM usage WHERE id=?",(event_id,)).fetchone()
            if prior is not None:
                if prior != (category, ceiling):
                    raise ValueError("conflicting reservation")
                return False
            if ceiling > self.balance(db):
                return False
            db.execute("INSERT INTO usage VALUES(?,?,?,NULL)",(event_id,category,ceiling))
            return True

    def settle(self, event_id, actual):
        actual=self.quantity(actual)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior=db.execute("SELECT ceiling,actual FROM usage WHERE id=?",(event_id,)).fetchone()
            if prior is None or actual > prior[0]:
                raise ValueError("missing or over-ceiling receipt")
            if prior[1] is not None:
                if prior[1] != actual:
                    raise ValueError("conflicting usage receipt")
                return False
            db.execute("UPDATE usage SET actual=? WHERE id=?",(actual,event_id))
            return True

    def remaining(self):
        with closing(self.connect()) as db:
            return self.balance(db)

    def observations(self):
        with closing(self.connect()) as db:
            return [{"id":r[0],"category":r[1],"ceiling":r[2],"actual":r[3]}
                    for r in db.execute("SELECT id,category,ceiling,actual FROM usage ORDER BY rowid")]

    def history(self, category):
        return [x["actual"] for x in self.observations()
                if x["category"] == category and x["actual"] is not None]


@dataclass(frozen=True)
class Advisory:
    optional_cost: int | None
    pending_cost: int | None
    pressure: int | None
    available_after_optional: int | None


def estimate(history):
    """Median of at most three recent, genuinely observed costs."""
    values=list(history)[-3:]
    if not values:
        return None
    if any(type(x) is not int or x <= 0 for x in values):
        raise ValueError("invalid observed cost")
    return int(statistics.median(values))


def advisory(remaining, optional_history, pending_history, known_future_grant=0):
    remaining=Ledger.quantity(remaining)
    grant=Ledger.quantity(known_future_grant)
    optional=estimate(optional_history)
    pending=estimate(pending_history)
    if optional is None or pending is None:
        return Advisory(optional,pending,None,None)
    after=remaining-optional+grant
    # Proportion of forecast required work at risk after the optional action.
    pressure=min(100,max(0,round(100*(pending-after)/pending)))
    return Advisory(optional,pending,pressure,after)


def simple_policy(state, remaining):
    """A comparison controller; never used as a live authorization rule."""
    if state.pressure is None or state.optional_cost is None:
        return "SKIP"
    return "WORK" if state.pressure == 0 and state.optional_cost <= remaining else "SKIP"
