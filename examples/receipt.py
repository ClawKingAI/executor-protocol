"""Read a synthetic file, check the actual bytes and reopen the action journal."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packages/pypi"))
from executor_protocol.authority import Barrier, Plan, evidence_report, parse_high_stakes


def example(directory):
    file=directory/"orders.txt"
    file.write_bytes(b"one\ntwo\n")
    journal=directory/"actions.sqlite"
    gate=Barrier(journal)
    now=int(time())
    action=Plan("read-42","read","orders.txt","two-lines",("orders.txt",),1,now+30,False)
    gate.plan(action)
    gate.claim(action,int(time()),now,5,True,"none")
    observed=file.read_bytes()
    receipt=directory/"readback-42"
    receipt.write_bytes(observed)

    def matches(plan, reference):
        return (plan==action and plan.target==file.name and
                (directory/reference).read_bytes()==file.read_bytes()==b"one\ntwo\n")

    gate.record(action.id,receipt.name,verify=matches)
    result=evidence_report(Barrier(journal),action.id,"none")
    parse_high_stakes(result)
    return result


if __name__=="__main__":
    with TemporaryDirectory() as temp:
        print(example(Path(temp)))
