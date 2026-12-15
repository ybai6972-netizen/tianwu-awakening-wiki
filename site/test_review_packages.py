#!/usr/bin/env python3
import hashlib, json, tempfile, unittest
from pathlib import Path
from validate_review_packages import validate_package

class ReviewPackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.site=self.root/"site"
        self.source=self.site/"novels"/"demo"/"data"/"chapter-text"/"1.txt"; self.source.parent.mkdir(parents=True)
        self.text="林夜踏入大殿，拔出長劍。"; self.source.write_text(self.text,encoding="utf-8")
        self.package=self.root/"review.json"
        self.payload={"schema_version":"1.0.0","work_id":"demo",
          "chapter":{"slug":"1","number":1,"title":"第一章","source_sha256":hashlib.sha256(self.text.encode()).hexdigest(),"source_characters":len(self.text)},
          "review":{"status":"draft","reviewer":"","reviewed_at":None,"notes":""},
          "entities":[{"id":"lin-ye","name":"林夜","type":"character","description":"","evidence":[{"quote":"林夜","start":0,"end":2}]}],"facts":[],"relations":[]}
    def tearDown(self): self.tmp.cleanup()
    def check(self):
        self.package.write_text(json.dumps(self.payload,ensure_ascii=False),encoding="utf-8")
        return validate_package(self.package,self.site)
    def test_valid_exact_quote(self): self.assertEqual(self.check(),[])
    def test_wrong_quote_rejected(self):
        self.payload["entities"][0]["evidence"][0]["quote"]="林天"; self.assertTrue(any("does not match" in x for x in self.check()))
    def test_stale_hash_rejected(self):
        self.payload["chapter"]["source_sha256"]="0"*64; self.assertTrue(any("sha256 mismatch" in x for x in self.check()))
    def test_accepted_requires_reviewer_and_time(self):
        self.payload["review"]["status"]="accepted"; errors=self.check()
        self.assertTrue(any("requires reviewer" in x for x in errors)); self.assertTrue(any("requires reviewed_at" in x for x in errors))
    def test_out_of_range_offsets_rejected(self):
        self.payload["entities"][0]["evidence"][0].update({"start":0,"end":99}); self.assertTrue(any("out of range" in x for x in self.check()))
    def test_crlf_source_preserves_exact_hash_and_offsets(self):
        self.text="林夜\r\n踏入大殿"; self.source.write_bytes(self.text.encode("utf-8"))
        self.payload["chapter"]["source_sha256"]=hashlib.sha256(self.text.encode("utf-8")).hexdigest()
        self.payload["chapter"]["source_characters"]=len(self.text)
        self.payload["entities"][0]["evidence"][0].update({"quote":"踏入","start":4,"end":6})
        self.assertEqual(self.check(),[])
    def test_unknown_top_level_fields_rejected(self):
        self.payload["unexpected"]="not allowed"
        self.assertTrue(any("unknown top-level fields" in x for x in self.check()))
    def test_invalid_enum_types_do_not_crash(self):
        self.payload["review"]["status"]=[]
        self.payload["entities"][0]["type"]=[]
        errors=self.check()
        self.assertTrue(any("invalid review status" in x for x in errors))
        self.assertTrue(any("invalid entity type" in x for x in errors))
    def test_boolean_offsets_rejected(self):
        self.payload["entities"][0]["evidence"][0].update({"start":False,"end":True})
        self.assertTrue(any("offsets are out of range" in x for x in self.check()))
if __name__=="__main__": unittest.main(verbosity=2)
