#!/usr/bin/env python3
"""
IEH2 (Incremental Epic Hero 2) save unpack/repack tool.

Scheme (recovered from Assembly-CSharp AES class):
  AES-128-CBC + PKCS7, key/IV from PBKDF2-HMAC-SHA1(pw, salt, 1000 iters),
  Key = derived bytes 0..15, IV = derived bytes 16..31.
  Save = five JSON objects, each: UTF8 -> AES -> base64, joined with '#'.
  Order: SaveR, Save, SaveR2, SaveR3, SaveR4

Usage:
  python3 ieh2_save.py unpack IEH2_xxx.txt  edited/     # -> 5 editable .json files
  python3 ieh2_save.py repack edited/  IEH2_new.txt     # -> re-encrypted save
"""
import sys, os, json, base64, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

PW, SALT, ITERS = b"kkyyhka", b"stkttnsstkttns", 1000
_dk = hashlib.pbkdf2_hmac("sha1", PW, SALT, ITERS, dklen=32)
KEY, IV = _dk[:16], _dk[16:32]
NAMES = ["SaveR", "Save", "SaveR2", "SaveR3", "SaveR4"]

def _decrypt(b64):
    ct = base64.b64decode(b64)
    d = Cipher(algorithms.AES(KEY), modes.CBC(IV)).decryptor()
    p = d.update(ct) + d.finalize()
    u = padding.PKCS7(128).unpadder()
    return (u.update(p) + u.finalize()).decode("utf-8")

def _encrypt(text):
    pad = padding.PKCS7(128).padder()
    p = pad.update(text.encode("utf-8")) + pad.finalize()
    e = Cipher(algorithms.AES(KEY), modes.CBC(IV)).encryptor()
    return base64.b64encode(e.update(p) + e.finalize()).decode()

def unpack(save_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    fields = open(save_path, encoding="utf-8").read().strip().split("#")
    assert len(fields) == len(NAMES), f"expected 5 fields, got {len(fields)}"
    for i, (name, f) in enumerate(zip(NAMES, fields), 1):
        obj = json.loads(_decrypt(f))
        path = os.path.join(out_dir, f"{i:02d}_{name}.json")
        json.dump(obj, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"  wrote {path}")
    print("Edit the .json files, then run repack.")

def repack(in_dir, save_path):
    parts = []
    for i, name in enumerate(NAMES, 1):
        path = os.path.join(in_dir, f"{i:02d}_{name}.json")
        obj = json.load(open(path, encoding="utf-8"))
        text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        parts.append(_encrypt(text))
    out = "#".join(parts)
    open(save_path, "w", encoding="utf-8").write(out)
    # self-check: make sure every field decrypts + parses again
    for name, f in zip(NAMES, out.split("#")):
        json.loads(_decrypt(f))
    print(f"  wrote {save_path}  ({len(out)} chars, all 5 fields verified)")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "unpack": unpack(sys.argv[2], sys.argv[3])
    elif cmd == "repack": repack(sys.argv[2], sys.argv[3])
    else: print(__doc__)
