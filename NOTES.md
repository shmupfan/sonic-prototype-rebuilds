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

## Sonic 2 REV02

`s2disasm`'s `gameRevision = 2` differs from the real ROM. Its code fixes are right, but these settings are not:

- The ROM keeps the linker's `jmp` stubs.
- It keeps the longer add and subtract instructions.
- It uses PC-relative `lea`.
- It keeps the REV01 palette lines for eight groups of animated blocks.
- The assembler did not add an even byte after `dc.b`.
- 28 bytes of leftover data are different. The script copies those from your ROM.
