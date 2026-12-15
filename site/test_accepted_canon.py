#!/usr/bin/env python3
import hashlib,json,tempfile,unittest
from pathlib import Path
from build_accepted_canon import build

class AcceptedCanonTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.site=self.root/"site"
  self.work=self.site/"novels"/"demo";self.source=self.work/"data"/"chapter-text"/"1.txt";self.source.parent.mkdir(parents=True)
  self.text="林夜踏入大殿，拔出長劍。";self.source.write_text(self.text,encoding="utf-8")
  self.packages=self.root/"review-packages"/"demo";self.packages.mkdir(parents=True)
  self.pkg={"schema_version":"1.0.0","work_id":"demo",
   "chapter":{"slug":"1","number":1,"title":"第一章","source_sha256":hashlib.sha256(self.text.encode()).hexdigest(),"source_characters":len(self.text)},
   "review":{"status":"draft","reviewer":"","reviewed_at":None,"notes":""},
   "entities":[{"id":"lin-ye","name":"林夜","type":"character","description":"主角","evidence":[{"quote":"林夜","start":0,"end":2}]}],
   "facts":[],"relations":[]}
  self.path=self.packages/"1.json"
 def tearDown(self):self.tmp.cleanup()
 def write(self):
  self.path.write_text(json.dumps(self.pkg,ensure_ascii=False),encoding="utf-8")
 def test_draft_is_not_published(self):
  self.write();r=build(self.site,self.root/"review-packages")
  self.assertEqual(r["accepted_packages"],0)
  data=json.loads((self.work/"data"/"accepted-canon.json").read_text())
  self.assertEqual(data["counts"]["entities"],0)
 def test_accepted_package_is_published_with_provenance(self):
  self.pkg["review"]={"status":"accepted","reviewer":"reviewer1","reviewed_at":"2026-12-15T10:00:00Z","notes":"verified"}
  self.write();r=build(self.site,self.root/"review-packages")
  self.assertEqual(r["accepted_packages"],1)
  data=json.loads((self.work/"data"/"accepted-canon.json").read_text())
  self.assertEqual(data["entities"][0]["id"],"lin-ye")
  self.assertEqual(data["entities"][0]["evidence"][0]["chapter_slug"],"1")
  self.assertEqual(data["entities"][0]["provenance"]["reviewer"],"reviewer1")\n  self.assertEqual(data["entities"][0]["evidence"][0]["provenance"]["reviewer"],"reviewer1")
 def test_stale_source_blocks_publication(self):
  self.pkg["review"]={"status":"accepted","reviewer":"reviewer1","reviewed_at":"2026-12-15T10:00:00Z","notes":""}
  self.write();self.source.write_text("正文已更動",encoding="utf-8")
  with self.assertRaises(ValueError):build(self.site,self.root/"review-packages")
 def test_relation_requires_accepted_endpoints(self):
  self.pkg["review"]={"status":"accepted","reviewer":"reviewer1","reviewed_at":"2026-12-15T10:00:00Z","notes":""}
  self.pkg["relations"]=[{"id":"rel-1","source_id":"lin-ye","predicate":"師徒","target_id":"missing","certainty":"explicit","evidence":[{"quote":"林夜","start":0,"end":2}]}]
  self.write()
  with self.assertRaisesRegex(ValueError,"endpoints"):build(self.site,self.root/"review-packages")
if __name__=="__main__":unittest.main(verbosity=2)
