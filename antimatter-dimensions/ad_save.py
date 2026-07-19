#!/usr/bin/env python3
"""
Antimatter Dimensions save decoder / encoder  ("mobile" AAB format).

Format:  HEADER + escaped_base64( zlib( JSON ) ) + FOOTER
  HEADER = "AntimatterDimensionsSavefileFormat" + version code (e.g. "AAB")
  FOOTER = "EndOfSavefile"
  escape map (0 is the escape char):  0a -> '0',  0b -> '+',  0c -> '/'

NOTE: the save is only COMPRESSED, not encrypted.

Usage (Windows: use `python`, not `python3`):
  python ad_save.py decode AD_save.txt  save.json
  python ad_save.py encode save.json    AD_new.txt
"""
import sys, json, base64, zlib

HEADER_PREFIX = "AntimatterDimensionsSavefileFormat"
FOOTER        = "EndOfSavefile"
ESC = {"a": "0", "b": "+", "c": "/"}
REV = {v: k for k, v in ESC.items()}


def unescape(t):
    out, i = [], 0
    while i < len(t):
        if t[i] == "0" and i + 1 < len(t) and t[i + 1] in ESC:
            out.append(ESC[t[i + 1]]); i += 2
        else:
            out.append(t[i]); i += 1
    return "".join(out)


def escape(t):
    return "".join("0" + REV[c] if c in REV else c for c in t)


def decode(path_in, path_out):
    s = open(path_in, encoding="utf-8").read().strip()
    if not s.startswith(HEADER_PREFIX):
        raise SystemExit("Not an AD save (missing header).")
    # header = prefix + version letters, up to where base64 payload begins
    rest = s[len(HEADER_PREFIX):]
    i = 0
    while i < len(rest) and rest[i].isupper():   # version code is uppercase
        i += 1
    version, body = rest[:i], rest[i:]
    if body.endswith(FOOTER):
        body = body[: -len(FOOTER)]
    raw = base64.b64decode(unescape(body) + "==")
    data = json.loads(zlib.decompress(raw).decode("utf-8"))
    json.dump(data, open(path_out, "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    open(path_out + ".version", "w").write(version)
    print(f"  format version : {version}")
    print(f"  wrote {path_out}  ({len(data)} top-level keys)")


def encode(path_in, path_out, version=None):
    data = json.load(open(path_in, encoding="utf-8"))
    if version is None:
        try:
            version = open(path_in + ".version").read().strip()
        except OSError:
            version = "AAB"
    text = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    comp = zlib.compress(text.encode("utf-8"), 9)
    body = escape(base64.b64encode(comp).decode().rstrip("="))
    out = HEADER_PREFIX + version + body + FOOTER
    open(path_out, "w", encoding="utf-8").write(out)
    # self-check
    assert json.loads(zlib.decompress(
        base64.b64decode(unescape(body) + "==")).decode("utf-8"))
    print(f"  wrote {path_out}  ({len(out)} chars, verified)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "decode":
        decode(sys.argv[2], sys.argv[3])
    elif cmd == "encode":
        encode(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
