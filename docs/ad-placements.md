# Dark Echo ad placements

All four records in `data/ad-placements.json` ship disabled. Disabled placements emit no HTML, stylesheet link, placeholder, or request. The allowlist in `scripts/ad_placements.py` contains the three field guide articles. Watch pages, investigations, fiction, indexes, quizzes and utility pages are outside the allowlist.

| ID | Position |
| --- | --- |
| AD-01 | Below site navigation, before the guide's main content |
| AD-02 | Between complete sections near the middle, for guides with at least 400 body words and four sections |
| AD-03 | After the article's related reading |
| AD-04 | Reserved; the single-column design has no desktop sidebar. Enabling this record fails the build. |

## Preparing a future direct campaign

Use a reviewed branch and keep the placement disabled until the manager approves the campaign. Record manager authorization, privacy review, asset-rights review, and the Google applicability decision in `reviews` with keys `manager`, `privacy`, `asset_rights`, and `google_applicability`. Use public, non-sensitive references. Separately approve each target guide in the rights register (the release gate expects `ad_status: approved` and `candidate_only: false`). All current candidates remain on hold.

Prepare a licensed static PNG, JPEG or WebP under `assets/ads/`. Document its source and commercial-use evidence. Record actual dimensions and SHA-256. Use a genuinely local image, without tracking code, and review the destination. The production Direct renderer supports an existing local page or an HTTPS link activated by the user. Its image, sponsor label and space are rendered in the initial HTML. Here is the shape of an approved placement record, with deliberately incomplete sample values:

```json
{
  "enabled": false,
  "pages": ["guides/what-is-an-arg.html"],
  "provider": "direct",
  "creative": {
    "image": "assets/ads/sponsor.png",
    "destination": "https://sponsor.example/",
    "sponsor": "Sponsor name",
    "alt": "Describe the banner's message",
    "source": "Source reference",
    "rights_reference": "Commercial-use review reference",
    "sha256": "Actual image SHA-256",
    "width": 640,
    "height": 200
  }
}
```

Each slot can use an independent record. Verify the banner content, links, responsive size and empty state in a local copy. Keep the temporary image and configuration out of the release. Avoid remote creatives, pixels, iframes and campaign scripts for Direct. Reverting to `enabled: false` removes its markup at the next build; the stylesheet drops out whenever the page has no active slots.

## AdSense integration gate

`adsense` previews only an inert, fixed-ratio element. A normal build rejects this provider even when review references are filled. Future integration requires a separate release approval, a site-specific privacy/CMP plan, approval for eligible pages and their assets, validation of the account/site status and CSP compatibility, and network/consent/CLS tests. An Analytics preference cannot authorize advertising. No provider configuration, Google ad code or accounts are used by this implementation.

## Preview and rollback

In a disposable copy only, use the `preview_fixture` test helper to create a synthetic local banner and settings, then invoke `build.main(ad_preview=True)` from the scripts directory. Keep the browser and server on loopback and block other requests. The CLI build always uses the release checks. Never publish the preview output. Run the default build and regression checks before committing generated files. If a future campaign causes a regression, disable the affected placement and rebuild; revert the campaign commit through the normal release process if needed.
