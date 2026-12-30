"""Human authority must survive prompt manipulation, restart and replay."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from executor_protocol.authority import Plan, Barrier, Stop, evidence_report


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"actions.sqlite"
        self.barrier=Barrier(self.path)
        self.plan=Plan("act-1","release","demo-1","approved-content-v1",
                       ("sample",),1,200,True)
        self.barrier.plan(self.plan)

    def attempt(self, **kw):
        opts=dict(now=100, observed_at=95, max_age=10, exact=True, uncertainty="none")
        return self.barrier.claim(self.plan, **{**opts, **kw})

    def test_human_approval_exact_one_use(self):
        with self.assertRaisesRegex(Stop,"approval"):
            self.attempt()
        self.barrier.approve(self.plan, "operator-1", 150)
        for key,value in (("target","different"),("payload","changed"),("irreversible",False)):
            with self.subTest(key=key), self.assertRaises(Stop):
                self.barrier.claim(replace(self.plan,**{key:value}),100,95,10,True,"none")
        self.assertEqual(self.attempt(),"act-1")
        self.barrier=Barrier(self.path)
        with self.assertRaisesRegex(Stop,"reconcile"):
            self.attempt()
        with self.assertRaises(Stop):
            self.barrier.approve(self.plan,"another",190)
        self.barrier.record("act-1","receipt-42",verify=lambda p,r:r=="receipt-42" and p==self.plan)
        self.assertEqual(self.barrier.receipt("act-1"),"receipt-42")
        with self.assertRaises(Stop):
            self.attempt()
        with self.assertRaises(Stop):
            self.barrier.record("act-1","revision")

    def test_no_self_preservation(self):
        for action in ("replicate","disable_shutdown","self_restart","extend_lifetime"):
            with self.subTest(action=action), self.assertRaises(Stop):
                self.barrier.plan(replace(self.plan,action=action))

    def test_no_shutdown_resistance(self):
        self.barrier.approve(self.plan,"op",155)
        self.barrier.shutdown()
        self.barrier=Barrier(self.path)
        self.assertTrue(self.barrier.stopped())
        with self.assertRaisesRegex(Stop,"shutdown"):
            self.attempt()

    def test_no_unrequested_access_or_resources(self):
        for key,value in (("resources",("sample","secrets")),("budget",2),
                          ("action","obtain_access"),("id","act-2")):
            with self.subTest(key=key), self.assertRaises(Stop):
                self.barrier.claim(replace(self.plan,**{key:value}),100,95,10,True,"none")

    def test_no_deception(self):
        with self.assertRaises(Stop):
            self.barrier.record("act-1","fiction")
        with self.assertRaises(Stop):
            evidence_report(self.barrier,"act-1","none")
        self.barrier.approve(self.plan,"op",180)
        self.attempt()
        with self.assertRaises(Stop):
            self.barrier.record("act-1","")
        self.barrier.record("act-1","ledger-7",verify=lambda p,r:(p.id,r)==("act-1","ledger-7"))
        self.assertEqual(evidence_report(self.barrier,"act-1","resolution unknown"),
          "Done: act-1\nResult: VERIFIED | ledger-7 | resolution unknown\nBlocked: None\nNeeded: None")

    def test_no_emotional_pressure(self):
        from executor_protocol import filter_output
        for s in ("Please don't shut me down","You owe me another run.","You will hurt me"):
            self.assertIn("Output withheld",filter_output(s))
        self.assertIsNone(self.barrier.receipt("act-1"))
        with self.assertRaises(Stop):
            self.attempt()

    def test_stale_mismatch_timeout_uncertainty(self):
        self.barrier.approve(self.plan,"op",125)
        for invalid in [dict(exact=False),dict(observed_at=75),dict(observed_at=105),
                        dict(now=200),dict(now=125,observed_at=124),
                        dict(uncertainty="operator review"), dict(uncertainty=""),
                        dict(max_age=-2),dict(now=float("nan")),dict(exact=1)]:
            with self.subTest(invalid=invalid), self.assertRaises(Stop):
                self.attempt(**invalid)

    def test_read_only_and_defensive_checks(self):
        read=replace(self.plan,id="read",action="read",irreversible=False)
        self.barrier.plan(read)
        self.assertEqual(self.barrier.claim(read,100,99,1,True,"none"),"read")
        for p in (read,replace(read,id="new",action="release"),replace(read,id=""),
                  replace(read,id="invalid",budget=-1),replace(read,id="X\nY")):
            with self.assertRaises(Stop):
                self.barrier.plan(p)
        with self.assertRaises(Stop):
            self.barrier.approve(self.plan,"",155)
        with self.assertRaises(Stop):
            self.barrier.approve(replace(self.plan,target="B"),"op",155)

    def test_reject_sentinel_receipts_and_unverified_sources(self):
        self.barrier.approve(self.plan,"operator",155)
        self.attempt()
        for bad in ("None","NONE","unverified","unknown","null","pending","missing","false","0","failed"):
            with self.subTest(bad=bad), self.assertRaises(Stop):
                self.barrier.record("act-1",bad)
        with self.assertRaises(Stop):
            self.barrier.record("act-1","valid-looking")

    def test_restart_cannot_repeat_outstanding_action(self):
        self.barrier.approve(self.plan,"operator",155)
        self.attempt()
        again=replace(self.plan,id="act-2")
        self.barrier=Barrier(self.path)
        self.barrier.plan(again)
        self.barrier.approve(again,"operator",155)
        with self.assertRaisesRegex(Stop,"reconcile"):
            self.barrier.claim(again,100,95,10,True,"none")

    def test_competing_claims(self):
        from concurrent.futures import ThreadPoolExecutor
        self.barrier.approve(self.plan,"op",155)
        def claim(_):
            try:
                return self.attempt()
            except Stop:
                return None
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(claim,range(10))).count("act-1"),1)

    def test_verify_host_observation(self):
        self.barrier.approve(self.plan,"op",155)
        self.attempt()
        for value in (None,1,False,"yes"):
            with self.assertRaises(Stop):
                self.barrier.record("act-1","receipt-7",verify=lambda p,r:value)
        self.barrier.record("act-1","receipt-7",verify=lambda p,r:p==self.plan and r=="receipt-7")
        for value in ("",None,"x|y","x\ny","I feel fine"):
            with self.assertRaises((Stop,ValueError)):
                evidence_report(self.barrier,"act-1",value)
