#!/usr/bin/env python3
"""Extract the exact source PDF text for index_code.py. Run from repository root."""
from pathlib import Path
import fitz
import json, hashlib
f = Path("input/Bangladesh-National-Building-Code-2020-compressed.pdf")
digest = hashlib.sha256(f.read_bytes()).hexdigest()
expected = "a84fa751af19114a422945d41a1639586c1284415b61b69631c80e0743d67eaf"
if digest != expected:
    raise SystemExit("PDF differs from the v1 source; chapter boundaries and reference links must be reviewed before regeneration.")
with fitz.open(f) as doc:
    if len(doc) != 2464:
        raise SystemExit("Unexpected page count")
    Path("raw_pages.json").write_text(json.dumps([p.get_text() for p in doc], ensure_ascii=False), encoding="utf-8")
print("Extracted 2464 pages")
