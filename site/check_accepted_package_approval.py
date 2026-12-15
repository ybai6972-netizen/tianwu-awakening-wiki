#!/usr/bin/env python3
"""Require each accepted package reviewer to have an independent APPROVED PR review."""
import json,os,sys,urllib.error,urllib.request
from pathlib import Path

def latest_approvals(reviews,head_sha=None):
 latest={}
 for review in reviews:
  user=(review.get("user") or {}).get("login")
  if not user or not review.get("submitted_at"): continue
  old=latest.get(user)
  if old is None or review["submitted_at"]>old["submitted_at"]: latest[user]=review
 return {user for user,review in latest.items() if review.get("state")=="APPROVED" and (head_sha is None or review.get("commit_id")==head_sha)}

def main():
 repo=os.environ["GITHUB_REPOSITORY"];number=os.environ["PR_NUMBER"];author=os.environ["PR_AUTHOR"]
 token=os.environ["GITHUB_TOKEN"];head_sha=os.environ["PR_HEAD_SHA"];directory=Path(os.environ.get("REVIEW_PACKAGE_DIR","review-packages"))
 accepted=[]
 for path in sorted(directory.rglob("*.json")) if directory.exists() else []:
  pkg=json.loads(path.read_text(encoding="utf-8"))
  if (pkg.get("review") or {}).get("status")=="accepted":
   accepted.append((path,str(pkg["review"].get("reviewer","")).strip()))
 if not accepted:
  print(json.dumps({"status":"passed","accepted_packages":0,"reason":"no accepted package requires PR approval"}));return
 url=f"https://api.github.com/repos/{repo}/pulls/{number}/reviews?per_page=100"
 request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
 try:
  with urllib.request.urlopen(request,timeout=20) as response: reviews=json.loads(response.read().decode("utf-8"))
 except (urllib.error.URLError,urllib.error.HTTPError) as exc: raise SystemExit(f"Unable to verify GitHub PR reviews: {exc}")
 approvals=latest_approvals(reviews,head_sha)-{author}
 failures=[]
 for path,reviewer in accepted:
  if not reviewer: failures.append(f"{path}: accepted reviewer is empty")
  elif reviewer.casefold() not in {name.casefold() for name in approvals}:
   failures.append(f"{path}: reviewer '{reviewer}' has no current independent APPROVED review on this PR")
 if failures: raise SystemExit("\n".join(failures))
 print(json.dumps({"status":"passed","accepted_packages":len(accepted),"independent_approvers":sorted(approvals)}))
if __name__=="__main__":main()
