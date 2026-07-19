# Idle Game Save Formats

Documentation and reference tools for reading (and where possible writing) the
save file formats of several single-player idle/incremental games.

Everything here is for **offline, single-player, local save files on your own
computer**. Nothing here touches online leaderboards, purchases, or other
players.

**New to this? Read [GETTING-STARTED.md](GETTING-STARTED.md) first.** It walks
you through installing Python and running your first command, assuming no prior
experience.

---

## Supported games

| Game | Format | Read | Write |
|---|---|:--:|:--:|
| [Incremental Epic Hero 2](incremental-epic-hero-2/) | AES-128-CBC + PBKDF2, base64, 5 sections | Yes | Yes |
| [Antimatter Dimensions](antimatter-dimensions/) | Header + escaped base64 + zlib | Yes | Yes |
| [Synergism](synergism/) | Plain base64 | Yes | Yes |
| [Idle Dyson Sphere](idle-dyson-sphere/) | `IDB1:` + base64 + gzip + Odin Serializer binary | Yes | No |

Each folder has its own README with step-by-step instructions, the format
breakdown, and which values are interesting to edit.

---

## What you need

- **Python 3.8 or newer** — [python.org/downloads](https://www.python.org/downloads/)
- For Incremental Epic Hero 2 only: `pip install cryptography`

The other three use only Python's built-in modules. No other dependencies, no
installers, no account required.

---

## Quick reference

```
# Incremental Epic Hero 2
python ieh2_save.py unpack IEH2_savefile.txt out/
python ieh2_save.py repack out/ IEH2_new.txt

# Antimatter Dimensions
python ad_save.py decode AD_save.txt save.json
python ad_save.py encode save.json AD_new.txt

# Synergism
python synergism_save.py decode Synergism_save.txt save.json
python synergism_save.py encode save.json Synergism_new.txt

# Idle Dyson Sphere (read only)
python ids_save.py decode IDS_save.txt save.json
```

---

## Always back up first

Before importing any edited save, keep an untouched copy of the original file
somewhere safe. If an edit makes the game refuse to load, restoring the backup
is the fix.

---

## Why this exists

Idle games store a surprising amount of structure in their saves, and the
formats are a good tour through common serialization approaches: symmetric
encryption with a hardcoded key, compression with character escaping, plain
base64, and a Unity binary serializer. The
[Odin Serializer parser](idle-dyson-sphere/ids_save.py) in particular is
generic and may be useful for other Unity games that use the same library.

A note on how these formats hold up: a single-player game has to hand the
player everything needed to read its own save, so local save data can be made
inconvenient to read but never truly secret. That is a design observation, not
a criticism — for an offline game it usually isn't worth defending. Real
integrity only comes from server-side validation.

## Contributing

Additions for other games are welcome, as long as they stay within the same
scope: single-player, local, offline. Please do not submit anything involving
online leaderboards, purchase entitlements, multiplayer state, or game assets.

## License

MIT — see [LICENSE](LICENSE). This applies to the tools in this repository.
It does not grant any rights to the games themselves, which remain the property
of their respective developers.

## Disclaimer

Not affiliated with or endorsed by any of the game developers. Provided as-is
with no warranty. Editing save files can break them; back up first. Some games
show a "cheater" flag or achievement when values change unexpectedly. Use on
your own saves at your own risk.
