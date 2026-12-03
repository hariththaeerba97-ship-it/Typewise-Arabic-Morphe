#!/usr/bin/env python3
"""Build a dedicated Arabic hex layout while preserving English QWERTY."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAYOUT = ROOT / "assets/keyboard_layouts/arabic.json"
LANGUAGES = ROOT / "assets/languages.json"
QWERTY = ROOT / "assets/keyboard_layouts/qwerty.json"
SMALI = ROOT / "smali/ch/icoaching/wrio/keyboard/view/KeyboardLayoutView.smali"
MAIN_JS_PATHS = [
    ROOT / "assets/public/main-es2015.a5c821569d0a5ad9e3b8.js",
    ROOT / "assets/public/main-es5.a5c821569d0a5ad9e3b8.js",
]
SETTINGS_JS_PATHS = [
    ROOT / "assets/public/5654-es2015.e705a7ffbbbc6f1fb1d7.js",
    ROOT / "assets/public/5654-es5.e705a7ffbbbc6f1fb1d7.js",
]
EN_TRANSLATIONS = ROOT / "assets/public/assets/i18n/en.json"

# Every Latin physical key maps to an Arabic base character.
MAP = {
    "q":"ث", "w":"ص", "e":"ط", "r":"د", "t":"ح", "y":"ر", "u":"ع",
    "i":"ك", "o":"ب", "p":"ج", "a":"ف", "s":"ز", "d":"و", "f":"ا",
    "g":"س", "h":"ل", "j":"ت", "k":"ن", "l":"م", "z":"ي", "x":"ء",
    "c":"ه", "v":"ة", "b":"ى", "n":"ئ", "m":"ق",
}
# tap, swipe-up, swipe-down
SPLITS = {
    "w":("ص","ض","ص"), "e":("ط","ظ","ط"), "r":("د","ذ","د"),
    "t":("ح","خ","ج"), "y":("ر","ز","ر"), "u":("ع","غ","ع"),
    "i":("ك","گ","ك"), "o":("ب","پ","ب"), "p":("ج","چ","ج"),
    "a":("ف","ڤ","ف"), "s":("ز","ژ","ز"), "d":("و","ؤ","و"),
    "f":("ا","أ","إ"), "g":("س","ش","س"),
}

def transform(node):
    if isinstance(node, dict):
        if node.get("type") == "character":
            value = node.get("content")
            key = value.lower() if isinstance(value, str) else None
            if key in MAP:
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
    for old, new, label in [
('''    check-cast v1, LZ0/d$b$o;

    .line 654
    invoke-virtual {v1}, LZ0/d$b$o;->e()C

    .line 657
    move-result v1''','''    check-cast v1, LZ0/d$b$o;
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
    :cond_ar_tap_upper_done''',"uppercase tap"),
('''    check-cast v1, LZ0/d$b$o;

    .line 665
    invoke-virtual {v1}, LZ0/d$b$o;->e()C

    .line 668
    move-result v1''','''    check-cast v1, LZ0/d$b$o;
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
    :cond_ar_tap_lower_done''',"lowercase tap")]:
        text = replace_once(text, old, new, label)
    SMALI.write_text(text, encoding="utf-8")

def main():
    required = [QWERTY, LANGUAGES, SMALI, EN_TRANSLATIONS, *MAIN_JS_PATHS, *SETTINGS_JS_PATHS]
    for p in required:
        if not p.is_file():
            raise SystemExit(f"Required decoded file missing: {p}")
    # Register Arabic in both language registries: the asset list and the
    # hard-coded GlobalVars.availableLanguages array used by the language picker.
    language_data = json.loads(LANGUAGES.read_text(encoding="utf-8"))
    available = language_data.setdefault("available_languages", [])
    if "ar" not in available:
        available.append("ar")
    LANGUAGES.write_text(json.dumps(language_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    translations = json.loads(EN_TRANSLATIONS.read_text(encoding="utf-8"))
    translations["settings.languages.ar"] = "Arabic"
    EN_TRANSLATIONS.write_text(json.dumps(translations, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    data = json.loads(QWERTY.read_text(encoding="utf-8"))
    transform(data)
    split_ids, latin = [], []
    def collect(n):
        if isinstance(n, dict):
            if n.get("type") == "split" and str(n.get("id","")).startswith("ar:"):
                split_ids.append(n["id"])
            if n.get("type") == "character":
                v=n.get("content")
                if isinstance(v,str) and len(v)==1 and v.lower() in MAP:
                    latin.append(v)
            for v in n.values(): collect(v)
        elif isinstance(n, list):
            for v in n: collect(v)
    collect(data)
    if latin:
        raise SystemExit(f"Unconverted Latin letter keys remain: {latin[:20]}")
    if len(split_ids) < 10:
        raise SystemExit(f"Unexpectedly few Arabic split keys: {len(split_ids)}")
    LAYOUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",",":")), encoding="utf-8")
    patch_smali()

    # The active language chooses its own layout: Arabic gets arabic.json;
    # all other languages retain the user's existing QWERTY/custom choice.
    for p in MAIN_JS_PATHS:
        js=p.read_text(encoding="utf-8")
        old_languages='this.availableLanguages=["af","sq","eu","br","ca","hr","cs","da","nl-be","nl","en","en-gb","et","fi","fil","fr","fr-ca","fr-ch","gl","de","de-ch","hin-en","hu","is","id","ga","it","lv","lt","ms","no","pl","pt","pt-br","ro","sk","sl","sr","es","sv","tr","vi"]'
        new_languages=old_languages[:-1]+',"ar"]'
        js=replace_once(js,old_languages,new_languages,"Arabic language picker registration")
        old='if(["qwerty","qwertz","azerty"].includes(this.globalVars.settings.settings_custom_keyboard_layout))'
        new='if("arabic"===this.globalVars.settings.settings_custom_keyboard_layout)return"arabic";if(["qwerty","qwertz","azerty"].includes(this.globalVars.settings.settings_custom_keyboard_layout))'
        js=replace_once(js,old,new,"Arabic layout selection")
        old_primary='if(t&&["dvorak","colemak","neo2","workman"].includes(this.globalVars.settings.settings_custom_keyboard_layout))'
        new_primary='if((this.globalVars.settings.langs[0]||"").toLowerCase().startsWith("ar"))return"arabic";if(t&&["dvorak","colemak","neo2","workman"].includes(this.globalVars.settings.settings_custom_keyboard_layout))'
        js=replace_once(js,old_primary,new_primary,"Arabic primary-language fallback")
        p.write_text(js,encoding="utf-8")

    # Expose Arabic as a selectable layout in Advanced Settings. Reuse the
    # Workman slot so Angular's compiled template node indexes remain stable.
    for p in SETTINGS_JS_PATHS:
        js=p.read_text(encoding="utf-8")
        js=replace_once(js,'["value","workman"]','["value","arabic"]',"Arabic layout option value")
        js=replace_once(js,'Workman (Pro)','Arabic',"Arabic layout option label")
        p.write_text(js,encoding="utf-8")

    print(f"Created independent Arabic layout: {len(split_ids)} split-key entries; Arabic selectable in Advanced Settings; English QWERTY preserved.")

if __name__ == "__main__":
    main()
