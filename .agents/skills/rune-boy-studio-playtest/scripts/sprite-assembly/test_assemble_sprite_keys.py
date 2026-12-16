"""Regression tests for complete sprite cells, without game/runtime access."""
import copy
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from assemble_sprite_keys import assemble, sha


class AssemblerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        # Two complete poses with unequal visible heights; both authored on one pivot.
        im = Image.new('RGBA', (32, 16))
        d = ImageDraw.Draw(im)
        d.rectangle((4, 2, 11, 13), fill=(75, 120, 95, 255))
        d.rectangle((20, 6, 27, 13), fill=(75, 120, 95, 255))
        self.source = self.root / 'strip.png'
        im.save(self.source)
        self.spec = {'cell': [16, 16], 'pivot': [8, 14], 'uniform_scale': [1, 1],
                     'alpha_policy': 'binary', 'sequence': [0, 1, 0], 'delays_ms': [100, 200, 100],
                     'frames': [{'path': 'strip.png', 'sha256': sha(self.source),
                                 'rect': [i*16, 0, (i+1)*16, 16], 'source_pivot': [8, 14]}
                                for i in range(2)]}

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_unit_scale(self):
        atlas, receipt = assemble(self.spec, self.root)
        self.assertEqual(atlas.tobytes(), Image.open(self.source).tobytes())
        self.assertEqual(receipt['duration_ms'], 400)

    def test_common_scale_preserves_height_ratio_and_contact(self):
        spec = copy.deepcopy(self.spec)
        spec.update(cell=[32, 32], pivot=[16, 28], uniform_scale=[2, 1])
        _, r = assemble(spec, self.root)
        self.assertEqual([x['visible_bbox'] for x in r['frames']], [[8,4,24,28], [8,12,24,28]])

    def test_mismatch_hash_fails(self):
        self.spec['frames'][1]['sha256'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'SHA mismatch'):
            assemble(self.spec, self.root)

    def test_clipping_fails_instead_of_shrinking(self):
        self.spec['pivot'] = [0, 14]
        with self.assertRaisesRegex(ValueError, 'outside cell'):
            assemble(self.spec, self.root)

    def test_fractional_alpha_fails_binary_policy(self):
        im = Image.open(self.source).copy()
        im.putpixel((4, 2), (75,120,95,128)); im.save(self.source)
        for f in self.spec['frames']: f['sha256'] = sha(self.source)
        with self.assertRaisesRegex(ValueError, 'non-binary'):
            assemble(self.spec, self.root)

    def test_wrong_sequence_fails(self):
        self.spec['sequence'] = [0, 2, 0]
        with self.assertRaisesRegex(ValueError, 'invalid frames'):
            assemble(self.spec, self.root)

    def test_wrong_timing_fails(self):
        self.spec['delays_ms'][1] = 0
        with self.assertRaisesRegex(ValueError, 'positive integers'):
            assemble(self.spec, self.root)

    def test_source_escape_fails(self):
        self.spec['frames'][0]['path'] = '../strip.png'
        with self.assertRaisesRegex(ValueError, 'outside authorized root'):
            assemble(self.spec, self.root)


if __name__ == '__main__':
    unittest.main()
