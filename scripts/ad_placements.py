"""Build-time placements. Advertising providers never run from this module."""
from hashlib import sha256
from html import escape
import json
import re
from urllib.parse import urlsplit

from PIL import Image

ELIGIBLE_GUIDES = frozenset({
    'guides/what-is-analog-horror.html',
    'guides/what-is-an-arg.html',
    'guides/check-a-viral-video-source.html',
})
POSITIONS = {'AD-01': 'after-nav', 'AD-02': 'in-article', 'AD-03': 'end-article', 'AD-04': 'sidebar'}
CREATIVE_PATH = re.compile(r'assets/ads/[a-z0-9][a-z0-9_-]*\.(png|jpe?g|webp)')
PAGE_PATH = re.compile(r'[a-z0-9][a-z0-9/-]*\.html')
HTTPS_URL = re.compile(r'https://[^\s\\]+')


def https_url(value):
    if not isinstance(value, str) or not HTTPS_URL.fullmatch(value):
        return False
    parts = urlsplit(value)
    return bool(parts.hostname) and parts.username is None and parts.password is None


class AdPlacements:
    def __init__(self, root, *, preview=False):
        self.root = root
        config = json.loads((root / 'data/ad-placements.json').read_text(encoding='utf-8'))
        self.slots = config['placements']
        if set(self.slots) != set(POSITIONS):
            raise ValueError('Invalid placement identifiers')
        self.preview = preview
        self.active = {}
        if any(type(slot.get('enabled')) is not bool for slot in self.slots.values()):
            raise ValueError('Every placement requires a boolean enabled flag')
        if self.slots['AD-04']['enabled']:
            raise ValueError('AD-04 requires a separately approved sidebar layout')
        if not any(slot['enabled'] for slot in self.slots.values()):
            return
        if not preview:
            reviews = config['reviews'] or {}
            required = ('manager', 'privacy', 'asset_rights', 'google_applicability')
            if not all(isinstance(reviews.get(key), str) and reviews[key].strip() for key in required):
                raise ValueError('Active placements require recorded release decisions')
            candidates = json.loads((root / 'data/asset-rights.json').read_text(encoding='utf-8'))['page_candidates']
        for slot_id, slot in self.slots.items():
            if not slot['enabled']:
                continue
            pages = slot.get('pages')
            if not isinstance(pages, list) or not pages or not set(pages) <= ELIGIBLE_GUIDES:
                raise ValueError(f'{slot_id} has ineligible pages')
            if not preview and any(candidates.get(page, {}).get('ad_status') != 'approved'
                                   or candidates[page].get('candidate_only') is not False for page in pages):
                raise ValueError(f'{slot_id} targets pages whose rights review is on hold')
            provider = slot.get('provider')
            if provider == 'direct':
                self.validate_creative(slot.get('creative', {}))
            elif provider != 'adsense' or not preview:
                raise ValueError(f'{slot_id} has no approved provider integration')
            self.active[slot_id] = slot

    def validate_creative(self, creative):
        path = creative.get('image', '')
        if not isinstance(path, str) or not CREATIVE_PATH.fullmatch(path):
            raise ValueError('Direct ads require a local raster in assets/ads/')
        file = self.root / path
        asset_dir = self.root.resolve() / 'assets' / 'ads'
        if file.resolve().parent != asset_dir:
            raise ValueError('Direct creative must resolve inside assets/ads/')
        required = ('sponsor', 'alt', 'source', 'rights_reference', 'sha256')
        if not all(isinstance(creative.get(key), str) and creative[key].strip() for key in required):
            raise ValueError('Direct creative requires attribution, rights and hash')
        if sha256(file.read_bytes()).hexdigest() != creative['sha256']:
            raise ValueError('Direct creative hash mismatch')
        width, height = creative.get('width'), creative.get('height')
        if type(width) is not int or type(height) is not int or not (
                1 <= width <= 1600 and 1 <= height <= 500 and 2 <= width / height <= 6):
            raise ValueError('Direct creative must use a bounded banner size')
        with Image.open(file) as image:
            if image.size != (width, height) or image.format not in {'PNG', 'JPEG', 'WEBP'} or getattr(image, 'is_animated', False):
                raise ValueError('Direct creative must be a static raster with the declared dimensions')
            image.verify()
        destination = creative.get('destination', '')
        if not isinstance(destination, str):
            raise ValueError('Invalid ad destination')
        if PAGE_PATH.fullmatch(destination) and (self.root / destination).is_file():
            return
        if self.preview or not https_url(destination):
            raise ValueError('Preview requires a local page; approved direct ads may link to HTTPS')

    def render(self, slot_id, page, link):
        slot = self.active.get(slot_id)
        if slot is None or page not in slot['pages']:
            return ''
        provider = slot['provider']
        label = 'Advertisement'
        if provider == 'direct':
            creative = slot['creative']
            label += ' · ' + creative['sponsor']
            dest = creative['destination']
            if not https_url(dest):
                dest = link(dest)
            content = (
                f'<a href="{escape(dest)}" rel="sponsored noreferrer">'
                f'<img src="{escape(link(creative["image"]))}" alt="{escape(creative["alt"])}" '
                f'width="{creative["width"]}" height="{creative["height"]}" decoding="async"></a>'
            )
        else:
            label = 'Local placement preview'
            content = '<span class="ad-placement-placeholder" aria-hidden="true"></span>'
        return (
            f'<aside class="ad-placement ad-placement--{POSITIONS[slot_id]}" '
            f'data-placement="{slot_id}" data-provider="{provider}" aria-label="{escape(label)}">'
            f'<span class="ad-placement-label">{escape(label)}</span>{content}</aside>'
        )
