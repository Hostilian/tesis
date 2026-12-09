"""Offline, allowlisted project knowledge graph. No server, network or raw-history ingestion."""
import argparse
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path(__file__).with_name("local_knowledge_sources.json")
MAX_BYTES = 512_000
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^\s)]+)\)")
HEADING = re.compile(r"^#\s+(.+)$", re.M)
VERSION = "3.35.1"

def index(root, paths, tracked):
    root = root.resolve()
    nodes, edges = [], set()
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE notes USING fts5(path UNINDEXED,title,body)")
    docs = {}
    for rel in paths:
        p = root / rel
        if rel not in tracked or p.suffix.lower() != ".md" or not p.resolve().is_relative_to(root) or p.is_symlink():
            raise ValueError(f"Unapproved source: {rel}")
        if p.stat().st_size > MAX_BYTES:
            raise ValueError(f"Source exceeds limit: {rel}")
        text = p.read_text(encoding="utf-8-sig")
        title = HEADING.search(text)
        title = title.group(1).strip() if title else p.stem
        docs[rel] = text
        nodes.append({"data":{"id":rel,"label":title}})
        db.execute("INSERT INTO notes VALUES(?,?,?)",(rel,title,text))
    for rel, text in docs.items():
        for raw in LINK.findall(text):
            u = urlsplit(raw)
            if u.scheme or u.netloc or not u.path or u.path.startswith(("/", "\\")):
                continue
            p = (root / rel).parent / unquote(u.path)
            p = p.resolve()
            if p.is_relative_to(root):
                target = p.relative_to(root).as_posix()
                if target in docs and target != rel:
                    edges.add((rel,target))
    graph = {"nodes":nodes,"edges":[{"data":{"id":f"edge-{i}","source":a,"target":b}} for i,(a,b) in enumerate(sorted(edges))]}
    return db, graph

def search(db, query):
    # Literal phrase, not raw FTS syntax; no body snippets in console output.
    phrase = '"' + query.replace('"','""') + '"'
    return db.execute("SELECT path,title FROM notes WHERE notes MATCH ? ORDER BY rank LIMIT 20",(phrase,)).fetchall()

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none';">
<title>Local knowledge graph</title><style>
*{box-sizing:border-box}body{margin:0;padding:24px;font:16px/1.5 system-ui,sans-serif;background:#111a20;color:#e7eeed}
h1{font-size:clamp(1.5rem,4vw,2rem);margin:0}p{max-width:70ch;color:#b4c3c6}
main{display:grid;grid-template-columns:minmax(0,1fr) minmax(240px,360px);gap:20px}
#graph{height:65vh;min-height:320px;border:1px solid #53696f;border-radius:8px}
label,input,button{display:block;width:100%;font:inherit}input,button{border:1px solid #53696f;background:#18252b;color:#e7eeed;border-radius:6px;padding:8px}
button{text-align:left;margin:6px 0;overflow-wrap:anywhere;cursor:pointer}button:focus-visible,input:focus-visible{outline:3px solid #f1ce7b}#detail{overflow-wrap:anywhere}
#results{max-height:55vh;overflow:auto}@media(max-width:720px){body{padding:16px}main{grid-template-columns:1fr}#graph{height:48vh}#results{max-height:none}}
</style><body><h1>Local knowledge graph</h1><p>Selected project documents and explicit Markdown links only. Links are navigation aids, not inferred facts. No network access or editing.</p>
<main><div id="graph" aria-label="Document relationship graph"></div><section><label for="filter">Find a document by title or path</label><input id="filter" type="search"><p id="detail" aria-live="polite">Select a document to see its connections.</p><div id="results"></div></section></main>
<script src="cytoscape.min.js"></script><script>
const data=__GRAPH__;
const cy=cytoscape({container:document.getElementById('graph'),elements:[...data.nodes,...data.edges],
style:[{selector:'node',style:{'background-color':'#78dfca','label':'data(label)','font-size':11,'color':'#e7eeed','text-wrap':'wrap','text-max-width':110,'width':16,'height':16}},
{selector:'edge',style:{'width':1,'line-color':'#53696f','target-arrow-color':'#53696f','target-arrow-shape':'triangle','curve-style':'bezier'}},
{selector:':selected',style:{'background-color':'#f1ce7b'}}],layout:{name:'cose',animate:false,randomize:false,padding:30}});
function select(id){const n=cy.getElementById(id);cy.elements().unselect();n.select();document.getElementById('detail').textContent=id+' | '+n.connectedEdges().length+' explicit links';}
function render(){const q=document.getElementById('filter').value.toLowerCase();const box=document.getElementById('results');box.replaceChildren();for(const n of data.nodes){if(!((n.data.label+' '+n.data.id).toLowerCase().includes(q)))continue;const b=document.createElement('button');b.textContent=n.data.label;b.addEventListener('click',()=>select(n.data.id));box.append(b);}}
document.getElementById('filter').addEventListener('input',render);cy.on('tap','node',e=>select(e.target.id()));render();
</script></body></html>"""

def export(root, out, lib, graph):
    out = out.resolve()
    if out.is_relative_to(root.resolve()) or out.exists() or any((parent/".git").exists() for parent in out.parents):
        raise ValueError("Choose a new output directory outside this repository")
    meta = json.loads((lib/"package.json").read_text(encoding="utf-8"))
    if meta.get("name") != "cytoscape" or meta.get("version") != VERSION:
        raise ValueError("Use the pinned Cytoscape package")
    src = lib/"dist/cytoscape.min.js"
    lic = lib/"LICENSE"
    if not lic.exists():
        lic = lib/"LICENSE.md"
    if not src.is_file() or not lic.is_file():
        raise ValueError("Cytoscape library or license missing")
    out.mkdir(parents=True)
    shutil.copyfile(src,out/"cytoscape.min.js")
    shutil.copyfile(lic,out/"CYTOSCAPE-LICENSE")
    payload=json.dumps(graph,ensure_ascii=True).replace("<","\\u003c")
    (out/"index.html").write_text(PAGE.replace("__GRAPH__",payload),encoding="utf-8")
    (out/"graph.json").write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding="utf-8")

def self_test():
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        (root/"a.md").write_text("# A\nsoil evidence [B](b.md) [outside](https://example.com) [unlisted](c.md)",encoding="utf-8")
        (root/"b.md").write_text("# B\nwater [A](a.md)",encoding="utf-8")
        (root/"c.md").write_text("# Hidden",encoding="utf-8")
        db,g=index(root,["a.md","b.md"],{"a.md","b.md","c.md"})
        assert len(g["nodes"])==2 and len(g["edges"])==2
        assert search(db,"soil evidence")==[("a.md","A")]
        assert not search(db,"Hidden")
        try:
            index(root,["c.md"],{"a.md"})
        except ValueError: pass
        else: raise AssertionError("Untracked source accepted")
        db.close()
    print("Synthetic self-test passed: allowlist, graph links and FTS search")

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--query")
    p.add_argument("--out",type=Path)
    p.add_argument("--cytoscape-dir",type=Path)
    a=p.parse_args()
    if a.self_test: self_test(); return
    paths=json.loads(CONFIG.read_text(encoding="utf-8-sig"))["sources"]
    raw=subprocess.check_output(["git","-C",str(ROOT),"ls-files","-z"],text=False)
    tracked=set(raw.decode("utf-8").split("\0"))
    db,g=index(ROOT,paths,tracked)
    print(f"Selected notes: {len(g['nodes'])}; explicit links: {len(g['edges'])}")
    if a.query:
        for path,title in search(db,a.query):
            print(f"{title} | {path}")
    if a.out:
        if not a.cytoscape_dir: p.error("--cytoscape-dir is required with --out")
        export(ROOT,a.out,a.cytoscape_dir,g)
        print("Offline viewer generated outside the repository")
    db.close()

if __name__=="__main__":
    main()
