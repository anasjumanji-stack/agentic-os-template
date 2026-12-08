#!/usr/bin/env python3
"""The style library: fingerprints kept by name, to reuse on any later video.

Usage:
    python styles.py list
    python styles.py save _reference/fp/fingerprint.json NAME   (after filling look_notes)
    python styles.py show NAME
    python styles.py delete NAME

Library folder: $MONTAGE_STYLES, else ~/.montage-studio/styles.
A saved style holds numbers and notes only, never the reference's footage or sound.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_common as sc  # noqa: E402
from fingerprint import DEFAULT_LIBRARY, summary  # noqa: E402


def main():
    args = sys.argv[1:]
    lib = DEFAULT_LIBRARY
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd = args[0]
    if cmd == "list":
        names = sorted(f[:-5] for f in os.listdir(lib) if f.endswith(".json")) if os.path.isdir(lib) else []
        if not names:
            print(f"no saved styles yet in {lib}")
        for n in names:
            fp = sc.load_json(os.path.join(lib, n + ".json"))
            notes = "notes filled" if (fp.get("look_notes") or {}).get("filled") else "no notes"
            print(f"{n:<24} {fp['format']['aspect']:<5} {fp['pacing']['label']:<6} "
                  f"avg shot {fp['pacing']['avg_shot_s']}s  {notes}  (from {fp.get('source_file')}, {fp.get('analyzed')})")
    elif cmd == "save" and len(args) == 3:
        src, name = args[1], args[2]
        if not re.fullmatch(r"[A-Za-z0-9_\-؀-ۿ]+", name):
            sys.exit("error: use letters, digits, - or _ in the style name")
        fp = sc.load_json(src)
        if fp.get("schema") != sc.SCHEMA_FINGERPRINT:
            sys.exit(f"error: {src} is not a montage-studio fingerprint")
        fp["name"] = name
        dest = os.path.join(lib, name + ".json")
        sc.save_json(fp, dest)
        print(f"saved {dest}")
    elif cmd == "show" and len(args) == 2:
        path = os.path.join(lib, args[1] + ".json")
        if not os.path.isfile(path):
            sys.exit(f"error: no style named {args[1]}")
        fp = sc.load_json(path)
        print(summary(fp))
        print("notes    " + str({k: v for k, v in (fp.get("look_notes") or {}).items() if v}))
    elif cmd == "delete" and len(args) == 2:
        path = os.path.join(lib, args[1] + ".json")
        if not os.path.isfile(path):
            sys.exit(f"error: no style named {args[1]}")
        os.remove(path)
        print(f"deleted {path}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
