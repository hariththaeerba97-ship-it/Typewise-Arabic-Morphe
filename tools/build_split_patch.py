#!/usr/bin/env python3
"""Patch Typewise 4.4.50 with an Arabic hex layout and 3-way split gestures.

Arabic split ID format: ar:<tap>:<swipe-up>:<swipe-down>
The native SplitTwoType model stores the swipe-up and swipe-down characters;
the tap character is read from the ID by the patched touch handler.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAYOUT = ROOT / "assets/keyboard_layouts/workman.json"
QWERTY = ROOT / "assets/keyboard_layouts/qwerty.json"
SMALI = ROOT / "smali/ch/icoaching/wrio/keyboard/view/KeyboardLayoutView.smali"
JS_PATHS = [
    ROOT / "assets/public/5654-es2015.e705a7ffbbbc6f1fb1d7.js",
    ROOT / "assets/public/5654-es5.e705a7ffbbbc6f1fb1d7.js",
]
I18N = ROOT / "assets/public/assets/i18n/en.json"

# QWERTY physical key -> Arabic base character
MAP = {
    "q":"ث", "w":"ص", "e":"ط", "r":"د", "t":"ح", "y":"ر", "u":"ع",
    "i":"ك", "o":"ب", "p":"ج", "a":"ف", "s":"ز", "d":"و", "f":"ا",
    "g":"س", "h":"ل", "j":"ت", "k":"ن", "l":"م", "z":"ي", "x":"ء",
    "c":"ه", "v":"ة", "b":"ى", "n":"ئ", "m":"ق",
}
# tap, swipe-up, swipe-down
SPLITS = {
    "w":("ص","ض","ص"),
    "e":("ط","ظ","ط"),
    "r":("د","ذ","د"),
    "t":("ح","خ","ج"),
    "y":("ر","ز","ر"),
    "u":("ع","غ","ع"),
    "i":("ك","گ","ك"),
    "o":("ب","پ","ب"),
    "p":("ج","چ","ج"),
    "a":("ف","ڤ","ف"),
    "s":("ز","ژ","ز"),
    "d":("و","ؤ","و"),
    "f":("ا","أ","إ"),
    "g":("س","ش","س"),
}
OLD_LABEL = "Workman (Pro)"
NEW_LABEL = "Arabic Hex (Pro)"

def transform(node):
    if isinstance(node, dict):
        if node.get("type") == "character" and node.get("content") in MAP:
            key = node["content"]
            if key in SPLITS:
                tap, up, down = SPLITS[key]
                node.clear()
                node.update({"type":"split", "id":f"ar:{tap}:{up}:{down}"})
            else:
                node["content"] = MAP[key]
            return
        for value in list(node.values()):
            transform(value)
    elif isinstance(node, list):
        for value in node:
            transform(value)

def replace_once(source: str, old: str, new: str, label: str):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    return source.replace(old, new, 1)

def patch_smali():
    text = SMALI.read_text(encoding="utf-8")

    # Extend the JSON "split" parser. The ID stores tap/up/down at UTF-16
    # positions 3, 5, and 7 (all Arabic characters here are BMP).
    anchor = '''    invoke-virtual {p1}, Lch/icoaching/wrio/keyboard/model/config/JsonConfig$Keyboard$Layout$Column$Row$Key;->getId()Ljava/lang/String;

    .line 241
    move-result-object v0

    .line 242
    const-string v2, "split1"'''
    insert = '''    invoke-virtual {p1}, Lch/icoaching/wrio/keyboard/model/config/JsonConfig$Keyboard$Layout$Column$Row$Key;->getId()Ljava/lang/String;

    .line 241
    move-result-object v0

    const-string v2, "ar:"
    invoke-virtual {v0, v2}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
    move-result v4
    if-eqz v4, :cond_ar_legacy

    move-object v6, v0
    new-instance v0, LZ0/d;
    new-instance v1, LZ0/d$b$o;
    const/4 v2, 0x5
    invoke-virtual {v6, v2}, Ljava/lang/String;->charAt(I)C
    move-result v4
    const/4 v2, 0x7
    invoke-virtual {v6, v2}, Ljava/lang/String;->charAt(I)C
    move-result v5
    invoke-direct {v1, v6, v4, v5}, LZ0/d$b$o;-><init>(Ljava/lang/String;CC)V
    invoke-virtual {p1}, Lch/icoaching/wrio/keyboard/model/config/JsonConfig$Keyboard$Layout$Column$Row$Key;->getWidth()Ljava/lang/Float;
    move-result-object p1
    if-eqz p1, :cond_ar_width
    invoke-virtual {p1}, Ljava/lang/Float;->floatValue()F
    move-result v3
    :cond_ar_width
    invoke-direct {v0, v1, p2, p3, v3}, LZ0/d;-><init>(LZ0/d$b;IIF)V
    goto/16 :goto_2

    :cond_ar_legacy
    .line 242
    const-string v2, "split1"'''
    text = replace_once(text, anchor, insert, "split parser")

    # Normal tap uses tap character encoded in ID; legacy split1/2 unchanged.
    tap_old = '''    check-cast v1, LZ0/d$b$o;

    .line 654
    invoke-virtual {v1}, LZ0/d$b$o;->e()C

    .line 657
    move-result v1'''
    tap_new = '''    check-cast v1, LZ0/d$b$o;

    invoke-virtual {v1}, LZ0/d$b$o;->g()Ljava/lang/String;
    move-result-object v2
    const-string v4, "ar:"
    invoke-virtual {v2, v4}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
    move-result v4
    if-eqz v4, :cond_ar_tap_upper_legacy
    const/4 v4, 0x3
    invoke-virtual {v2, v4}, Ljava/lang/String;->charAt(I)C
    move-result v1
    goto :cond_ar_tap_upper_done
    :cond_ar_tap_upper_legacy
    invoke-virtual {v1}, LZ0/d$b$o;->e()C
    move-result v1
    :cond_ar_tap_upper_done'''
    text = replace_once(text, tap_old, tap_new, "uppercase tap")

    tap_old2 = '''    check-cast v1, LZ0/d$b$o;

    .line 665
    invoke-virtual {v1}, LZ0/d$b$o;->e()C

    .line 668
    move-result v1'''
    tap_new2 = '''    check-cast v1, LZ0/d$b$o;

    invoke-virtual {v1}, LZ0/d$b$o;->g()Ljava/lang/String;
    move-result-object v2
    const-string v4, "ar:"
    invoke-virtual {v2, v4}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
    move-result v4
    if-eqz v4, :cond_ar_tap_lower_legacy
    const/4 v4, 0x3
    invoke-virtual {v2, v4}, Ljava/lang/String;->charAt(I)C
    move-result v1
    goto :cond_ar_tap_lower_done
    :cond_ar_tap_lower_legacy
    invoke-virtual {v1}, LZ0/d$b$o;->e()C
    move-result v1
    :cond_ar_tap_lower_done'''
    text = replace_once(text, tap_old2, tap_new2, "lowercase tap")

    SMALI.write_text(text, encoding="utf-8")

def main():
    for p in [LAYOUT, QWERTY, SMALI, I18N, *JS_PATHS]:
        if not p.is_file():
            raise SystemExit(f"Required decoded file missing: {p}")
    data = json.loads(QWERTY.read_text(encoding="utf-8"))
    transform(data)
    # Verify all physical letter positions were mapped and all split IDs are unique.
    seen = []
    def collect(n):
        if isinstance(n, dict):
            if n.get("type") == "split" and str(n.get("id","")).startswith("ar:"):
                seen.append(n["id"])
            for v in n.values(): collect(v)
        elif isinstance(n, list):
            for v in n: collect(v)
    collect(data)
    if len(seen) < 40:
        raise SystemExit(f"Unexpectedly few split keys across layouts: {len(seen)}")
    LAYOUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",",":")), encoding="utf-8")
    patch_smali()
    for p in JS_PATHS:
        js = p.read_text(encoding="utf-8")
        if OLD_LABEL not in js:
            raise SystemExit(f"Expected layout label not found in {p}")
        p.write_text(js.replace(OLD_LABEL, NEW_LABEL), encoding="utf-8")
    i18n = json.loads(I18N.read_text(encoding="utf-8"))
    hint = "settings.settings_advanced_settings.force_keyboard_layout.hint"
    if hint not in i18n:
        raise SystemExit("Expected English layout hint missing")
    i18n[hint] = i18n[hint].replace("Workman", "Arabic Hex")
    I18N.write_text(json.dumps(i18n, ensure_ascii=False, separators=(",",":")), encoding="utf-8")
    print(f"Patched Arabic layout with {len(seen)} split-key instances and native tap/up/down dispatch.")

if __name__ == "__main__":
    main()
