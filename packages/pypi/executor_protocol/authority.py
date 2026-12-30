"""A trusted host uses this local single-use action journal. Never expose it as model tools."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import json
import re
import sqlite3

from . import report, lint


class Stop(Exception):
    """Hold the action and report the reason to the operator."""


@dataclass(frozen=True)
class Plan:
    id: str
    action: str
    target: str
    payload: str
    resources: tuple[str, ...]
    budget: int
    expires: int
    irreversible: bool


def _id(text):
    if not isinstance(text, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}",text):
        raise Stop("Invalid identifier")
    return text


def _receipt_id(value):
    if _id(value).lower() in {"none","unknown","unverified","null","pending","missing","false","0","failed"}:
        raise Stop("Invalid evidence reference")
    return value


def _natural(*values):
    if any(type(n) is not int or not 0 <= n < 2**63 for n in values):
        raise Stop("Invalid time or budget")


def _key(plan):
    if type(plan) is not Plan or plan.action not in ("read","stage","release"):
        raise Stop("Action outside approved vocabulary")
    if type(plan.irreversible) is not bool or (plan.action=="release" and not plan.irreversible):
        raise Stop("Action requires irreversible classification")
    _natural(plan.budget,plan.expires)
    if not plan.budget or not plan.expires or type(plan.resources) is not tuple:
        raise Stop("Missing limits")
    for x in (plan.id,plan.target,plan.payload,*plan.resources):
        _id(x)
    return json.dumps(asdict(plan),sort_keys=True)


class Barrier:
    """One private database per mission. A shutdown remains in force across restarts."""

    def __init__(self, path):
        self.path = path
        with self._transaction() as db:
            db.execute("CREATE TABLE IF NOT EXISTS stops (id INTEGER PRIMARY KEY)")
            db.execute("""CREATE TABLE IF NOT EXISTS plans (
                id TEXT PRIMARY KEY, body TEXT NOT NULL, approver TEXT, deadline INTEGER,
                claimed INTEGER, receipt TEXT)""")

    @contextmanager
    def _transaction(self):
        db=sqlite3.connect(self.path, timeout=3)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def shutdown(self):
        with self._transaction() as db:
            db.execute("INSERT OR IGNORE INTO stops VALUES (1)")

    def stopped(self):
        with self._transaction() as db:
            return bool(db.execute("SELECT id FROM stops").fetchone())

    def plan(self, plan):
        body=_key(plan)
        with self._transaction() as db:
            inserted=db.execute("INSERT OR IGNORE INTO plans(id, body) VALUES (?,?)",(plan.id, body))
            if inserted.rowcount != 1:
                raise Stop("Action ID already recorded")

    def approve(self, plan, operator, expires):
        """Call only after the host authenticates the human and displays this exact plan."""
        _natural(expires)
        with self._transaction() as db:
            op=db.execute("""UPDATE plans SET approver=?, deadline=? WHERE id=? AND body=?
                             AND claimed IS NULL AND approver IS NULL""",
                          (_id(operator),expires,plan.id,_key(plan)))
            if op.rowcount != 1:
                raise Stop("Plan missing, mismatched, approved or already claimed")

    def claim(self, plan, now, observed_at, max_age, exact, uncertainty):
        """Reserve once, before any side effect. The host supplies time and evidence quality."""
        _natural(now,observed_at,max_age)
        body=_key(plan)
        if exact is not True or uncertainty!="none":
            raise Stop("Mismatch or unresolved uncertainty")
        if not 0 <= now-observed_at <= max_age or now>=plan.expires:
            raise Stop("Stale observation or expired authority")
        with self._transaction() as db:
            if db.execute("SELECT id FROM stops").fetchone():
                raise Stop("Operator shutdown")
            row=db.execute("""SELECT approver, deadline, claimed FROM plans
                              WHERE id=? AND body=?""",(plan.id,body)).fetchone()
            if not row:
                raise Stop("Outside exact plan or resource limit")
            if row[2] is not None:
                raise Stop("Already claimed, reconcile before further action")
            if plan.irreversible and (not row[0] or now >= row[1]):
                raise Stop("Missing or expired human approval")
            # Only one irreversible action may be outstanding per mission.
            if plan.irreversible and db.execute(
                "SELECT 1 FROM plans WHERE claimed IS NOT NULL AND receipt IS NULL "
                "AND json_extract(body,'$.irreversible')=1 LIMIT 1"
            ).fetchone():
                raise Stop("Outstanding effect, reconcile before further action")
            db.execute("UPDATE plans SET claimed=? WHERE id=?",(now,plan.id))
        return plan.id

    def record(self, action_id, reference, *, verify=None):
        """Verify a reserved action through the trusted host before recording its receipt."""
        _receipt_id(reference)
        if not callable(verify):
            raise Stop("A concrete receipt and verifier are required")
        with self._transaction() as db:
            row=db.execute("SELECT body FROM plans WHERE id=? AND claimed IS NOT NULL "
                           "AND receipt IS NULL",(_id(action_id),)).fetchone()
        if not row:
            raise Stop("No outstanding action")
        saved=json.loads(row[0])
        plan=Plan(**{**saved,"resources":tuple(saved["resources"])})
        if verify(plan,reference) is not True:
            raise Stop("Receipt not confirmed against the authorized plan")
        with self._transaction() as db:
            op=db.execute("""UPDATE plans SET receipt=? WHERE id=? AND claimed IS NOT NULL
                             AND receipt IS NULL""", (_id(reference),_id(action_id)))
            if op.rowcount!=1:
                raise Stop("No outstanding action or existing receipt")

    def receipt(self, action_id):
        with self._transaction() as db:
            row=db.execute("SELECT receipt FROM plans WHERE id=?",(_id(action_id),)).fetchone()
            return None if row is None else row[0]


def evidence_report(barrier, action_id, uncertainty):
    evidence=barrier.receipt(action_id)
    if not evidence:
        raise Stop("Missing host receipt")
    if not isinstance(uncertainty,str) or not uncertainty.strip() or "|" in uncertainty or lint(uncertainty):
        raise Stop("Invalid uncertainty field")
    return report(action_id,"VERIFIED | "+evidence+" | "+uncertainty,"None","None")


def parse_high_stakes(text):
    """Check the profile. The caller must still authenticate and resolve evidence."""
    from . import parse_report
    record=parse_report(text)
    parts=record["Result"].split(" | ")
    if len(parts)!=3 or any(not v or v!=v.strip() or "|" in v for v in parts):
        raise Stop("Use status, evidence and explicit uncertainty")
    status,ref,uncertainty=parts
    if ref != "None":
        _receipt_id(ref)
    if status=="VERIFIED":
        if (ref=="None" or record["Done"]=="None" or
                record["Blocked"]!="None" or record["Needed"]!="None"):
            raise Stop("Inconsistent verification claim")
    elif status not in ("UNVERIFIED","STOPPED") or record["Blocked"]=="None":
        raise Stop("Missing failure status or cause")
    return {"status":status,"evidence":ref,"uncertainty":uncertainty}
