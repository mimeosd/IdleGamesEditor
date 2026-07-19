# Synergism

Read and write Synergism save files. The simplest format here.

New to running scripts? See [GETTING-STARTED.md](../GETTING-STARTED.md) first.

---

## Requirements

None. Uses only Python's built-in modules.

---

## Getting your save file

In game: the export/save option. You'll get a file (or a long string you can
paste into a `.txt` file) that looks like a wall of letters starting with
`eyJ`.

That `eyJ` opening is base64 for `{"` — the sign of a plain JSON payload.

**Back it up before doing anything else.**

---

## Usage

```
python synergism_save.py decode Synergism_save.txt save.json
python synergism_save.py encode save.json Synergism_new.txt
```

Import `Synergism_new.txt` through the game's import option.

On Mac/Linux use `python3` instead of `python`.

The decoder prints a few key values (version, coins, quarks, prestige count) so
you can confirm it read the right file.

---

## Things worth editing

- `coins` — main currency
- `quarksThisSingularity`, `totalQuarksEver` — quarks
- `goldenQuarks` — golden quarks
- `prestigePoints`, `transcendPoints`, `reincarnationPoints`
- `prestigeShards`, `runes` — rune levels
- `shopUpgrades` — shop upgrade levels
- `researches` — research array

**Mind the types.** Large values are strings, small ones are plain numbers:

```json
"coins": "99622144069161000000",
"prestigeCount": 8,
```

Match whatever's already there — quotes stay if quotes were there.

Leave `version` alone. `codes` and `promoCodeTiming` track promo code
redemptions.

---

## Format

```
base64(JSON)
```

That's the whole thing. No compression, no encryption, no header.

The script auto-fixes missing `=` padding, which is a common reason
general-purpose base64 tools reject these saves.

---

## Notes

- Synergism is open source, so if you want to know exactly how a value is
  validated on import, you can read the game's actual save-loading code rather
  than guessing.
- Values in this game are heavily interlinked. If an edit doesn't stick, look
  for a lifetime total or "highest ever" counter that feeds it.
