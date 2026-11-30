# curiosity.kiwi

Website for **Curiosity Limited** — the investment and management company of
Justin Flitter.

## What this is

A single static HTML page. No build step, no framework, no dependencies, no
external network requests, no JavaScript of its own. Open `index.html` in a
browser and it works. On the live site, Cloudflare injects its Web Analytics
beacon (deferred, from static.cloudflareinsights.com); the CSP in
`netlify.toml` allows that script and its reporting endpoint.

```
index.html          the whole site — markup and CSS, inline
favicon.svg         ring-and-dot mark
assets/             responsive WebP + JPEG derivatives, and the social preview
tools/gen-images.py one-off script that produces assets/ from Images/
netlify.toml        headers, caching, www redirect
robots.txt          crawler rules, incl. explicit allows for AI crawlers
sitemap.xml         single URL
llms.txt            structured plain-text summary for LLMs and AI search
```

Stack and conventions deliberately match [justinflitter.com](https://justinflitter.com)
so the two sites are maintained the same way.

## Measured performance

Lighthouse 13.4.1, run against the deployed site at https://curiosity.kiwi/:

| Category | Mobile | Desktop |
| --- | --- | --- |
| Performance | 100 | 100 |
| Accessibility | 100 | 100 |
| Best Practices | 100 | 100 |
| SEO | 100 | 100 |
| Agentic Browsing | 100 | 100 |

Mobile: FCP 1.0 s · LCP 1.0 s · TBT 0 ms · CLS 0, with **no** imperfect audits.
Desktop: FCP 0.3 s · LCP 0.3 s · TBT 0 ms · CLS 0.

The first four categories are what pagespeed.web.dev reports. Agentic Browsing
is a newer Lighthouse 13 category; it scores `llms.txt`, among other things.

Desktop reports one non-scoring insight, `image-delivery`: at a 1350 px viewport
the browser picks the 1600 px hero variant, which Lighthouse calls 13.5 KB of
waste. It attributes 0 ms to both FCP and LCP. That is inherent to having
discrete srcset breakpoints and is not worth another variant.

How those numbers are held:

- **No JavaScript of its own**, so Total Blocking Time stays at zero. The only
  script is Cloudflare's deferred analytics beacon, injected at the edge.
- **CSS is inline** in the `<head>`, so nothing blocks the first render.
- **System fonts only** — no webfont download, no flash of unstyled text.
- **The hero image is the LCP element and is preloaded** with `fetchpriority="high"`
  and a matching `imagesrcset`. The 640 px WebP that phones actually download is
  **17 KB**; dark frames compress extremely well.
- **Every image has explicit `width`/`height`**, so layout shift is zero.
- The portrait is `loading="lazy"`; the hero deliberately is not.

If you change the page, re-check it. `npx lighthouse <url>` runs the same engine
as [pagespeed.web.dev](https://pagespeed.web.dev).

> Two Lighthouse *insights* ("efficient cache lifetimes", "document request
> latency") fail when auditing against a local `python3 -m http.server`, which
> sends no `Cache-Control` and no compression. Both are handled in production by
> `netlify.toml` and Netlify's brotli. They do not affect the category scores.

## Design

Everything is driven from one `:root` block at the top of the `<style>` in
`index.html`.

| Token | Value | Role |
| --- | --- | --- |
| `--ink` | `#070B12` | page background |
| `--surface` | `#0D131E` | raised panels (venture cards) |
| `--paper` | `#F3F6FA` | primary text |
| `--muted` | `#98A6BC` | secondary text |
| `--gold` | `#FFC300` | eyebrow labels, rules, the email, accents |

The palette is taken from the stage photography — navy room, gold uplighting —
and shares its gold with justinflitter.com.

Note the inversion from that site: there, gold on off-white is about 1.7:1 and
**never** carries text. Here, gold on `#070B12` is roughly 13:1, so it is safe
for text and does the accent work directly. If you ever lighten the background,
that stops being true.

Typography is a single system-ui grotesk. Hierarchy comes from weight and
letter-spacing only.

## Editing

Edit `index.html` directly. It is the only source of truth.

If you change page content, update `llms.txt` to match — it is the version AI
assistants read, and the two drifting apart is how wrong answers about Curiosity
get published.

### Images

Full-size originals live in `Images/` and are **git-ignored** — they are not
served and would bloat the repo. The optimised derivatives under `assets/` are
what ship.

To regenerate after adding or replacing an original:

```bash
python3 tools/gen-images.py
```

It needs Pillow (`python3 -m pip install Pillow`) and writes WebP + progressive
JPEG at 640/960/1280/1600/2000 for the hero, 320/480/640 for the portrait, plus
`og.jpg` at 1200×630.

Assets are served `immutable` with a one-year cache. If you replace an image,
give it a new filename or it will stay stale in browsers that have already seen
it.

## Deployment

Netlify, from the `main` branch of this repo. No build command; the repo root is
published as-is (`netlify.toml` sets `publish = "."`).

**This is already live and wired up.** curiosity.kiwi resolves to Netlify
(`75.2.60.5`), `www` points at the apex, DNS is at GoDaddy
(`ns29/ns30.domaincontrol.com`), and HTTPS is serving with the security headers
from `netlify.toml` applied. Pushing to `main` redeploys.

## Open questions

Copy that is currently written from what is publicly known, and may want your
own wording:

- **The "What we are" paragraph** describes Curiosity as holding Justin's
  ventures, investments and advisory work. Confirm that is how you want the
  company characterised publicly.
- **Ventures** lists AI New Zealand and the keynote/workshop business. Add any
  other holdings or investments you want named.
- The bio is condensed from justinflitter.com, so the two stay consistent.
