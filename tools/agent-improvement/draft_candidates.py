"""Generate review-only skill and automation drafts from aggregate reports.
No transcript access, no API calls, no activation, no repo mutations.
"""
import json, re
from pathlib import Path
from datetime import datetime
import hashlib

GUIDES={
"communication": ("Draft-only communications","Check the latest authorized evidence and existing draft; prepare one concise draft; verify recipient/account only if applicable; never send, submit, invite or publish.","Review factual claims and check that no send tool was called."),
"git": ("Safe Git checkpoint","Inspect status, branch and upstream; preserve unknown edits; stage an explicit allowlist; run relevant tests; show the staged diff and record actual commit/push receipt. No force pushes, merges or production deploys without approval.","Compare before/after status and verify the exact remote ref."),
"evidence": ("Evidence verification","Separate observed facts, derived results, synthetic examples and unknowns. Verify source, timestamp, exact command and uncertainty; stop if evidence is missing.","Every important claim has a reproducible source or a clear unknown label."),
"repeat_work": ("Repeatable dry-run automation","Select a recurring deterministic task. Define input/output, validation, an idempotency key and stop conditions. Dry-run with synthetic data, compare manual baseline, and request approval before scheduling or side effects.","Prove duplicate execution is safe; record median elapsed time on at least three comparable runs before claiming savings."),
"design": ("Visual quality review","Use existing design system and trusted references. Audit typography, spacing, responsive layout, focus, contrast and semantic labels. Compare desktop and mobile screenshots. Preserve functionality and evidence labels.","Record screenshot dimensions, accessibility checks, exact diff and unresolved issues."),
"media": ("Local storyboard-to-render","Use rights-cleared footage only. Prepare factual summary and storyboard, verify word timestamps, preview crop and person masks, render locally, probe output. Keep media and transcripts out of Git.","Verify output dimensions, duration, audio, captions, and rights; synthetic test does not prove real-footage mask quality."),
"correction": ("Correction capture","Compare a repeated correction signal with current project rules and verified prior decisions. Draft the smallest new rule or regression test; avoid reinterpreting private messages or inventing facts.","Use a synthetic regression case; review the rule against existing instructions and require approval."),
}
def generate(payload, root):
    root=Path(root)
    stamp=re.sub(r"[^0-9T]","",payload["generated_utc"].split(".")[0])
    count=0
    for report in payload["reports"]:
        scope=report["scope"]
        if scope not in {"rota","tesis","ventura","life-index"}: continue
        for item in report["candidates"][:3]:
            cat=item["category"]
            if cat not in GUIDES: continue
            title,workflow,test=GUIDES[cat]
            key=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()[:10]
            dest=root/scope/f"{stamp}-{cat}-{key}"
            dest.mkdir(parents=True,exist_ok=True)
            policy=("Never transmit private farm data or send outward communications." if scope=="rota" else
                    "Do not write thesis results, discussion, or conclusions; use only supervisor-authorized AI scope and public/synthetic demo data." if scope=="tesis" else
                    "Keep private documents and session data local.")
            skill=f"""---
name: candidate-{cat.replace('_','-')}
description: {title}; unapproved draft, review existing skills before activation.
disable-model-invocation: true
---
# {title}
DRAFT ONLY. Evidence: {item['matching_turns']} matching user turns across {item['sessions']} sessions. These are keyword signals, not established failures.
## Workflow
{workflow}
## Validation
{test}
## Boundaries
{policy} No automatic activation, permissions changes, network transfers, or external sends.
## Approval and rollback
Compare existing skills and rules. Approve an exact diff before activation. Roll back by removing only the newly approved file or reverting its specific commit.
"""
            spec={"status":"draft_only","scope":scope,"category":cat,"trigger":"manual review only until approved","inputs":["explicitly selected authorized project context"],"outputs":["local review artifact"],"workflow":workflow,"validation":test,"stop_conditions":["missing authorization","private data exposure risk","conflicting repository rule","unverified input","failed check"],"writes":"none until separately approved","estimated_savings_minutes":None,"baseline":"measure comparable manual and automated runs","rollback":"remove approved automation or revert specific commit","requires_human_approval":True}
            for name,content in [("SKILL.md",skill),("automation-proposal.json",json.dumps(spec,indent=2)+"\n")]:
                try:
                    with (dest/name).open("x",encoding="utf-8") as f: f.write(content)
                except FileExistsError: pass
            count+=1
    return count
