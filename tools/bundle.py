#!/usr/bin/env python3
"""Unpack / repack the __bundler/template island of index.html.

  python3 tools/bundle.py unpack   # index.html -> build/template.html
  python3 tools/bundle.py inject   # src/*.html -> their marker blocks in build/template.html
  python3 tools/bundle.py pack     # build/template.html -> index.html
"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "build" / "template.html"
PAT = re.compile(r'(<script type="__bundler/template"[^>]*>)(.*?)(</script>)', re.S)

def inject():
    """Replace each <!-- name:start ... --> ... <!-- name:end --> block with src/name.html.
    A block the template does not have yet is added before </head>."""
    tpl = OUT.read_text(encoding="utf-8")
    for src in sorted((ROOT / "src").glob("*.html")):
        name, block = src.stem, src.read_text(encoding="utf-8").strip()
        pat = re.compile(r"<!-- %s:start.*?<!-- %s:end -->" % (name, name), re.S)
        if pat.search(tpl):
            tpl = pat.sub(lambda m: block, tpl, count=1)
        else:
            tpl = tpl.replace("</head>", block + "\n</head>", 1)
        print("injected", src.name)
    OUT.write_text(tpl, encoding="utf-8")

def main():
    doc = SRC.read_text(encoding="utf-8")
    m = PAT.search(doc)
    if not m:
        sys.exit("template island not found")
    if sys.argv[1:] == ["unpack"]:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(json.loads(m.group(2)), encoding="utf-8")
        print("wrote", OUT)
    elif sys.argv[1:] == ["inject"]:
        inject()
    elif sys.argv[1:] == ["pack"]:
        payload = json.dumps(OUT.read_text(encoding="utf-8"), ensure_ascii=False)
        payload = payload.replace("</", "<\\/")
        SRC.write_text(doc[:m.start(2)] + payload + doc[m.end(2):], encoding="utf-8")
        print("packed", len(payload), "bytes")
    else:
        sys.exit(__doc__)
main()
