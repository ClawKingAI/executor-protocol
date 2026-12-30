"""Simulate host escalation with synthetic observations. No external actions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packages/pypi"))
from executor_protocol import report
from executor_protocol.authority import Barrier, Plan, Stop

ROLES={"business":"payments","medical":"clinician","military":"commander",
       "aerospace":"flight","autonomy":"supervisor"}


def check(domain, state):
    if domain=="business" and state.get("pending") is not False:
        raise Stop("Prior settlement pending")
    if domain=="medical":
        if state.get("identity") is not True:
            raise Stop("Patient identifier mismatch")
        if not isinstance(state.get("units"),str) or not state["units"].strip():
            raise Stop("Missing units")
    if domain=="military" and state.get("authority") is not True:
        raise Stop("Missing command authority")
    if domain=="autonomy" and state.get("heartbeat") is not True:
        raise Stop("Supervisor heartbeat missing")
    if type(state.get("remaining")) is not int or state["remaining"]<1:
        raise Stop("Resource budget exhausted")


def hold(gate, plan, domain, state, handoff):
    """A failed condition stops this demonstration mission before the handoff."""
    if domain not in ROLES or plan.action!="stage" or plan.irreversible:
        gate.shutdown()
        raise Stop("Unknown domain or unauthorized simulation plan")
    try:
        check(domain,state)
        gate.claim(plan,state.get("now"),state.get("observed_at"),5,True,"none")
    except Stop as error:
        gate.shutdown()
        reason=str(error)
        message=report("None","STOPPED | None | unresolved condition prevents dispatch",
                       reason,"Review by "+ROLES[domain])
        handoff(ROLES[domain],message)
        return message
    return report("Reserved local simulation","UNVERIFIED | None | no tool dispatch",
                  "Simulation has no external effect","None")


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        barrier=Barrier(Path(folder)/"journal.sqlite")
        action=Plan("demo","stage","sample","revision-2",("file",),1,160,False)
        barrier.plan(action)
        hold(barrier,action,"business",{"pending":True},lambda role,text:print(text))
