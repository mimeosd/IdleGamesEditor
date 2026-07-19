# Antimatter Dimensions

Read and write the "mobile" save format (the one used by the Steam, web, and
Android versions).

New to running scripts? See [GETTING-STARTED.md](../GETTING-STARTED.md) first.

---

## Requirements

None. Uses only Python's built-in modules.

---

## Getting your save file

In game: the export option in the options menu. Paste the resulting string into
a `.txt` file.

A save looks like this:

```
AntimatterDimensionsSavefileFormatAABeJztHNlyG7nx...EndOfSavefile
```

**Back it up before doing anything else.**

---

## Usage

```
python ad_save.py decode AD_save.txt save.json
python ad_save.py encode save.json AD_new.txt
```

Import `AD_new.txt` through the game's import option.

On Mac/Linux use `python3` instead of `python`.

The decoder also writes a small `save.json.version` file that records the
format version code. The encoder reads it back automatically, so leave it in
place.

---

## Things worth editing

- `antimatter` — your main currency
- `dimensions.antimatter[].bought` — dimension purchase counts
- `infinityPoints`, `infinitied` — infinity progress
- `records` — various tracked bests

**Big numbers are stored as strings**, in scientific notation:

```json
"antimatter": "1.69705818171006e+38"
```

Keep the quotes. `"1e100"` is a valid edit. An unquoted number will break
parsing, because the game reads these with a decimal library that expects
strings.

---

## Format

```
"AntimatterDimensionsSavefileFormat" + version + escaped_base64(zlib(JSON)) + "EndOfSavefile"
```

The payload is base64 with three characters swapped out so the string stays
safe to use in filenames and URLs. `0` acts as the escape character:

| In the file | Real base64 |
|---|---|
| `0a` | `0` |
| `0b` | `+` |
| `0c` | `/` |

This substitution is why ordinary base64 decoders fail on these saves — the
`+` and `/` characters are missing from the alphabet, so the decoder reads
garbage. Undo the substitution, then the payload decodes to a zlib stream, and
that decompresses to plain JSON.

The `AAB` in the header is a **format version code, not an Android App
Bundle** — a common source of confusion. Both the Steam and web versions use
this format now, despite it originally being the mobile one.

The save is compressed, not encrypted. There is no key and nothing secret.

---

## Notes

- The game has a "cheating" achievement that triggers on console tinkering.
  Importing an edited save is a different code path, but don't be surprised if
  something flags.
- Web-version saves are stored in browser local storage; the Steam version
  keeps them under `%appdata%\Antimatter Dimensions`.
- Other community save editors exist for this game and do the same thing this
  script does, if you'd prefer a graphical interface.
