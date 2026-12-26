# Where each part comes from

## Tokyo Toy Show level

| Part | Source |
|---|---|
| Tiles, blocks, colours, screen order | Sega: `SONIC1/TOOL/MAPEDIT/BLOCK.S28`, 23 July 1990 |
| Which block goes where | Hidden Palace's still picture and animation, matched back to Sega's blocks. They describe their layout as an interpretation of screenshots |
| Lowest background rows | Filled in, never clearly seen. The camera height is locked so they stay hidden |
| Scenery sprite layouts | Sega: commented out in `ACT.ASM` |
| Scenery positions | Measured from Hidden Palace's animation |
| Ground collision | New, averaged from the grass line |
| "Debut approaching" layout, stopping places, 4 second hold | Sega: `de1991` in `ACT.ASM` |
| Lettering art | Redrawn from the 1990 booth photograph |
| Enemy layouts, animation, timing, speeds, tile position, palette line | Sega: `enemy00` in `ENEMY.ASM` |
| Enemy art | Redrawn, see below |

### The enemy

`enemy00` waits 96 frames, turns to Sonic and jumps at him. Its code, five sprite layouts and animation survive. Its graphics do not. Hidden Palace links it to the blue enemy in early magazine pictures.

One 1990 magazine page shows it clearly. I lined that picture up with the rebuilt level, using the ground, palms and mountains:

- The enemy stands at x = 1539 in the level.
- With Sega's own height setting on that ground, the code puts the top of its first layout at y = 124. In the picture the top is at 125.
- The first of the five layouts fits the picture best. About 1 pixel of the enemy falls outside it. The other four either leave 3 or more pixels outside or have tiles with nothing in them.
- It is printed in the same blue as Sonic, which fits the palette line in the code.

So the picture and the surviving code agree. Frame 0 is drawn from the picture. **Frames 1 to 4 are guesses** that keep to the outlines of Sega's layouts and use every tile in them.

Differences from Sega's code:

- It faces Sonic properly. In Sega's version the animation keeps resetting its direction.
- It returns to its starting place if left far behind.
- Like the surviving code, it does not hurt Sonic, and he cannot hit it.

### Known limits

- While the big lettering is on screen, the console's limit of 320 sprite pixels a line can hide small parts of the enemy or Sonic.
- The start delay and slide speed of the lettering are made up.

## Photo mode

- The scene list, Sonic's position and the controls come from `PHOTO.ASM` (15 November 1990) and a disabled object in `SPACT.ASM`. My code is a port, using the public disassembly's routines.
- The backdrop is sampled from a magazine scan at one value per original pixel, using the scanlines and 8 pixel tile edges visible in the print. Sonic is painted out using clean copies of the same platforms. It is reduced to 3 palettes of 15 colours, so it is close to the original but not exact.
- A few pixels at the picture's edges were cropped by the magazine and are filled in.
- Sega's A button went to the next scene. Only one scene survives, so here it swaps between the position in the code (33, 50) and the one in the magazine (124, 27).

## Sonic 1 score contest version

`SONIC1/USA` is the first release of Sonic 1, changed on 11 and 12 June 1991 for a high score contest. Sega's own document, `EVENT.DOC`, calls it a "3-minute system" for SOA, most likely Sega of America.

| Change | Where |
|---|---|
| The game stops for good after 10,800 frames of play, which is three minutes at 60 Hz | `GAME.ASM` |
| No pausing | `GAME.ASM` |
| The giant ring needs 32,767 rings instead of 50, so there are no Special Stages from it | `RING.ASM` |

- The three minutes are for the whole game, not each act. The timer only counts while the level clock runs, so title cards and bonus counts are free.
- Nothing on screen shows the hidden timer. The freeze is deliberate: the document says to go to an "error state".
- The document gives no date, place, judging rules or prize. Hidden Palace asked former Sega of America staff. They remembered a high score contest on the 1991 retail tour, but not a special version of the game for it.

Hidden Palace documented this version first, and [lists it as the June 13, 1991 build](https://hiddenpalace.org/Sonic_the_Hedgehog_(Jun_13,_1991_build)), compiled from the source. These scripts are a way to make and check it yourself, not a new find.

### The damaged source

Hidden Palace notes that this folder does not build as released, because some files are damaged. Three of them stop it: `ZONE.ASM`, `BOSS6.ASM` and `DATA/ZONE4MAP.ASM` have pieces of other files written over them. Clean copies of all three are in `SONIC3in1/3IN1_SON/SONIC`, as Hidden Palace also points out, and with those it builds.

Sega's compiled copy from 12 June 1991 is not damaged. It is `SONIC1/USA/OBJ/AC.S28`, and it joins with the other compiled files in the folder.

### The checks

- Both routes give the same 524,288 byte ROM, SHA-1 `6857bf7c80fd5df4f1144f67a4ab0fe83f41a626`.
- The checksum Sega wrote in the header, 8EF3, is the checksum of the ROM.
- Joining the ordinary code file the same way gives the same ROM as `s1disasm` with `Revision = 0`.
- In MAME it ignores Start during a level, and freezes at 3:00 on the clock if you stay on one life in one act.
- The sound bank is used as supplied. I did not compile it.

## Sonic 2 REV02

`s2disasm`'s `gameRevision = 2` differs from the real ROM. Its code fixes are right, but these settings are not:

- The ROM keeps the linker's `jmp` stubs.
- It keeps the longer add and subtract instructions.
- It uses PC-relative `lea`.
- It keeps the REV01 palette lines for eight groups of animated blocks.
- The assembler did not add an even byte after `dc.b`.
- 28 bytes of leftover data are different. The script copies those from your ROM.
