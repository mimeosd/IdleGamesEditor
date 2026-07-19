# Idle Dyson Sphere

Read Idle Dyson Sphere saves and convert them to JSON.

**Read-only.** See [Why no encoder](#why-no-encoder) below.

New to running scripts? See [GETTING-STARTED.md](../GETTING-STARTED.md) first.

---

## Requirements

None. Uses only Python's built-in modules.

---

## Getting your save file

Use the game's export option. The file starts with `IDB1:` followed by a long
base64 string.

---

## Usage

```
python ids_save.py decode IDS_save.txt save.json
```

On Mac/Linux use `python3` instead of `python`.

You'll get a readable JSON file with roughly 500 fields.

---

## What's in there

Most of the interesting game state lives under
`dysonVerseSaveData/dysonVerseInfinityData`:

- `money`, `moneyMulti`
- `science`, `scienceMulti`
- `bots`, `workers`, `researchers`
- `panelsPerSec`
- `researchLevelsById` — research levels
- `skillOwnedBits` — skills, stored as a bitfield

Top level has settings, timestamps, offline time tracking, and progression
flags like `infinityInProgress` and `lastInfinityPointsGained`.

---

## Format

Three layers:

```
"IDB1:" + base64( gzip( Odin Serializer binary ) )
```

1. **`IDB1:` prefix** — a format tag that must be stripped before decoding.
   This alone breaks most generic base64 tools.
2. **base64 → gzip.** A payload starting `H4sIA` is the base64 signature of
   gzip's magic bytes `1f 8b 08`.
3. **Odin Serializer binary.** Not JSON. This is
   [Odin Serializer](https://github.com/TeamSirenix/odin-serializer)
   (Sirenix), a binary serialization library widely used in Unity games.

### About the Odin parser

`ids_save.py` contains a general-purpose Odin binary parser, not something
specific to this game. If you're looking at another Unity game whose save
decompresses to binary containing UTF-16 strings and type names like
`Something, Assembly-CSharp`, this parser may work on it directly.

Odin entries are laid out as:

```
[entry type byte][name string, if a Named* entry][value]
```

Strings are `[encoding byte: 0=ASCII, 1=UTF-16LE][int32 char count][chars]`.

One detail that's easy to get wrong: in Odin's entry-type enum, `Decimal`
comes **after** `Double`, not before `Float`. Getting that order wrong shifts
every type code above 30 and desyncs the parser several hundred bytes in.

---

## Why no encoder

Writing Odin binary back out is a substantially harder problem than reading it.
The format is positional and carries type tags, node IDs, and internal
references between objects. Emitting it correctly means reproducing every entry
with exactly the right byte code, length prefix, and reference numbering — and
any mismatch produces a file the game either rejects or, worse, loads
incorrectly.

It's doable, but it's a real project rather than a mirror image of the decoder,
and a half-correct encoder is more dangerous than none at all.

If you want to change values in this game, better routes are:

- The save file sits in the game's directory, and the game is Unity with an
  `Assembly-CSharp` assembly, so its serialization code can be inspected
  directly to see how values are validated.
- Runtime memory editing is far less work than round-tripping this format.

Contributions of a working encoder are welcome if someone wants to take it on.
