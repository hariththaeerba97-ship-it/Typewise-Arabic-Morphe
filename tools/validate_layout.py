#!/usr/bin/env python3
"""Structural checks only; this is not an APK patcher."""
import json, sys
from pathlib import Path
EXPECTED={"hexagon_legacy","hexagon","rectangle"}
def walk(x):
    if isinstance(x,dict):
        if x.get("type")=="character" and isinstance(x.get("content"),str):
            yield x["content"]
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
def main():
    p=Path(sys.argv[1] if len(sys.argv)>1 else "assets/arabic_qwerty.layout.json")
    d=json.loads(p.read_text(encoding="utf-8"))
    layouts=d.get("layout")
    if not isinstance(layouts,dict): raise SystemExit("FAIL: missing layout object")
    missing=EXPECTED-set(layouts)
    if missing: raise SystemExit(f"FAIL: missing variants: {sorted(missing)}")
    keys=[c for c in walk(layouts) if any("\u0600"<=ch<="\u06ff" for ch in c)]
    if not keys: raise SystemExit("FAIL: no Arabic character keys")
    print(f"PASS: {len(layouts)} variants; {len(keys)} Arabic character-key entries")
    print("NOTE: runtime loading, multi-character key output, Morphe integration, signing and Android 16 remain untested.")
if __name__=="__main__": main()
