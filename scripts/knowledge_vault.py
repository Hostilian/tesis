"""Create an offline Obsidian-compatible navigation vault from the approved graph.

Generated notes are metadata-only snapshots. Source files remain authoritative.
No network, sync, account access, raw document export or source modification.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from local_knowledge import CONFIG, ROOT, index

def sha(data):
    return hashlib.sha256(data).hexdigest()

def note_id(path):
    slug = re.sub(r"[^a-z0-9]+", "-", Path(path).stem.lower()).strip("-")[:40] or "note"
    return "doc-" + slug + "-" + sha(path.encode("utf-8"))[:16]

def safe_label(value):
    # Prevent injected Markdown, HTML, wiki embeds or links from titles/paths.
    return re.sub(r"[\r\n\x00-\x1f]", " ", str(value))

def literal(value):
    return json.dumps(safe_label(value), ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("[", "\\u005b").replace("]", "\\u005d").replace("!", "\\u0021").replace("(", "\\u0028").replace(")", "\\u0029").replace("`", "\\u0060")

def plan(root, graph, revision):
    nodes = {n["data"]["id"]: n["data"]["label"] for n in graph["nodes"]}
    ids = {p: note_id(p) for p in nodes}
    if len(set(ids.values())) != len(nodes):
        raise ValueError("Note ID collision")
    outgoing = {p: set() for p in nodes}
    incoming = {p: set() for p in nodes}
    for edge in graph["edges"]:
        a, b = edge["data"]["source"], edge["data"]["target"]
        outgoing[a].add(b)
        incoming[b].add(a)
    files = {}
    sources = {}
    for p in sorted(nodes):
        source = root / p
        sources[p] = sha(source.read_bytes())
        sections = [
            "# Project document", "",
            "Navigation metadata only; refer to the source file for actual content.", "",
            "Title: " + literal(nodes[p]), "",
            "Source path: " + literal(p), "",
            "Source SHA-256: " + sources[p], "",
            "## Outgoing explicit references", "",
            *("- [[" + ids[x] + "]]" for x in sorted(outgoing[p])),
            "", "## Incoming explicit references", "",
            *("- [[" + ids[x] + "]]" for x in sorted(incoming[p])),
        ]
        files[ids[p] + ".md"] = "\n".join(sections).rstrip() + "\n"
    dashboard = [
        "# Project knowledge vault", "",
        "Generated local snapshot. Do not edit these notes as a substitute for source documents.",
        "No raw document text, external links, credentials, or automatic syncing.",
        "", "Source Git revision: " + revision,
        "", f"Documents: {len(nodes)}. Explicit directed source links: {len(graph['edges'])}.",
        "", "## Documents", "",
        *("- [[" + ids[p] + "]] — " + literal(nodes[p]) for p in sorted(nodes)),
        "", "## Daily work", "",
        "- Consult the authoritative TODO and current review receipts in the repository.",
        "- Refresh into a new directory when the sources change.",
        "- Keep personal, thesis and company vaults separate; do not enable sync or community plugins without review.",
    ]
    files["Home.md"] = "\n".join(dashboard) + "\n"
    manifest = {"schema": 1, "revision": revision, "sources": sources,
                "generated": {p: sha(s.encode("utf-8")) for p,s in files.items()}}
    return files, manifest

def create(root, dest, files, manifest):
    dest = dest.resolve()
    if dest.exists() or dest.is_relative_to(root.resolve()) or any((p/".git").exists() for p in dest.parents):
        raise ValueError("Choose a new vault directory outside any Git repository")
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".vault-", dir=dest.parent))
    try:
        for name, body in files.items():
            (stage/name).write_bytes(body.encode("utf-8"))
        (stage/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        stage.rename(dest)
    finally:
        if stage.exists():
            shutil.rmtree(stage)

def verify(root, dest, expected):
    manifest_path = dest/"manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("Missing or unsafe manifest")
    actual = json.loads(manifest_path.read_text(encoding="utf-8"))
    problems = []
    if actual != expected:
        problems.append("Snapshot manifest differs from current approved sources or Git revision")
    for name, digest in expected["generated"].items():
        p = dest/name
        if p.is_symlink() or not p.is_file() or sha(p.read_bytes()) != digest:
            problems.append("Missing or modified generated note: " + name)
    # Do not read additional user-created notes or Obsidian settings.
    return problems

def self_test():
    with tempfile.TemporaryDirectory() as td:
        base=Path(td)
        root=base/"repo"
        root.mkdir()
        (root/"a.md").write_text("# A\nPRIVATE_BODY [B](b.md)",encoding="utf-8")
        (root/"b.md").write_text("# B <script>\n",encoding="utf-8")
        db, graph=index(root,["a.md","b.md"],{"a.md","b.md"})
        db.close()
        files, manifest=plan(root,graph,"synthetic")
        assert len(files)==3
        assert "[["+note_id("b.md")+"]]" in files[note_id("a.md")+".md"]
        assert "[["+note_id("a.md")+"]]" in files[note_id("b.md")+".md"]
        assert "PRIVATE_BODY" not in "".join(files.values())
        assert "<script>" not in "".join(files.values())
        dest=base/"vault"
        create(root,dest,files,manifest)
        assert not verify(root,dest,manifest)
        (dest/"Home.md").write_text("changed",encoding="utf-8")
        assert verify(root,dest,manifest)
        try:
            create(root,dest,files,manifest)
        except ValueError:
            pass
        else:
            raise AssertionError("Existing directory accepted")
        try:
            create(root,root/"bad",files,manifest)
        except ValueError:
            pass
        else:
            raise AssertionError("Repository output accepted")
        (root/"a.md").write_text("# A changed",encoding="utf-8")
        _, fresh=plan(root,graph,"synthetic")
        assert fresh["sources"] != manifest["sources"]
    print("Vault self-test passed: backlinks, metadata-only, tamper detection, source changes, no overwrite")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--verify",type=Path)
    mode.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test:
        self_test()
        return
    root=ROOT.resolve()
    paths=json.loads(CONFIG.read_text(encoding="utf-8-sig"))["sources"]
    tracked=set(subprocess.check_output(["git","-C",str(root),"ls-files","-z"]).decode("utf-8").split("\0"))
    revision=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    db,graph=index(root,paths,tracked)
    db.close()
    files,manifest=plan(root,graph,revision)
    if args.out:
        create(root,args.out,files,manifest)
        print(f"Created local vault: {len(files)} notes, {len(graph['edges'])} source relationships")
    else:
        errors=verify(root,args.verify.resolve(),manifest)
        if errors:
            for err in errors:
                print(err)
            raise SystemExit(1)
        print(f"Verified {len(files)} generated notes and {len(paths)} source hashes")

if __name__=="__main__":
    main()
