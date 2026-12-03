#!/usr/bin/env python3
"""Inspect Typewise APK archive facts relevant to Arabic layout integration."""
import json, re, sys, zipfile
from pathlib import Path

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: inspect_apk.py Typewise.apk")
    apk=Path(sys.argv[1])
    with zipfile.ZipFile(apk) as z:
        names=set(z.namelist())
        layouts=sorted(n for n in names if n.startswith("assets/keyboard_layouts/") and n.endswith(".json"))
        langs=json.loads(z.read("assets/languages.json"))
        dex=b"\n".join(z.read(n) for n in names if re.fullmatch(r"classes(?:[0-9]+)?\\.dex",n))
        refs=sorted(set(re.findall(rb"keyboard_layouts/[a-z_]+\\.json",dex)))
        print("APK:",apk.name,"bytes:",apk.stat().st_size,"entries:",len(names))
        print("Layout JSONs:",len(layouts))
        for n in layouts: print("  ",n)
        available=langs.get("available_languages",[])
        print("Arabic language listed:", "ar" in available)
        print("Arabic model present:", "assets/csv/ar.v1.bin" in names)
        print("Literal DEX layout paths:")
        for p in refs: print("  ",p.decode("ascii"))
        print("Note: absence of a literal DEX path does not prove dynamic loading is impossible.")
if __name__=="__main__": main()
