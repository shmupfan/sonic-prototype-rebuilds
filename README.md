# Sonic prototype rebuilds

Scripts that rebuild four pieces of early Mega Drive Sonic from Sega's 1990 to 1992 source code. You supply the source, and they make the ROMs on your own computer.

**There are no ROMs, no Sega code and no Sega graphics in this repository, and it does not link to any.**

| Folder | What it builds |
|---|---|
| `toyshow` | The level shown at the Tokyo Toy Show in June 1990, playable, with its scenery, its "debut approaching" lettering and its lost enemy |
| `photomode` | The Marble Zone scene from Sega's screenshot mode, with Sega's own controls working |
| `contest` | The June 1991 score contest version of Sonic 1, which freezes after three minutes of play |
| `rev02` | Sonic 2 REV02 from the public disassembly, identical to the ROM in the source release |

## Use

You need Python 3.9 or later with `numpy` and `pillow`, and `lua` (both disassemblies build with it). Compiling the contest version also needs `dosbox-x`. Joining it does not.

1. Put your files in [`inputs`](inputs/README.md).
2. Run `python3 check_inputs.py`.
3. Build what you want. Each takes well under a minute.

```
for f in toyshow/[1-6]_*.py; do python3 $f; done      # output/toyshow/ToyShow-test.bin
for f in photomode/[1-4]_*.py; do python3 $f; done    # output/photomode/PhotoMode-Marble.bin
python3 contest/1_join.py                             # output/contest/Sonic1-contest.bin
python3 contest/2_rebuild.py                          # the same ROM, compiled from the source
python3 rev02/make_rom.py                             # output/rev02/Sonic2-REV02.bin
```

Written for `s1disasm` commit `b98f6637dd69` and `s2disasm` commit `30aaa810b32a`. Other versions may need small changes, and the scripts stop with a message if something does not fit.

## What is original and what is not

The Toy Show level and photo mode are reconstructions, not recovered ROMs. [NOTES.md](NOTES.md) says where every part comes from.

- **Toy Show:** the tiles, blocks, colours, scenery and enemy behaviour come from Sega's files. The layout comes from Hidden Palace's reconstruction. The ground collision, lettering art and enemy art are mine.
- **Photo mode:** the scene's graphics are lost, so the backdrop is recovered from a printed magazine picture.
- **Contest version:** Sega's own compiled files joined together. Compiling the source gives the same ROM, byte for byte.
- **REV02:** exact, byte for byte.

Tested in MAME only, not on a real console.

## Credit

Hidden Palace found and released the source, identified the contest version, and rebuilt the Toy Show level from old photographs. The Sonic Retro community made the two disassemblies. This is an independent project, not connected with Sega or either of them. Sonic the Hedgehog is a trademark of Sega. The characters and their designs belong to Sega; the licence here covers only these scripts and notes.

The scripts and notes were written with Claude (Anthropic).
