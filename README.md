# curiosity.kiwi

Website for Curiosity.

> **Status: holding page.** The content on the live site is deliberately minimal —
> name, one line, a contact address. It exists so Netlify can be connected and the
> domain mapped. Real copy, brand and structure are still to be decided; see
> [Open questions](#open-questions).

## What this is

A single static HTML page. No build step, no framework, no dependencies, no
external network requests. Open `index.html` in a browser and it works.

```
index.html          the whole site — markup and CSS, inline
favicon.svg         ring-and-dot mark
netlify.toml        headers, caching, www redirect
robots.txt          crawler rules, incl. explicit allows for AI crawlers
sitemap.xml         single URL
```

Stack and conventions deliberately match [justinflitter.com](https://justinflitter.com)
so the two sites are maintained the same way.

## Design

Everything is driven from one `:root` block at the top of the `<style>` in
`index.html`. **This palette is a placeholder** — replace those five colour
values and the whole page re-skins.

| Token | Value | Role |
| --- | --- | --- |
| `--paper` | `#FAF9F6` | page background |
| `--ink` | `#16191F` | all body and heading text |
| `--muted` | `#5F6672` | secondary text |
| `--accent` | `#FF6B35` | fills, dots, the underline under the wordmark |
| `--accent-2` | `#1F6F6B` | rings, focus outlines |

The accent never carries text. At roughly 3:1 against the paper it fails
contrast for body copy, so it is used for fills and rules only and `--ink` does
the text work. Keep that rule if you change the palette.

Typography is a single system-ui grotesk. Hierarchy comes from weight and
letter-spacing only, so there are no webfonts to download and no flash of
unstyled text.

Background animation is three fixed layers — soft colour washes, a drifting dot
grid, and expanding rings. All animate via `transform` and `opacity` only, so
they stay on the compositor. Everything is disabled under
`prefers-reduced-motion`.

## Editing

Edit `index.html` directly. It is the only source of truth.

Assets under `/assets` are served `immutable` with a one-year cache. If you add
an image and later replace it, give it a new filename or it will stay stale in
browsers that have already seen it.

## Deployment

Netlify, from the `main` branch of this repo. No build command; the repo root is
published as-is (`netlify.toml` sets `publish = "."`).

### 1. Connect the repo to Netlify

1. Netlify → **Add new site** → **Import an existing project** → **GitHub**.
2. Authorise the **curiosity-kiwi** GitHub account if prompted, and pick
   `curiosity-kiwi/curiosity`.
3. Branch to deploy: `main`. Leave **build command** empty and **publish
   directory** as `.` — `netlify.toml` already sets both, so the defaults Netlify
   suggests can be accepted as-is.
4. Deploy. Every push to `main` redeploys automatically.

### 2. Map curiosity.kiwi

In Netlify: **Site configuration → Domain management → Add a domain** →
`curiosity.kiwi`. Set the apex (`curiosity.kiwi`, no `www`) as the primary
domain — `netlify.toml` already 301s `www` to the apex.

Then point DNS. Two options:

**Option A — Netlify DNS (simplest).** Netlify shows four nameservers
(`dns1.p0x.nsone.net` … `dns4.p0x.nsone.net`, where `0x` varies per account).
Set those as the nameservers on the `.kiwi` domain at your registrar. Netlify
then manages all records and provisions the certificate.

**Option B — keep DNS at your registrar.** Add:

| Type | Name | Value |
| --- | --- | --- |
| A | `@` | `75.2.60.5` |
| CNAME | `www` | `<your-site-name>.netlify.app` |

Use whatever values the Netlify UI shows on the domain screen rather than
copying these blind — Netlify has changed its load-balancer IP before, and the
UI is authoritative.

Either way, HTTPS is automatic: Netlify provisions a Let's Encrypt certificate
once DNS resolves. Propagation is usually minutes but can take up to 24 hours.
Do not enable HSTS preload at the registrar until the certificate is live — the
`Strict-Transport-Security` header in `netlify.toml` is already set, and
preloading a domain that cannot yet serve HTTPS is painful to undo.

## Open questions

These need answers before the holding page becomes a real site:

- **What is Curiosity?** Product, agency, community, event, something else.
- **Who is it for**, and what should a first-time visitor do.
- **Brand** — name treatment, palette, logo. The current palette is a neutral
  placeholder, not a decision.
- **Copy** — headline, positioning, the one line that explains it.
- **Contact** — the page currently uses `justin@flitter.co.nz`. If there is a
  Curiosity address, swap it.
- **Social preview image** — no `og:image` is set yet, so links shared to
  LinkedIn or Slack will unfurl without a picture. Add `assets/og.jpg` at
  1200×630 and the matching `og:image` tags when branding exists.
