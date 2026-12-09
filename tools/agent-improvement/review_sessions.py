"""Local-only review of explicitly scoped Claude Code session folders.
Outputs counts and generic candidate skill descriptions; never writes prompt text.
No network, no LLM, no repo mutation, no automatic approvals.
"""
import argparse, collections, datetime as dt, json, os, re, tempfile
from pathlib import Path

PATTERNS = {
 "correction": (r"\b(?:wrong|not what i meant|incorrect|redo|do it again|i meant|you missed)\b", "Add a verification checklist; reproduce corrections before proposing a rule."),
 "evidence": (r"\b(?:verify|evidence|source|citation|receipt|audit)\b", "Draft an evidence-verification skill with reproducible commands and uncertainty labels."),
 "repeat_work": (r"\b(?:again|every day|weekly|repeat|automate|every time|each time)\b", "Identify repeatable deterministic steps; draft a dry-run automation with stop conditions."),
 "git": (r"\b(?:commit|push|branch|pull request|merge|repository)\b", "Draft a safe Git checkpoint skill: inspect status, tests, explicit scope, no force push."),
 "design": (r"\b(?:design|layout|screenshot|typography|accessibility|responsive)\b", "Draft a visual QA skill with mobile and desktop screenshots and accessibility checks."),
 "media": (r"\b(?:video|captions|storyboard|remotion|render|whisper)\b", "Draft a local video workflow skill: storyboard, consent, render, QA."),
 "communication": (r"\b(?:draft|email|send|message|reply)\b", "Reinforce draft-only policy; no external communication automation."),
}
SCOPES = {
 "tesis": ("d--coding-tesis", "c--users-hostilian-git-tesis", "c--users-hostilian-documents-github-tesis"),
 "rota": ("d--coding-rota-unica", "c--users-hostilian-git-rota", "c--users-hostilian-documents-rota"),
 "ventura": ("d--coding-venturaatlas", "c--users-hostilian-git-ventura", "d--coding-ventureatlas"),
 "life-index": ("c--users-hostilian-documents-eren-life-index",),
}
def user_text(row):
    if row.get("type") != "user": return ""
    m=row.get("message", {})
    if not isinstance(m,dict) or m.get("role")!="user": return ""
    c=m.get("content")
    if isinstance(c,str): return c
    if isinstance(c,list): return " ".join(x.get("text","") for x in c if isinstance(x,dict) and x.get("type")=="text" and isinstance(x.get("text"),str))
    return ""
def scan(root, scope, days):
    cutoff=dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=days)
    counts=collections.Counter(); session_counts=collections.Counter(); seen=set()
    files=messages=errors=0
    if not root.is_dir(): return {"scope":scope,"files":0,"messages":0,"errors":0,"candidates":[],"status":"history directory unavailable"}
    for folder in root.iterdir():
        if not folder.is_dir() or folder.is_symlink() or not any(folder.name.lower()==p or folder.name.lower().startswith(p+"-") for p in SCOPES[scope]): continue
        for f in folder.glob("*.jsonl"):
            if f.is_symlink() or not f.is_file(): continue
            try:
                if f.stat().st_mtime < cutoff.timestamp(): continue
                files+=1; matched=set()
                with f.open(encoding="utf-8",errors="replace") as stream:
                    for line in stream:
                        try:
                            row=json.loads(line)
                            if not isinstance(row,dict): continue
                            ts=row.get("timestamp")
                            if not isinstance(ts,str): continue
                            date=dt.datetime.fromisoformat(ts.replace("Z","+00:00"))
                            if date.tzinfo is None or date<cutoff: continue
                            if row.get("isMeta") or row.get("isSidechain"): continue
                            value=user_text(row)
                            if not value: continue
                            key=row.get("uuid")
                            if isinstance(key,str):
                                if key in seen: continue
                                seen.add(key)
                            messages+=1
                            for name,(pattern,_) in PATTERNS.items():
                                if re.search(pattern,value,re.I):
                                    counts[name]+=1; matched.add(name)
                        except (ValueError,TypeError,AttributeError): errors+=1
                session_counts.update(matched)
            except OSError: errors+=1
    candidates=[{"category":name,"matching_turns":n,"sessions":session_counts[name],"proposal":PATTERNS[name][1],"review_required":True} for name,n in counts.most_common() if n>=2 and session_counts[name]>=2]
    return {"scope":scope,"files":files,"messages":messages,"errors":errors,"candidates":candidates,"status":"heuristic signals only; not verified mistakes or time savings"}
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--scope",choices=[*SCOPES,"all"],default="all")
    a.add_argument("--days",type=int,default=14)
    a.add_argument("--root",type=Path,default=Path.home()/".claude"/"projects")
    a.add_argument("--output",type=Path,default=Path.home()/".local"/"share"/"agent-improvement"/"reports")
    args=a.parse_args()
    if not 1<=args.days<=90: a.error("days must be 1..90")
    args.output.mkdir(parents=True,exist_ok=True)
    scopes=list(SCOPES) if args.scope=="all" else [args.scope]
    payload={"generated_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"days":args.days,"reports":[scan(args.root,s,args.days) for s in scopes]}
    path=args.output/("review-"+args.scope+".json")
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=args.output,delete=False) as tmp:
        json.dump(payload,tmp,indent=2); tmp.write("\n"); temp=tmp.name
    os.replace(temp,path)
    from draft_candidates import generate
    drafts=generate(payload,args.output/"drafts")
    print("Local aggregate report written. Scopes:",len(scopes),"review-only candidates:",drafts)
if __name__=="__main__": main()
