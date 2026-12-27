import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).with_name("launch_evidence_probe_2026_12_27.py")
spec=importlib.util.spec_from_file_location("probe",P); m=importlib.util.module_from_spec(spec)
import sys; sys.modules[spec.name]=m; spec.loader.exec_module(m)
class ProbeTests(unittest.TestCase):
 def test_success(self): self.assertEqual(m.run([m.Outcome(200,"ok")])["state"],"success")
 def test_auth_not_retried(self):
  r=m.run([m.Outcome(401),m.Outcome(200,"ok")]); self.assertEqual((r["state"],r["calls"]),("terminal_failure",1))
 def test_one_fallback(self):
  r=m.run([m.Outcome(429),m.Outcome(200,"ok")]); self.assertEqual((r["state"],r["calls"]),("success",2))
 def test_unknown_write_reconciles(self):
  r=m.run([m.Outcome(504)],side_effect=True); self.assertEqual((r["state"],r["calls"]),("needs_reconciliation",1))
 def test_outage_bounded(self): self.assertEqual(m.run([m.Outcome(503),m.Outcome(503)])["calls"],2)
if __name__=="__main__": unittest.main()
