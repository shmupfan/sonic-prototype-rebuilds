"""Reads Motorola S28 files, the format Sega's linker wrote, and joins them into a 512 KB ROM."""
import hashlib
SIZE = 0x80000
CONTEST = '6857bf7c80fd5df4f1144f67a4ab0fe83f41a626'
RETAIL = '6ddb7de1e17e7f6cdb88927bd906352030daa194'

def join(files):
    rom, used = bytearray(b'\xff' * SIZE), bytearray(SIZE)
    for path in files:
        for line in open(path, 'rb').read().replace(b'\x1a', b'').split():
            if line[:1] != b'S' or line[1:2] not in (b'1', b'2', b'3'): continue
            size = int(line[1:2]) + 1
            rec = bytes.fromhex(line[2:].decode('ascii'))
            if len(rec) != rec[0] + 1 or sum(rec) & 255 != 255: raise SystemExit(f'{path}: damaged record {line[:20]!r}')
            at, data = int.from_bytes(rec[1:1 + size], 'big'), rec[1 + size:-1]
            for i, c in enumerate(data, at):
                if used[i] and rom[i] != c: raise SystemExit(f'{path}: conflicts with an earlier file at {i:06x}')
                rom[i], used[i] = c, 1
    return bytes(rom)

def checksum(rom):
    return sum(int.from_bytes(rom[i:i + 2], 'big') for i in range(0x200, len(rom), 2)) & 0xffff

def report(name, rom, want):
    header, real, sha = int.from_bytes(rom[0x18e:0x190], 'big'), checksum(rom), hashlib.sha1(rom).hexdigest()
    ok = header == real and sha == want
    print(f"{'ok' if ok else 'DIFFERENT':10} {name}: checksum in header {header:04X}, worked out {real:04X}, SHA-1 {sha}")
    return ok
