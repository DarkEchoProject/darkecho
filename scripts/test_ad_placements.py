"""Regression coverage for disabled ads and explicitly isolated previews."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from ad_placements import AdPlacements, ELIGIBLE_GUIDES, POSITIONS

ROOT = Path(__file__).resolve().parents[1]
GUIDE = 'guides/what-is-an-arg.html'


def write_config(root, config):
    (root / 'data/ad-placements.json').write_text(json.dumps(config), encoding='utf-8')


def preview_fixture(root):
    image = 'assets/ads/fixture.png'
    file = root / image
    file.parent.mkdir(parents=True, exist_ok=True)
    Image.new('RGB', (480, 150), '#513248').save(file)
    config = {
        'reviews': None,
        'placements': {key: {'enabled': False} for key in POSITIONS},
    }
    config['placements']['AD-01'] = {
        'enabled': True, 'pages': [GUIDE], 'provider': 'direct',
        'creative': {
            'image': image, 'destination': 'guides.html', 'alt': 'Local test banner',
            'sponsor': 'Test fixture', 'source': 'Pillow-generated fixture',
            'rights_reference': 'Local test only', 'width': 480, 'height': 150,
            'sha256': sha256(file.read_bytes()).hexdigest(),
        },
    }
    config['placements']['AD-02'] = {
        'enabled': True, 'pages': [GUIDE], 'provider': 'adsense',
    }
    return config


class PlacementTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / 'data').mkdir()
        (self.root / 'guides.html').touch()
        self.config = preview_fixture(self.root)

    def load(self, *, preview=True):
        write_config(self.root, self.config)
        return AdPlacements(self.root, preview=preview)

    def test_default_output_contains_no_placements_or_ad_resources(self):
        self.assertFalse(AdPlacements(ROOT).active)
        manifest = json.loads((ROOT / 'data/build-manifest.json').read_text(encoding='utf-8'))
        # Editorial releases add pages; every generated page still needs this check.
        self.assertGreaterEqual(len({page['path'] for page in manifest['generated']}), 131)
        for page in manifest['generated']:
            html = (ROOT / page['path']).read_text(encoding='utf-8')
            for token in ('data-placement=', 'ad-placements.css', 'adsbygoogle', 'googlesyndication.com'):
                self.assertNotIn(token, html, page['path'])

    def test_provider_markup_scoped_to_one_guide_and_independent_slots(self):
        placements = self.load()
        local = lambda path: '/project/' + path
        direct = placements.render('AD-01', GUIDE, local)
        self.assertIn('data-provider="direct"', direct)
        self.assertIn('src="/project/assets/ads/fixture.png"', direct)
        self.assertIn('href="/project/guides.html"', direct)
        self.assertIn('width="480" height="150"', direct)
        self.assertIn('rel="sponsored noreferrer"', direct)
        stub = placements.render('AD-02', GUIDE, local)
        self.assertIn('data-provider="adsense"', stub)
        for token in ('src=', 'href=', '<script', '<iframe'):
            self.assertNotIn(token, stub)
        self.assertEqual(placements.render('AD-03', GUIDE, local), '')
        for page in (ELIGIBLE_GUIDES - {GUIDE}) | {'quiz.html', 'watch/sample.html'}:
            self.assertEqual(placements.render('AD-01', page, local), '')
        self.config['placements']['AD-01']['enabled'] = False
        self.assertEqual(self.load().render('AD-01', GUIDE, local), '')
        self.assertEqual(self.load().render('AD-02', GUIDE, local), stub)

    def test_live_build_requires_approvals_and_unheld_page(self):
        with self.assertRaisesRegex(ValueError, 'release decisions'):
            self.load(preview=False)
        self.config['reviews'] = dict.fromkeys(
            ('manager', 'privacy', 'asset_rights', 'google_applicability'), 'Test reference'
        )
        rights = self.root / 'data/asset-rights.json'
        rights.write_text(json.dumps({'page_candidates': {GUIDE: {'ad_status': 'hold', 'candidate_only': True}}}))
        with self.assertRaisesRegex(ValueError, 'rights review is on hold'):
            self.load(preview=False)
        rights.write_text(json.dumps({'page_candidates': {GUIDE: {'ad_status': 'approved', 'candidate_only': False}}}))
        with self.assertRaisesRegex(ValueError, 'no approved provider integration'):
            self.load(preview=False)
        self.config['placements']['AD-02']['enabled'] = False
        self.assertIn('data-provider="direct"',self.load(preview=False).render('AD-01',GUIDE,lambda p:'/'+p))

    def test_bad_scope_and_sidebar_fail_closed(self):
        self.config['placements']['AD-04']['enabled'] = True
        with self.assertRaisesRegex(ValueError, 'sidebar layout'):
            self.load()
        self.config['placements']['AD-04']['enabled'] = False
        self.config['placements']['AD-01']['pages'] = ['watch/sample.html']
        with self.assertRaisesRegex(ValueError, 'ineligible pages'):
            self.load()

    def test_preview_rejects_external_or_unverified_creative(self):
        creative = self.config['placements']['AD-01']['creative']
        creative['destination'] = 'https://example.invalid/'
        with self.assertRaisesRegex(ValueError, 'requires a local page'):
            self.load()
        creative.update(destination='guides.html', sha256='invalid')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.load()


if __name__ == '__main__':
    unittest.main()
