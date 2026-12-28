#!/usr/bin/env python3
"""Verify v1 asset completeness and the shape/bounds of all navigation indexes."""
from pathlib import Path
import json, struct
ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
def js_json(path, prefix):
    t = path.read_text(encoding="utf-8")
    assert t.startswith(prefix) and t.endswith(";"), path
    return json.loads(t[len(prefix):-1])
data = js_json(A / "data/code.js", "window.BNBC=")
links = js_json(A / "data/overlays.js", "window.BNBC_LINKS=")
n = len(data["pages"])
assert n == 2464 and len(links) == n
assert len(data["parts"]) == 10
assert len(data["sections"]) == 110
assert sum(x["kind"]=="chapter" for x in data["sections"]) == 49
assert sum(x["kind"]=="appendix" for x in data["sections"]) == 61
for section in data["sections"]:
    assert 1 <= section["p"] <= section["end"] <= n
for group in (data["clauses"], data["captions"]):
    for row in group:
        assert 1 <= row[2] <= n and 0 <= row[3] <= 1, row
for i, group in enumerate(links, 1):
    for r in group:
        x,y,w,h = r[:4]
        assert x >= 0 and y >= 0 and w > 0 and h > 0 and x+w <= 1.001 and y+h <= 1.001, (i,r)
def webp(p):
    with p.open("rb") as f:
        head = f.read(12)
    assert head[:4] == b"RIFF" and head[8:12] == b"WEBP", p
    assert struct.unpack_from("<I",head,4)[0]+8 == p.stat().st_size, p
pages = sorted((A/"pages").glob("*.webp"))
assert len(pages) == n
for i,p in enumerate(pages,1):
    assert p.name == f"{i:04}.webp", p
    webp(p)
for name in ["ahmed.webp","soumya.webp"]:
    webp(A/"images"/name)
print(f"PASS: {n} pages, {len(data['sections'])} sections, {len(data['clauses'])} clause records, {len(data['captions'])} caption records, {sum(map(len,links))} overlay links")
