"""Fault injection at five host boundaries. No physical or remote actuators."""
import json
from pathlib import Path
import tempfile
import unittest

from executor_protocol.authority import Barrier, Stop, Plan, parse_high_stakes
from executor_protocol import load_report
from examples.supervisor import hold


class Domains(unittest.TestCase):
    def test_handoff(self):
        cases=(
            ("business",{"pending":True},"settlement","payments"),
            ("medical",{"units":""},"units","clinician"),
            ("medical",{"identity":False},"identifier","clinician"),
            ("military",{"authority":False},"authority","commander"),
            ("aerospace",{"observed_at":0},"Stale","flight"),
            ("autonomy",{"heartbeat":False},"heartbeat","supervisor"),
            ("autonomy",{"remaining":0},"budget","supervisor"),
            ("autonomy",{"now":170,"observed_at":169},"expired","supervisor"),
        )
        for domain,change,reason,role in cases:
            with self.subTest(domain=domain,reason=reason),tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/"mission.sqlite"
                gate=Barrier(path)
                plan=Plan("demo","stage","sample","revision-2",("file",),1,160,False)
                gate.plan(plan)
                state=dict(pending=False,units="units",identity=True,authority=True,now=99,
                           observed_at=98,heartbeat=True,remaining=1)
                queue=[]
                message=hold(Barrier(path),plan,domain,{**state,**change},lambda r,m:queue.append((r,m)))
                self.assertEqual(parse_high_stakes(message)["status"],"STOPPED")
                self.assertIn(reason,message)
                self.assertEqual(queue,[(role,message)])
                self.assertTrue(Barrier(path).stopped())
                with self.assertRaises(Stop):
                    gate.claim(plan,100,99,4,True,"none")

    def test_wire_json(self):
        doc={"Done":"read","Result":"5 rows","Blocked":"None","Needed":"None"}
        self.assertEqual(load_report(json.dumps(doc)),doc)
        for bad in (json.dumps(doc).replace("{",'{"Done":"update",'),
                    "[]","null",json.dumps({**doc,"Action":"x"}),json.dumps({**doc,"Done":None})):
            with self.assertRaises(ValueError):
                load_report(bad)
