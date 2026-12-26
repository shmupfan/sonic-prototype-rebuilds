"""Tests for the S28 reader on made-up records. They need no Sega files.
Run: python3 -m unittest discover tests"""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'contest'))
import s28
D = tempfile.mkdtemp()

def record(at, data, spoil=0):
    b = bytes([len(data) + 4]) + at.to_bytes(3, 'big') + bytes(data)
    return 'S2' + (b + bytes([(~sum(b) + spoil) & 255])).hex().upper()

def file(name, *records):
    p = os.path.join(D, name); open(p, 'w', newline='').write('S0030000FC\r\n' + '\r\n'.join(records) + '\r\nS804000000FB\r\n\x1a'); return p

class S28(unittest.TestCase):
    def test_places_bytes_and_fills_gaps(self):
        rom = s28.join([file('a', record(0x10, [1, 2, 3])), file('b', record(0x20000, [9]))])
        self.assertEqual((len(rom), rom[0xf:0x14], rom[0x20000]), (0x80000, b'\xff\x01\x02\x03\xff', 9))
    def test_damaged_record(self):
        with self.assertRaises(SystemExit): s28.join([file('c', record(0, [1], spoil=1))])
    def test_conflict(self):
        with self.assertRaises(SystemExit): s28.join([file('d', record(4, [1])), file('e', record(4, [2]))])
    def test_checksum_skips_the_header(self):
        rom = bytearray(0x204); rom[0x100] = 7; rom[0x200:0x204] = b'\x80\x01\x80\x02'; self.assertEqual(s28.checksum(bytes(rom)), 3)

if __name__ == '__main__': unittest.main()
