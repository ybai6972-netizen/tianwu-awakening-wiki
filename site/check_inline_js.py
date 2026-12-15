#!/usr/bin/env python3
from pathlib import Path
import re,subprocess,sys,tempfile
path=Path(sys.argv[1])
html=path.read_text(encoding="utf-8")
scripts=re.findall(r"<script\\b(?![^>]*\\bsrc=)[^>]*>([\\s\\S]*?)</script>",html,re.I)
if not scripts:
 print("No inline scripts found")
 raise SystemExit(0)
for i,source in enumerate(scripts,1):
 with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8",delete=False) as f:
  f.write(source); name=f.name
 result=subprocess.run(["node","--check",name],text=True,capture_output=True)
 if result.returncode:
  print(f"Inline script {i} syntax error in {path}")
  print(result.stderr)
  raise SystemExit(result.returncode)
print(f"JavaScript syntax OK: {len(scripts)} inline script(s) in {path}")
