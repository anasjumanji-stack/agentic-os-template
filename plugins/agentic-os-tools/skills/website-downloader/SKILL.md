---
name: website-downloader
description: Save a public web page or a small public site (HTML, CSS, JS, images) to a local folder for offline viewing, design reference, or a backup of the owner's own site, using wget. Use when the user says download, save, mirror or clone a website or page, "get this site's source", or wants a competitor store page kept for reference.
---

# Website downloader

Mirrors public pages with `wget`, the same engine the open-source
[Website-downloader](https://github.com/AhmadIbrahiim/Website-downloader) app wraps in a web UI.
Calling wget directly is lighter: no Node server, which matters on a low-RAM machine.

## Before you download

1. Confirm the target is **public** (no login, no paywall, no customer data). Never pass cookies,
   passwords or session tokens to wget.
2. Respect the site: keep `robots=on` (wget's default), add `--wait`, cap size with `--quota`.
3. Downloads are for **reference, study or backup**. Do not republish another site's text,
   photos, logo or design as the owner's own. For a competitor store, extract principles
   (layout, hierarchy, offer structure), then design originally (for example with the `impeccable` skill).
4. Pick the smallest scope that answers the question: one page beats a whole site.

## Install wget

| System | Command |
|---|---|
| Windows | `winget install JernejSimoncic.Wget` |
| macOS | `brew install wget` |
| Debian/Ubuntu | `sudo apt install wget` |

**Windows PowerShell 5.1:** `wget` is an alias of `Invoke-WebRequest`. Type `wget.exe` instead.

## Commands

Set the output folder first, e.g. `downloads/sites/<domain>-<YYYY-MM-DD>/`.

**One page with everything it needs to render** (best default; images on a CDN such as
`cdn.shopify.com` need `--span-hosts` limited by `--domains`):

```bash
wget.exe --page-requisites --convert-links --adjust-extension \
  --span-hosts --domains=example.com,cdn.shopify.com \
  --wait=1 --random-wait --quota=50m \
  -P downloads/sites/example-YYYY-MM-DD "https://example.com/products/item"
```

**Small part of a site** (depth-limited mirror, stays under the start folder):

```bash
wget.exe --mirror --level=2 --convert-links --adjust-extension --page-requisites --no-parent \
  --wait=1 --random-wait --quota=100m \
  -P downloads/sites/example-YYYY-MM-DD "https://example.com/collections/all"
```

Flag meanings: `--mirror` recursive download with timestamps; `--level` caps depth (mirror
alone is unlimited); `--convert-links` rewrites links for offline use; `--adjust-extension`
adds `.html`/`.css`; `--page-requisites` pulls CSS, JS and images; `--no-parent` never climbs
above the start path; `--quota` stops runaway downloads.

Zip the result if the user wants one file: `tar -a -c -f site.zip -C downloads/sites example-YYYY-MM-DD` (Windows 10+) or `zip -r site.zip <folder>`.

## Optional web UI

Only if the user asks for the app itself: clone the repo, `npm install`, `npm start`, open
`http://localhost:3000`. Env vars: `PORT` (3000), `DOWNLOAD_QUOTA` (`100m`),
`DOWNLOAD_TIMEOUT_MS` (300000). Stop the server when done.

## After the download

- Open the main `.html` locally and check it renders; report missing assets (JS-rendered
  content often does not survive a static mirror; say so rather than retrying harder).
- Report: what was saved, folder path, size, page count, and anything that failed.
- For design study, summarise colours, type, spacing and layout in a short DESIGN.md-style note.

## Do not

- Download login-only pages, admin panels, checkout pages, or anything with personal data.
- Hammer a site: no `--wait=0` with deep recursion, no parallel runs.
- Bypass robots.txt, rate limits or bot protection.
