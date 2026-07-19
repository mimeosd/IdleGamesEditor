# Getting Started (no experience needed)

This guide assumes you have never run a Python script before. It takes about
ten minutes. If you get stuck at any step, the
[Common problems](#common-problems) section at the bottom covers almost
everything that goes wrong.

---

## Step 1 — Install Python

1. Go to <https://www.python.org/downloads/> and click the big yellow download
   button.
2. Run the installer.
3. **Important:** on the first screen, tick the box that says
   **"Add python.exe to PATH"** before clicking Install. This is easy to miss
   and causes most of the problems people run into later.
4. Finish the install.

Mac and Linux usually have Python already.

---

## Step 2 — Download this repository

On the repository page, click the green **Code** button, then
**Download ZIP**. Unzip it somewhere easy to find, like your Desktop.

---

## Step 3 — Export your save from the game

Each game has its own export option — the game's README explains exactly where
to find it. You'll end up with a `.txt` file.

**Make a backup copy of that file right now**, somewhere separate. If anything
goes wrong later, you restore this and lose nothing.

---

## Step 4 — Put the save next to the script

Copy your exported save file into the same folder as the script for that game.
For example, for Synergism, put your save into the `synergism` folder next to
`synergism_save.py`.

Keeping them in the same folder means you don't have to type long file paths.

---

## Step 5 — Open a terminal in that folder

**Windows:** open the folder in File Explorer, click the address bar at the top
(where the folder path is shown), type `cmd`, and press Enter. A black window
opens, already pointed at the right folder.

**Mac:** right-click the folder → Services → New Terminal at Folder.

**Linux:** right-click in the folder → Open Terminal Here.

---

## Step 6 — Run the command

Type the command from that game's README and press Enter. For example:

```
python synergism_save.py decode my_save.txt save.json
```

Replace `my_save.txt` with your actual file name.

On Mac and Linux, use `python3` instead of `python`.

If it worked, you'll see a short summary and a new `save.json` file appears in
the folder.

---

## Step 7 — Edit the JSON

Open `save.json` in a text editor. **Notepad will work but is painful** for a
file this size — [Notepad++](https://notepad-plus-plus.org/) or
[VS Code](https://code.visualstudio.com/) are free and much easier, because
they can fold sections and search properly.

Use Ctrl+F to find the value you want. Change the number. Save the file.

Three rules that prevent almost every error:

- **Keep quotes exactly as they are.** If the file says `"coins": "12345"`, the
  new value also needs quotes: `"coins": "99999"`. If it says `"level": 7` with
  no quotes, leave the quotes off.
- **Don't remove commas or brackets.** Change only what's between the colon and
  the comma.
- **Change one thing at a time** on your first attempt, so you can tell what
  worked.

---

## Step 8 — Rebuild the save and import it

Run the encode/repack command from the game's README, then use the game's
import option to load the new file.

If the game loads and your value changed — done.

---

## Common problems

**"Python was not found"** — Python isn't on your PATH. Reinstall it and tick
"Add python.exe to PATH" on the first screen. Windows may also show a Microsoft
Store popup for `python3`; ignore it and use `python` instead.

**"can't open file ... No such file or directory"** — the terminal isn't in the
folder with the script, or the save file name is spelled differently. Type
`dir` (Windows) or `ls` (Mac/Linux) to list what's actually in the folder.

**"No module named 'cryptography'"** — only affects Incremental Epic Hero 2.
Run `pip install cryptography` and try again.

**"Expecting ',' delimiter" or similar when re-encoding** — the JSON got broken
during editing, usually a missing comma or quote. Undo your change, or decode
the original save again and redo the edit more carefully.

**The game refuses to load the edited save** — restore your backup. Then try a
smaller, more modest edit. Some games check that values are consistent with
each other, so a wildly out-of-range number can be rejected.

**The value resets as soon as the game loads** — that value is probably
recalculated from another field. Search the JSON for related names (a lifetime
total, a "highest" version, an upgrade count) and adjust those too.

---

## A word of advice

Idle games are built around the pace of progression. Setting a currency to a
huge number often skips the part of the game that was actually fun, and it's
not easily undone. Editing a stuck save, recovering lost progress, or just
poking around to see how the game works are all more satisfying uses than
maxing everything out. Your save, your call — just worth knowing before you do
it.
