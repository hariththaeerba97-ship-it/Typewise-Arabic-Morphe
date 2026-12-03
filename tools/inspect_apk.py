#!/usr/bin/env python3
"""Inspect Typewise APK resources and frontend gates relevant to custom layouts."""
import json
import re
import sys
import zipfile
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: inspect_apk.py Typewise.apk")
    apk = Path(sys.argv[1])
    with zipfile.ZipFile(apk) as z:
        names = set(z.namelist())
        layouts = sorted(n for n in names if n.startswith("assets/keyboard_layouts/") and n.endswith(".json"))
        langs = json.loads(z.read("assets/languages.json"))
        dex = b"\n".join(z.read(n) for n in names if re.fullmatch(r"classes(?:[0-9]+)?\.dex", n))
        refs = sorted(set(re.findall(rb"keyboard_layouts/[a-z_]+\.json", dex)))
        js_names = sorted(n for n in names if re.fullmatch(r"assets/public/(?:main|[0-9]+)-es(?:2015|5)\.[a-f0-9]+\.js", n))
        js_text = "\n".join(z.read(n).decode("utf-8", "ignore") for n in js_names)
        print(f"APK: {apk.name} bytes: {apk.stat().st_size} entries: {len(names)}")
        print(f"Layout JSONs: {len(layouts)}")
        for name in layouts:
            print("  ", name)
        available = langs.get("available_languages", [])
        print("Arabic language listed:", "ar" in available)
        print("Arabic model present:", "assets/csv/ar.v1.bin" in names)
        print("Literal DEX layout paths:")
        for path in refs:
            print("  ", path.decode("ascii"))
        print("Frontend custom-layout selector tokens:")
        for token in (b'"qwerty"', b'"qwertz"', b'"azerty"', b'"dvorak"', b'"colemak"', b'"neo2"', b'"workman"'):
            print(f"  {token.decode()}: {js_text.encode().count(token)} occurrences")
        marker = "getKeyboardLayout(t=!1)"
        pos = js_text.find(marker)
        print("Frontend getKeyboardLayout allowlist context:")
        if pos >= 0:
            print("  ", js_text[pos:pos + 900])
        else:
            print("  not found in selected bundles")
        print("Caution: frontend allowlists and native DEX/resource handling are separate gates.")
        print("A JSON-only addition is not yet proven selectable or runtime-safe.")


if __name__ == "__main__":
    main()
