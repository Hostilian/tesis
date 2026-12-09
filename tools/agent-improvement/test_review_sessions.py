import datetime as dt,json,tempfile,unittest
from pathlib import Path
from review_sessions import scan
class TestScan(unittest.TestCase):
 def test_scope_and_redaction(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   include=root/"D--CODING-tesis"; include.mkdir()
   other=root/"D--CODING-unrelated"; other.mkdir()
   now=dt.datetime.now(dt.timezone.utc).isoformat()
   old=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=30)).isoformat()
   def row(uuid,text,stamp=now,kind="user"):
    return {"type":kind,"uuid":uuid,"timestamp":stamp,"message":{"role":kind,"content":[{"type":"text","text":text}]}}
   for i in range(2):
    (include/f"{i}.jsonl").write_text(json.dumps(row(f"a{i}","Verify source evidence PRIVATE_SENTINEL"))+"\n"+json.dumps(row("same","Git branch SECRET_SENTINEL"))+"\n"+json.dumps(row("old","design",old))+"\n"+json.dumps(row("a","email",kind="assistant"))+"\n",encoding="utf-8")
   (other/"secret.jsonl").write_text(json.dumps(row("unrelated","email PRIVATE_UNRELATED"))+"\n",encoding="utf-8")
   result=scan(root,"tesis",14); blob=json.dumps(result)
   self.assertEqual(result["files"],2);self.assertEqual(result["messages"],3)
   self.assertEqual(result["candidates"][0]["category"],"evidence")
   self.assertNotIn("PRIVATE_",blob);self.assertNotIn("SECRET_",blob)
   self.assertNotIn("unrelated",blob)
if __name__=="__main__":unittest.main()
