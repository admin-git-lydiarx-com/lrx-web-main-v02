# LydiaRx website

The public LydiaRx website, live at https://www.lydiarx.com. It is generated from the LydiaRx website wireframe (the v3 prototype of 29 October 2026, kept as a Claude artifact) and published by GitHub Pages.

## How changes are made

The wireframe is the master copy of every page's words and design. Changes follow this order:

1. Edit the wireframe first.
2. Rebuild the pages with `tools/build_site.py` (see below).
3. Commit the rebuilt `site/` folder to `main`. GitHub publishes it within a minute or two. Progress shows under the **Actions** tab.

Do not edit the pages in `site/` by hand. The next rebuild from the wireframe overwrites them, and the change is lost.

Two kinds of change do not start in the wireframe:

- **Legal page text** lives in `tools/legal/`. Edit the file there, then rebuild.
- **Contact form behaviour** lives in `worker/`. Cloudflare redeploys the form automatically when that folder changes. No rebuild is needed.

To rebuild:

```
python3 tools/build_site.py <path to the wireframe .html> site
```

It needs Python 3 and BeautifulSoup (`pip install beautifulsoup4`).

## What's here

- `site/`: the published website. 14 pages, redirects from the previous site's addresses, one shared stylesheet (`site/assets/site.css`), images and icons.
- `tools/build_site.py`: builds `site/` from the wireframe. It also adds the legal pages, the redirects, the icons, the Cloudflare analytics script and the contact form switch (`FORM_SITEKEY`).
- `tools/legal/`: the text of the Privacy Policy, Terms of Service and Modern Slavery Statement.
- `worker/`: the Cloudflare Worker behind the Contact page form. Setup steps are in `worker/README.md`.
- `.github/workflows/pages.yml`: publishes `site/` to GitHub Pages on every change to `main`.

## Pages

| Page | File |
|---|---|
| Home | `site/index.html` |
| Programmes in motion | `site/programmes.html` |
| Pakistan National Genome Programme | `site/pakistan.html` |
| Questions governments ask | `site/questions.html` |
| Platform | `site/platform.html` |
| Governance | `site/governance.html` |
| Research access | `site/research.html` |
| About | `site/about.html` |
| The people | `site/people.html` |
| News | `site/news.html` |
| Contact | `site/contact.html` |
| Privacy Policy | `site/privacy-policy.html` |
| Terms of Service | `site/terms-of-service.html` |
| Modern Slavery Statement | `site/modern-slavery.html` |

## Services outside this repo

- **Domain names:** lydiarx.com and lydiarx.ai at Namecheap. lydiarx.ai redirects to lydiarx.com through Cloudflare.
- **Contact form:** Cloudflare Worker `lrx-contact` at forms.lydiarx.ai, with Cloudflare Turnstile and Email Routing. The inbox address and secret key are Cloudflare settings, never stored here.
- **Analytics:** Cloudflare Web Analytics. It uses no cookies.

## Not on the site

These prototype items are left out until they are ready:

- the prototype's internal build notes and amber publish-gate notes
- the VAT number and telephone number
- a Cookie Policy, which is not needed because the site sets no cookies
