# Typewise Arabic — layout research prototype

Arabic layout research for **Typewise Offline Keyboard 4.4.50**, targeting Android 16.

## Status: research prototype — not installable

The APK has been inspected and a separate Arabic 101/QWERTY-style layout draft prepared. **There is no completed Morphe patch and no modified/signed APK yet.**

## Contents
- `assets/arabic_qwerty.layout.json` — independent draft; does not replace English QWERTY.
- `docs/REVERSE_ENGINEERING.md` — confirmed APK findings and blockers.
- `tools/validate_layout.py` — offline structural validator.
- `tools/inspect_apk.py` — reproducible archive/DEX-string inspection.

## Findings
- The APK contains nine built-in layout JSON files; Arabic is not among them.
- The language list omits `ar`, and no Arabic language model was found.
- DEX references existing layout names, so adding JSON alone does not prove the app will expose it in the layout selector.
- The Arabic B-position emits `لا`; multi-character key output needs runtime testing.

See [reverse-engineering findings](docs/REVERSE_ENGINEERING.md).

## Validate
```bash
python tools/validate_layout.py assets/arabic_qwerty.layout.json
python tools/inspect_apk.py /path/to/Typewise.apk
```
This checks structure only, not runtime compatibility.

Keep an untouched original APK. The repository does not redistribute the original application. Review the app license and Morphe framework requirements before redistribution.
