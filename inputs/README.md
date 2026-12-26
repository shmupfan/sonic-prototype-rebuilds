# Your files go here

Nothing in this folder is included in the repository, and git ignores everything you add. The scripts only read from it.

```
inputs/
  release/SONIC1/...               from the December 2026 source release
  release/SONIC2/...               from the December 2026 source release
  release/SONIC3in1/...            from the December 2026 source release
  s1disasm/                        git clone of sonicretro/s1disasm
  s2disasm/                        git clone of sonicretro/s2disasm
  pictures/GHZ1_Jul90.png          Hidden Palace's still picture of the 1990 level
  pictures/Sonic1_MD_TTS.gif       Hidden Palace's animation of the 1990 level
  pictures/marble_magazine_scan.jpg   the Marble Zone magazine scan
```

You only need the files for the part you want to build. `python3 check_inputs.py` tells you what is missing or a different version.

The magazine scan has to be the same file (SHA-1 in `check_inputs.py`), because the script follows that scan's own scanlines.
