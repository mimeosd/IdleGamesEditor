#!/usr/bin/env python3
"""
Idle Dyson Sphere save decoder.

Format:  "IDB1:" + base64( gzip( Odin Serializer binary ) )

Odin (Sirenix) binary entries are:
    [entry byte][name string (if Named*)][value]
Strings are: [encoding byte: 0=ASCII 1=UTF16LE][int32 char count][chars]

Usage (Windows: use `python`, not `python3`):
    python ids_save.py decode save.txt out.json
"""
import sys, json, gzip, base64, struct

# Odin BinaryEntryType
(INVALID, NAMED_START_REF, UNNAMED_START_REF, NAMED_START_STRUCT,
 UNNAMED_START_STRUCT, END_OF_NODE, START_OF_ARRAY, END_OF_ARRAY,
 PRIMITIVE_ARRAY, NAMED_INTERNAL_REF, UNNAMED_INTERNAL_REF,
 NAMED_EXT_REF_INDEX, UNNAMED_EXT_REF_INDEX, NAMED_EXT_REF_GUID,
 UNNAMED_EXT_REF_GUID, NAMED_SBYTE, UNNAMED_SBYTE, NAMED_BYTE,
 UNNAMED_BYTE, NAMED_SHORT, UNNAMED_SHORT, NAMED_USHORT, UNNAMED_USHORT,
 NAMED_INT, UNNAMED_INT, NAMED_UINT, UNNAMED_UINT, NAMED_LONG,
 UNNAMED_LONG, NAMED_ULONG, UNNAMED_ULONG, NAMED_FLOAT,
 UNNAMED_FLOAT, NAMED_DOUBLE, UNNAMED_DOUBLE, NAMED_DECIMAL,
 UNNAMED_DECIMAL, NAMED_CHAR, UNNAMED_CHAR, NAMED_STRING, UNNAMED_STRING,
 NAMED_GUID, UNNAMED_GUID, NAMED_BOOL, UNNAMED_BOOL, NAMED_NULL,
 UNNAMED_NULL, TYPE_NAME, TYPE_ID, END_OF_STREAM,
 NAMED_EXT_REF_STRING, UNNAMED_EXT_REF_STRING) = range(52)

NAMED = {NAMED_START_REF, NAMED_START_STRUCT, NAMED_INTERNAL_REF,
         NAMED_EXT_REF_INDEX, NAMED_EXT_REF_GUID, NAMED_SBYTE, NAMED_BYTE,
         NAMED_SHORT, NAMED_USHORT, NAMED_INT, NAMED_UINT, NAMED_LONG,
         NAMED_ULONG, NAMED_DECIMAL, NAMED_FLOAT, NAMED_DOUBLE, NAMED_CHAR,
         NAMED_STRING, NAMED_GUID, NAMED_BOOL, NAMED_NULL,
         NAMED_EXT_REF_STRING}

# entry -> (struct format, byte size)
SCALARS = {
    NAMED_SBYTE: ("b", 1), UNNAMED_SBYTE: ("b", 1),
    NAMED_BYTE: ("B", 1),  UNNAMED_BYTE: ("B", 1),
    NAMED_SHORT: ("h", 2), UNNAMED_SHORT: ("h", 2),
    NAMED_USHORT: ("H", 2), UNNAMED_USHORT: ("H", 2),
    NAMED_INT: ("i", 4),   UNNAMED_INT: ("i", 4),
    NAMED_UINT: ("I", 4),  UNNAMED_UINT: ("I", 4),
    NAMED_LONG: ("q", 8),  UNNAMED_LONG: ("q", 8),
    NAMED_ULONG: ("Q", 8), UNNAMED_ULONG: ("Q", 8),
    NAMED_FLOAT: ("f", 4), UNNAMED_FLOAT: ("f", 4),
    NAMED_DOUBLE: ("d", 8), UNNAMED_DOUBLE: ("d", 8),
}


class Reader:
    def __init__(self, buf):
        self.b, self.i = buf, 0

    def byte(self):
        v = self.b[self.i]; self.i += 1; return v

    def take(self, n):
        v = self.b[self.i:self.i + n]; self.i += n; return v

    def i32(self):
        return struct.unpack_from("<i", self.b, self._adv(4))[0]

    def _adv(self, n):
        o = self.i; self.i += n; return o

    def string(self):
        enc = self.byte()
        n = self.i32()
        if enc == 0:
            return self.take(n).decode("ascii", "replace")
        return self.take(n * 2).decode("utf-16-le", "replace")

    def eof(self):
        return self.i >= len(self.b)


def parse_node(r, depth=0):
    """Parse entries until END_OF_NODE / END_OF_ARRAY. Returns dict or list."""
    named, items = {}, []
    while not r.eof():
        e = r.byte()

        if e in (END_OF_NODE, END_OF_ARRAY, END_OF_STREAM):
            break

        name = r.string() if e in NAMED else None

        if e in SCALARS:
            fmt, size = SCALARS[e]
            val = struct.unpack_from("<" + fmt, r.b, r._adv(size))[0]
        elif e in (NAMED_STRING, UNNAMED_STRING):
            val = r.string()
        elif e in (NAMED_BOOL, UNNAMED_BOOL):
            val = bool(r.byte())
        elif e in (NAMED_CHAR, UNNAMED_CHAR):
            val = r.take(2).decode("utf-16-le", "replace")
        elif e in (NAMED_NULL, UNNAMED_NULL):
            val = None
        elif e in (NAMED_DECIMAL, UNNAMED_DECIMAL):
            val = r.take(16).hex()
        elif e in (NAMED_GUID, UNNAMED_GUID):
            val = r.take(16).hex()
        elif e in (NAMED_INTERNAL_REF, UNNAMED_INTERNAL_REF):
            val = {"$ref": r.i32()}
        elif e in (NAMED_EXT_REF_INDEX, UNNAMED_EXT_REF_INDEX):
            val = {"$extref": r.i32()}
        elif e in (NAMED_EXT_REF_STRING, UNNAMED_EXT_REF_STRING):
            val = {"$extref": r.string()}
        elif e in (NAMED_EXT_REF_GUID, UNNAMED_EXT_REF_GUID):
            val = {"$extref": r.take(16).hex()}
        elif e in (NAMED_START_REF, UNNAMED_START_REF,
                   NAMED_START_STRUCT, UNNAMED_START_STRUCT):
            # optional type entry, then (for reference nodes) an id
            save = r.i
            t = r.byte()
            if t == TYPE_NAME:
                r.i32(); r.string()
            elif t == TYPE_ID:
                r.i32()
            else:
                r.i = save
            if e in (NAMED_START_REF, UNNAMED_START_REF):
                r.i32()          # node id
            val = parse_node(r, depth + 1)
        elif e == START_OF_ARRAY:
            length = struct.unpack_from("<q", r.b, r._adv(8))[0]
            val = parse_node(r, depth + 1)
            if isinstance(val, dict) and not val:
                val = []
        elif e == PRIMITIVE_ARRAY:
            esize, count = r.i32(), r.i32()
            val = list(r.take(esize * count))
        elif e == TYPE_NAME:
            r.i32(); r.string(); continue
        elif e == TYPE_ID:
            r.i32(); continue
        else:
            raise ValueError(f"unknown entry {e} at offset {r.i-1}")

        if name is None:
            items.append(val)
        else:
            named[name] = val

    if named and items:
        named["$items"] = items
        return named
    return items if items and not named else named


def decode(path_in, path_out):
    s = open(path_in, encoding="utf-8").read().strip()
    if ":" in s[:12]:
        tag, s = s.split(":", 1)
        print(f"  format tag     : {tag}")
    s = "".join(s.split())
    raw = base64.b64decode(s + "=" * (-len(s) % 4))
    if raw[:3] != b"\x1f\x8b\x08":
        raise SystemExit("not gzip after base64")
    inner = gzip.decompress(raw)
    print(f"  inner binary   : {len(inner)} bytes (Odin Serializer)")
    data = parse_node(Reader(inner))
    json.dump(data, open(path_out, "w", encoding="utf-8"),
              indent=2, ensure_ascii=False, default=str)
    print(f"  wrote {path_out}")
    return data


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] == "decode":
        decode(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
