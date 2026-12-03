#!/usr/bin/env python3
"""Build a Typewise 4.4.50 resource patch using the built-in Workman slot."""
from __future__ import annotations
import argparse, json, zipfile
from pathlib import Path

MAP = {
    "q":"ض","w":"ص","e":"ث","r":"ق","t":"ف","y":"غ","u":"ع","i":"ه","o":"خ","p":"ح",
    "a":"ش","s":"س","d":"ي","f":"ب","g":"ل","h":"ا","j":"ت","k":"ن","l":"م",
    "z":"ئ","x":"ء","c":"ؤ","v":"ر","b":"لا","n":"ى","m":"ة",
}
LAYOUT_PATH = "assets/keyboard_layouts/workman.json"
JS_PATHS = (
    "assets/public/5654-es2015.e705a7ffbbbc6f1fb1d7.js",
    "assets/public/5654-es5.e705a7ffbbbc6f1fb1d7.js",
)
I18N_PATH = "assets/public/assets/i18n/en.json"
OLD_LABEL, NEW_LABEL = "Workman (Pro)", "Arabic QWERTY (Pro)"

def transform_layout(source):
    out = json.loads(json.dumps(source, ensure_ascii=False))
    changed = 0
    def walk(node):
        nonlocal changed
        if isinstance(node, dict):
            for key, value in list(node.items()):
                if key in ("content", "tap") and isinstance(value, str) and value in MAP:
                    node[key] = MAP[value]
                    changed += 1
                else:
                    walk(value)
        elif isinstance(node, list):
            for value in node: walk(value)
    walk(out)
    return out, changed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_apk", type=Path)
    ap.add_argument("output_apk", type=Path)
    args = ap.parse_args()
    if not args.input_apk.is_file(): raise SystemExit(f"APK not found: {args.input_apk}")
    with zipfile.ZipFile(args.input_apk, "r") as src:
        names = set(src.namelist())
        required = {"assets/keyboard_layouts/qwerty.json", LAYOUT_PATH, *JS_PATHS, I18N_PATH}
        missing = sorted(required - names)
        if missing: raise SystemExit("APK is missing: " + ", ".join(missing))
        qwerty = json.loads(src.read("assets/keyboard_layouts/qwerty.json"))
        arabic, count = transform_layout(qwerty)
        if count < 100: raise SystemExit(f"Unexpectedly few mapped values: {count}")
        if set(arabic.get("layout", {})) != {"hexagon_legacy", "hexagon", "rectangle"}:
            raise SystemExit("Unexpected QWERTY layout schema")
        changed_js = {}
        for path in JS_PATHS:
            text = src.read(path).decode("utf-8")
            if OLD_LABEL not in text: raise SystemExit(f"Expected label not found in {path}")
            changed_js[path] = text.replace(OLD_LABEL, NEW_LABEL)
        i18n = json.loads(src.read(I18N_PATH))
        hint = "settings.settings_advanced_settings.force_keyboard_layout.hint"
        if hint not in i18n or "Workman" not in i18n[hint]:
            raise SystemExit("Expected English layout hint not found")
        i18n[hint] = i18n[hint].replace("Workman", "Arabic QWERTY")
        args.output_apk.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.output_apk, "w") as dst:
            for info in src.infolist():
                name, upper = info.filename, info.filename.upper()
                leaf = upper.rsplit("/", 1)[-1]
                if upper.startswith("META-INF/") and (leaf == "MANIFEST.MF" or leaf.endswith((".SF",".RSA",".DSA",".EC"))):
                    continue
                if name == LAYOUT_PATH:
                    data = json.dumps(arabic, ensure_ascii=False, separators=(",",":")).encode()
                elif name in changed_js: data = changed_js[name].encode()
                elif name == I18N_PATH: data = json.dumps(i18n, ensure_ascii=False, separators=(",",":")).encode()
                else: data = src.read(name)
                dst.writestr(info, data)
    with zipfile.ZipFile(args.output_apk, "r") as out:
        bad = out.testzip()
        if bad: raise SystemExit(f"ZIP CRC check failed: {bad}")
        if json.loads(out.read("assets/keyboard_layouts/qwerty.json")) != qwerty:
            raise SystemExit("Stock QWERTY resource changed unexpectedly")
        for path in JS_PATHS:
            if NEW_LABEL not in out.read(path).decode("utf-8"):
                raise SystemExit(f"Arabic label missing in {path}")
    print(f"Built {args.output_apk}; mapped values={count}; stock QWERTY unchanged.")

if __name__ == "__main__": main()
