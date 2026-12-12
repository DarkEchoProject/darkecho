# Hosting notes

The production base URL is `https://pcbrlab.online/`. The old GitHub Pages project URL is `https://darkechoproject.github.io/darkecho/`. The migration kept page paths relative to the base. The site owner confirmed HTTPS, permanent redirects, and discovery of 104 URLs from the new sitemap in Search Console. Keep the legacy property for migration monitoring. The release workflow reads the production URL from `data/site.json`.

## robots.txt at the host root

The generator writes crawler rules and the configured sitemap URL to `robots.txt`. On the custom root domain it is served at `https://pcbrlab.online/robots.txt`. The generated sitemap must contain only indexable canonical URLs on the new domain. Search Console submission and live redirect checks require separate verification.

## Security policies

Pages include a Content Security Policy through a supported HTML meta tag, without inline executable JavaScript or inline style attributes. JSON-LD has a matching content hash in the policy. The referrer policy is also set through HTML metadata and on video frames. YouTube uses the privacy-enhanced host, and homepage/archive players load on request.

GitHub Pages controls HTTP response headers. A meta policy cannot supply `frame-ancestors`, `X-Content-Type-Options`, or an HTTP `Permissions-Policy`. Those require host-level configuration or a suitable proxy. They have not been represented as repaired by adding unsupported meta tags. The custom domain served HTTPS and redirected HTTP to HTTPS in the December 11, 2026 validation. The sampled HTTPS home-page response did not include Strict-Transport-Security (HSTS), an HTTP Content-Security-Policy or Referrer-Policy, X-Frame-Options, X-Content-Type-Options, or Permissions-Policy. The HTML meta policies described above are part of the generated page.

## Privacy and measurement

The prior `darkecho-analytics-choice-v1` preference is retained. Rejection prevents loading Google Analytics; custom interaction events are sent only after consent. Revocation disables the property, removes the known site Analytics cookies, and reloads to remove the active tag. The change is synchronized to other open site tabs. Video watch pages load a YouTube frame independently of this choice, as explained in the privacy policy.
