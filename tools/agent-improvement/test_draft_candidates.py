import json,tempfile,unittest
from pathlib import Path
from draft_candidates import generate
class TestDrafts(unittest.TestCase):
 def test_review_only_and_no_overwrite(self):
  p={"generated_utc":"2026-12-09T12:00:00.000+00:00","reports":[{"scope":"tesis","candidates":[{"category":"git","matching_turns":5,"sessions":2,"proposal":"do not copy this arbitrary string","review_required":True}]}]}
  with tempfile.TemporaryDirectory() as td:
   self.assertEqual(generate(p,td),1)
   f=next(Path(td).rglob("SKILL.md")); self.assertNotIn("do not copy this arbitrary string",f.read_text())
   self.assertIn("DRAFT ONLY",f.read_text())
   self.assertIn("Do not write thesis results",f.read_text())
   spec=json.loads(next(Path(td).rglob("automation-proposal.json")).read_text())
   self.assertTrue(spec["requires_human_approval"]); self.assertIsNone(spec["estimated_savings_minutes"])
   f.write_text("manual edit"); generate(p,td); self.assertEqual(f.read_text(),"manual edit")
if __name__=="__main__":unittest.main()
