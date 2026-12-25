"""Tests that need no Sega files: the table reader on made-up tables, and the drawn art's own rules.
Run: python3 -m unittest discover tests"""
import os, sys, tempfile, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = tempfile.mkdtemp(); J = os.path.join(D, 'release', 'SONIC1', 'JPN'); os.makedirs(J)
box = lambda name, rows: f'{name}\tequ\t$\n; comment\n\tdc.b\t${len(rows):02x}\n\n'+''.join('\tdc.b\t'+','.join(r)+'\n' for r in rows)+'\n'
one = [('$f0', '$05', '$00', '$01', '$f8')]
with open(os.path.join(J, 'ACT.ASM'), 'w') as f:
    f.write(''.join(box(n, one) for n in 'kumosp treesp boo1 boo2 boo22 boo4 yashi yashi2 iwa'.split()))
    f.write(box('td1991sp', [('$d4', '$0e', '$00', '$00', '$c0+$20'), ('$f4', '$0f', '$00', '$0c', '$00\t*$e0+$20')])+box('td1991sp2', one))
with open(os.path.join(J, 'ENEMY.ASM'), 'w') as f:
    f.write(''.join(f'emychg0{k}:\n\tdc.b\t07\t;timer\n\tdc.b\t00,01,-1\n' for k in range(3))+''.join(box(f'ewalk0{k}', one) for k in range(5)))
os.environ['SONIC_INPUTS'] = D; sys.path[:0] = [ROOT, os.path.join(ROOT, 'toyshow')]
import sega_tables as T


class Tables(unittest.TestCase):
    def test_sums_and_disabled_notes(self): self.assertEqual(T.LETTERING[0], [(0xd4, 0x0e, 0, 0, 0xe0), (0xf4, 0x0f, 0, 0x0c, 0)])
    def test_animation(self): self.assertEqual(T.ENEMY_ANIMATION[0], [7, 0, 1, -1])
    def test_all_found(self): self.assertEqual((len(T.SCENERY), len(T.ENEMY_FRAMES)), (9, 5))
    def test_missing_label(self):
        with self.assertRaises(StopIteration): T.layout(T.ACT, 'nothere')
    def test_cells_run_down_then_across(self):
        import enemy_art; self.assertEqual(enemy_art.cells(one := [(0xf0, 5, 0, 1, 0xf8)]), [(-8, -16, 1), (-8, -8, 2), (0, -16, 3), (0, -8, 4)])


if __name__ == '__main__': unittest.main()
