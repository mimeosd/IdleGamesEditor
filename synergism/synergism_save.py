#!/usr/bin/env python3
"""
Synergism save decoder / encoder.

Format: plain base64( JSON )  -- no compression, no encryption.

Usage (Windows: use `python`, not `python3`):
  python synergism_save.py decode Synergism-save.txt  save.json
  python synergism_save.py encode save.json           Synergism-new.txt
"""
import sys, json, base64


def decode(path_in, path_out):
    b64 = "".join(open(path_in, encoding="utf-8").read().split())
    raw = base64.b64decode(b64 + "=" * (-len(b64) % 4))
    data = json.loads(raw.decode("utf-8"))
    json.dump(data, open(path_out, "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print(f"  wrote {path_out}  ({len(data)} top-level keys)")
    for k in ("version", "coins", "quarksThisSingularity", "prestigeCount"):
        if k in data:
            print(f"    {k:24} = {data[k]}")


def encode(path_in, path_out):
    data = json.load(open(path_in, encoding="utf-8"))
    text = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    out = base64.b64encode(text.encode("utf-8")).decode()
    open(path_out, "w", encoding="utf-8").write(out)
    assert json.loads(base64.b64decode(out).decode("utf-8"))   # self-check
    print(f"  wrote {path_out}  ({len(out)} chars, verified)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "decode":
        decode(sys.argv[2], sys.argv[3])
    elif cmd == "encode":
        encode(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
