import tempfile
import unittest
from pathlib import Path
from PIL import Image
from check_fixed_portrait_lock import preflight, sha256


class FixedPortraitLock(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / 'source.png'
        self.target = Path(self.tmp.name) / 'target.png'
        Image.new('RGBA', (12, 12), (20, 30, 40, 255)).save(self.source)
        self.decision = dict(asset_id='asset', revision='v1', scope='art', decision='approved', artifact_sha256=sha256(self.source), created_at='2026-12-15T00:00:00Z', id=1)
        self.state = {'owner_decisions': [self.decision]}
        self.boxes = [(3, 3, 8, 8)]

    def run_gate(self):
        return preflight(self.source, self.target, self.state, 'asset', 'v1', self.boxes)

    def edit(self, pos, rgba):
        image = Image.open(self.source)
        image.putpixel(pos, rgba)
        image.save(self.target)

    def test_valid_local_edit_is_not_art_approval(self):
        self.edit((4, 4), (90, 30, 40, 255))
        result = self.run_gate()
        self.assertEqual(result['state'], 'PASS')
        self.assertEqual(result['artistic_approval'], 'NOT_VERIFIED')

    def test_protected_rgb(self):
        self.edit((1, 1), (90, 30, 40, 255))
        self.assertEqual(self.run_gate()['reason'], 'protected_pixels_changed')

    def test_protected_alpha(self):
        self.edit((1, 1), (20, 30, 40, 0))
        self.assertEqual(self.run_gate()['reason'], 'protected_pixels_changed')

    def test_wrong_source(self):
        self.edit((4, 4), (90, 30, 40, 255))
        self.decision['artifact_sha256'] = '0' * 64
        self.assertEqual(self.run_gate()['reason'], 'source_not_exactly_approved')

    def test_later_rejection(self):
        self.edit((4, 4), (90, 30, 40, 255))
        self.state['owner_decisions'].append(dict(self.decision, decision='rejected', id=2))
        self.assertEqual(self.run_gate()['reason'], 'source_not_exactly_approved')

    def test_dimensions(self):
        Image.new('RGBA', (13, 12)).save(self.target)
        self.assertEqual(self.run_gate()['reason'], 'dimensions_or_mode_changed')

    def test_no_change(self):
        self.target.write_bytes(self.source.read_bytes())
        self.assertEqual(self.run_gate()['reason'], 'no_visible_pixel_change')

    def test_all_editable(self):
        self.edit((4, 4), (90, 30, 40, 255))
        self.boxes = [(0, 0, 12, 12)]
        self.assertEqual(self.run_gate()['reason'], 'no_protected_pixels')


if __name__ == '__main__':
    unittest.main()
