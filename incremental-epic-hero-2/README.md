# Incremental Epic Hero 2

Read and write IEH2 export files. Fully round-trip capable: unpack to editable
JSON, edit, repack, import.

New to running scripts? See [GETTING-STARTED.md](../GETTING-STARTED.md) first.

---

## Requirements

```
pip install cryptography
```

This is the only game here that needs an extra package.

---

## Getting your save file

In game: **Settings → Export File**. This writes a file named like
`IEH2_07172026_204918.txt`.

**Back it up before doing anything else.**

---

## Usage

Put your save file in this folder, open a terminal here, then:

```
python ieh2_save.py unpack IEH2_07172026_204918.txt out/
```

This creates five JSON files in an `out/` folder. Edit whichever one has the
value you want, then:

```
python ieh2_save.py repack out/ IEH2_new.txt
```

Import `IEH2_new.txt` with **Settings → Import File**.

On Mac/Linux use `python3` instead of `python`.

---

## The five files

The game stores five separate save objects, not one. They're joined with `#`
in the export file. Unpacking splits them out:

| File | Contents |
|---|---|
| `01_SaveR.json` | Reset-scope state: current area, battle state, blessings, monster kill counts |
| `02_Save.json` | Permanent save: currencies, timestamps, version, settings |
| `03_SaveR2.json` | Equipment (the largest file) |
| `04_SaveR3.json` | Monty minigame records (tiny) |
| `05_SaveR4.json` | Nitro / prestige data |

Most people want `02_Save.json`.

---

## Things worth editing

In `02_Save.json`:

- `epicCoin` — Epic Coins
- `portalOrbNum` — Portal Orbs
- `talismanFragement` — talisman fragments (the typo is the game's, not ours)
- `totalAlchemyPointGained` — alchemy points

Values are stored as decimals like `5170.0`. Keep the `.0` and the comma.

### Do not edit `version`

The game validates this field on load and calls `DeleteAllData()` if it looks
wrong — too low, too high, or matching certain blacklisted build numbers.
Changing it wipes your save. Leave it exactly as it is.

---

## Format

```
save = base64(AES(json_1)) + "#" + base64(AES(json_2)) + ... (5 sections)
```

- **Cipher:** AES-128-CBC with PKCS7 padding
- **Key derivation:** PBKDF2-HMAC-SHA1, 1000 iterations
- **Password:** `kkyyhka`
- **Salt:** `stkttnsstkttns`
- **Key/IV:** derived from one PBKDF2 stream — key is bytes 0–15, IV is
  bytes 16–31

That last detail is the part that trips people up. The game's code calls
`GetBytes(16)` twice on the same `Rfc2898DeriveBytes` object; the first call
gives the key, the second continues the same stream to give the IV. Deriving 32
bytes and splitting them in half reproduces it exactly.

Because the password and salt are fixed, every player's save uses the same key.
Decrypting and re-encrypting an unmodified save reproduces the original file
byte for byte, which is how this implementation was verified.

The parameters were recovered from the game's own `AES` class in
`Assembly-CSharp.dll`. Described here in plain terms rather than reproduced as
source code.

---

## Notes

- Make edits gradually. Some values appear in more than one place (a currency,
  its lifetime total, achievement thresholds), and a value wildly inconsistent
  with the rest can look wrong or get recalculated.
- `repack` re-decrypts and parses all five sections before writing, so it won't
  hand you a corrupt file.
- If an edit doesn't stick after loading, that value is likely derived from
  another field.
