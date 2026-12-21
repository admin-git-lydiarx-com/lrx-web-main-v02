"""Split the LydiaRx v3 wireframe into a static multi-page site.

Usage: python3 -I build_site.py <wireframe.html> <out_dir>
"""
import base64, hashlib, os, re, sys
from bs4 import BeautifulSoup, Comment

src, out = sys.argv[1], sys.argv[2]
soup = BeautifulSoup(open(src, encoding="utf-8").read(), "html.parser")

SITE_URL = "https://www.lydiarx.com/"

PAGES = ["home", "programmes", "pakistan", "questions", "platform", "governance",
         "research", "about", "people", "news", "contact"]
FILE = {p: ("index.html" if p == "home" else f"{p}.html") for p in PAGES}
TITLES = {
    "home": "LydiaRx Genomics | Sovereign genomics, delivered",
    "programmes": "National genome programmes in motion | LydiaRx",
    "pakistan": "Pakistan National Genome Programme | LydiaRx",
    "questions": "Questions governments ask about national genomics | LydiaRx",
    "platform": "Sovereign genomics platform: compute-to-data | LydiaRx",
    "governance": "Genomic data governance and consent | LydiaRx",
    "research": "Governed research access to genomic data | LydiaRx",
    "about": "About LydiaRx Genomics | Sovereign population genomics",
    "people": "Leadership and independent oversight | LydiaRx",
    "news": "News | LydiaRx Genomics",
    "contact": "Contact LydiaRx | Request a briefing",
}
# One search-result description per page
DESCS = {
    "home": "LydiaRx Genomics builds sovereign national genome programmes: in-country sequencing, secure data, published governance and trained teams. No genome leaves.",
    "programmes": "How LydiaRx genome programmes work: a privately financed long-read pilot, a national pangenome built in-country, and a lab and team that stay.",
    "pakistan": "A proposed one-million-genome programme for Pakistan, owned by the State, starting with a 400-genome pilot and the first Pakistani pangenome.",
    "questions": "Straight answers for governments on national genome programmes: who owns the data, what stays after the pilot and how researchers get access.",
    "platform": "Analysis comes to the data. Atlas, Prism and Phylax keep raw genomes on in-country infrastructure and answer researchers' questions without the data moving.",
    "governance": "The Sovereignty and Trust Charter: independent, nationally led genomic data governance, drafted to CIOMS, Helsinki, UNESCO and GA4GH standards.",
    "research": "In-country, purpose-bound access to South Asian and Eurasian cohorts for target validation and discovery. Partners get answers without the data moving.",
    "about": "LydiaRx exists so countries can build population genomics programmes they own: secure, in-country and governed by their own people.",
    "people": "Meet the LydiaRx team behind The 100,000 Genomes Project, Our Future Health, major sequencing partnerships and US$1 billion pharma programmes.",
    "news": "News and announcements from LydiaRx, including progress on the Pakistan National Genome Programme.",
    "contact": "Request a briefing with a LydiaRx founder. Governments, funders, pharmaceutical companies, researchers and press: we reply within two working days.",
}
ORG_JSONLD = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Organization","name":"LydiaRx","legalName":"LydiaRx Ltd","alternateName":["LydiaRx Genomics","Lydia Rx"],"url":"https://www.lydiarx.com/","logo":"https://www.lydiarx.com/assets/512.png","description":"LydiaRx builds sovereign national genome programmes inside the country that owns them.","address":{"@type":"PostalAddress","streetAddress":"21 Church Hill","addressLocality":"London","postalCode":"E17 3AD","addressCountry":"GB"},"sameAs":["https://www.linkedin.com/company/lydiarx/"]}
</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"WebSite","name":"LydiaRx","alternateName":"LydiaRx Genomics","url":"https://www.lydiarx.com/"}
</script>
"""
# Which page each in-page anchor lives on
anchor_page = {}
for sec in soup.select("section.page"):
    for el in sec.select("[id]"):
        anchor_page[el["id"]] = sec["id"]

os.makedirs(os.path.join(out, "assets", "img"), exist_ok=True)

LEGAL_CSS = """
/* Legal pages */
.sec > .wrap.legal{ display:block !important; padding-top:0; padding-bottom:24px; }
.legal > *{ max-width:780px; }
.legal h1{ margin-bottom:8px; }
.legal h3{ margin:30px 0 8px; }
.legal p, .legal li{ line-height:1.6; }
.legal ul{ margin:8px 0 8px 1.4em; padding:0; }
.legal li{ margin:6px 0; }
"""

# ---- shared stylesheet -------------------------------------------------
style = soup.find("style")
css = style.string
css = css.replace(".page{ display:none; } .page.active{ display:block; }", "")
open(os.path.join(out, "assets", "site.css"), "w", encoding="utf-8").write(
    "/* LydiaRx site styles, derived from the website v3 prototype */\n" + css.strip() + "\n" + LEGAL_CSS)

# ---- strip prototype-only material ------------------------------------
for el in soup.select("div.slate"):
    el.decompose()
for el in soup.select("p.note"):
    el.decompose()
for el in soup.select("span.gate"):
    parent = el.parent
    el.decompose()
    if parent and parent.name in ("p", "li", "div") and not parent.get_text(strip=True) and not parent.find(["img", "svg", "a"]):
        parent.decompose()
for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
    c.extract()

# Footer: drop unfilled placeholders and links to policy pages that don't exist yet
for div in soup.select("footer.foot div"):
    for t in div.find_all(string=True):
        if "[address]" in t or "[VAT" in t:
            t.replace_with(re.sub(r"\s*Registered office: \[address\]\.\s*\[VAT number, if registered\.\]", "", t))
FOOTER_LINKS = {"Privacy Policy": "privacy-policy.html", "Terms of Use": "terms-of-service.html"}
for a in soup.select("footer.foot a"):
    if a.get("href") == "#":
        label = a.get_text(strip=True)
        if label in FOOTER_LINKS:
            a["href"] = FOOTER_LINKS[label]
            if label == "Terms of Use":
                ms = soup.new_tag("a", href="modern-slavery.html")
                ms.string = "Modern Slavery Statement"
                a.insert_after(ms)
        else:
            a.decompose()

# Contact: remove placeholder rows; replace the non-working form with an email panel
for li in soup.select("#contact ul.rule li"):
    txt = li.get_text(" ", strip=True)
    if "[Registered office address]" in txt or "[number]" in txt:
        li.decompose()
# Contact form. It posts to the Cloudflare Worker in worker/.
# Leave FORM_SITEKEY empty until the Worker and Turnstile are set up: the page
# then shows an "Email us" button instead of the form.
FORM_SITEKEY = "0x4AAAAAAGCJyxYZ4Y7c0Gbm"
form = soup.select_one("#contact form.lrx-form")
if form:
    script = form.find_next_sibling("script")
    if FORM_SITEKEY:
        form["data-sitekey"] = FORM_SITEKEY
    else:
        if script:
            script.decompose()
        panel = BeautifulSoup(
            '<div class="form" style="border-top:0;padding-top:0">'
            '<h3>Write to us</h3>'
            '<p>Tell us who you are: a government or public institution, a funder or research partner, '
            'a pharmaceutical or biotechnology company, a research institution, or press. '
            'The contact form is being set up. Please check back soon.</p></div>',
            "html.parser")
        form.replace_with(panel)
TURNSTILE_HEAD = (
    '<script>window.lrxTurnstileReady=function(){if(window.__lrxRender)window.__lrxRender();};</script>\n'
    '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js?onload=lrxTurnstileReady&amp;render=explicit" async defer></script>\n'
)

# ---- images: data URIs -> files ----------------------------------------
seen = {}
for img in soup.find_all("img"):
    m = re.match(r"data:image/(jpeg|png);base64,(.+)", img.get("src", ""), re.S)
    if not m:
        continue
    data = base64.b64decode(m.group(2))
    h = hashlib.sha1(data).hexdigest()[:10]
    if h not in seen:
        name = re.sub(r"[^a-z0-9]+", "-", (img.get("alt") or "image").lower()).strip("-") or "image"
        fn = f"{name}-{h}.{'jpg' if m.group(1) == 'jpeg' else 'png'}"
        open(os.path.join(out, "assets", "img", fn), "wb").write(data)
        seen[h] = fn
    img["src"] = f"assets/img/{seen[h]}"
    img["loading"] = "lazy"

# ---- links: hash routes -> files ---------------------------------------
def page_link(pid):
    # Link the home page as "./" so Google sees one address for it, not index.html too
    return "./" if pid == "home" else FILE[pid]

def fix(href):
    if not href or not href.startswith("#"):
        return href
    parts = [p for p in href.split("#") if p]
    if not parts:
        return href
    first = parts[0]
    if first in FILE:
        return page_link(first) + ("#" + parts[1] if len(parts) > 1 else "")
    if first in anchor_page:
        return page_link(anchor_page[first]) + "#" + first
    return href

for a in soup.find_all("a"):
    if a.get("href"):
        a["href"] = fix(a["href"])

ICONS = ('<meta name="color-scheme" content="light dark">\n'
         '<link rel="icon" href="assets/favicon.ico?v=2" sizes="any">\n'
         '<link rel="icon" href="assets/favicon-96x96.png?v=2" type="image/png" sizes="96x96">\n'
         '<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml">\n'
         '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">\n'
         '<meta name="theme-color" content="#0D2438">\n'
         '<link rel="manifest" href="site.webmanifest">\n'
         '<!-- Cloudflare Web Analytics -->'
         '<script type=\'module\' src=\'https://static.cloudflareinsights.com/beacon.min.js\' '
         'data-cf-beacon=\'{"token": "fddc1a71b5e14ee184cf500cac09ab13"}\'></script>'
         '<!-- End Cloudflare Web Analytics -->\n')

# ---- write pages --------------------------------------------------------
desc = soup.find("meta", attrs={"name": "description"})["content"]
for sec in soup.select("section.page"):
    pid = sec["id"]
    sec["class"] = ["page-body"]
    del sec["id"]
    html = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLES[pid]}</title>
<link rel="canonical" href="{SITE_URL}{'' if pid == 'home' else FILE[pid]}">
<meta name="description" content="{DESCS.get(pid, desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="LydiaRx">
<meta property="og:title" content="{TITLES[pid]}">
<meta property="og:description" content="{DESCS.get(pid, desc)}">
<meta property="og:url" content="{SITE_URL}{'' if pid == 'home' else FILE[pid]}">
<meta property="og:image" content="{SITE_URL}assets/512.png">
{ORG_JSONLD if pid == 'home' else ''}
<link rel="stylesheet" href="assets/site.css">
{ICONS}{TURNSTILE_HEAD if (pid == "contact" and FORM_SITEKEY) else ""}</head>
<body id="{pid}">
{sec.decode_contents().strip()}
</body>
</html>
"""
    open(os.path.join(out, FILE[pid]), "w", encoding="utf-8").write(html)

# ---- legal pages (content carried over from the previous site) --------
LEGAL_DESCS = {
    "privacy-policy": "How LydiaRx Ltd collects, uses and protects personal information, including details sent through our contact form.",
    "terms-of-service": "The terms that apply when you use the LydiaRx website.",
    "modern-slavery": "LydiaRx Ltd's statement on preventing modern slavery and human trafficking in our business and supply chains.",
}
LEGAL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "legal")
first = BeautifulSoup(open(os.path.join(out, "news.html"), encoding="utf-8").read(), "html.parser")
header, footer = str(first.header), str(first.footer)
for name in ("privacy-policy", "terms-of-service", "modern-slavery"):
    txt = open(os.path.join(LEGAL_DIR, name + ".html"), encoding="utf-8").read()
    title = re.search(r"<!-- title: (.*?) -->", txt).group(1)
    updated = re.search(r"<!-- updated: (.*?) -->", txt).group(1)
    content = re.sub(r"<!--.*?-->\n?", "", txt).strip()
    html = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | LydiaRx</title>
<meta name="description" content="{LEGAL_DESCS[name]}">
<link rel="canonical" href="{SITE_URL}{name}.html">
<meta name="robots" content="noindex">
<link rel="stylesheet" href="assets/site.css">
{ICONS}</head>
<body id="legal">
{header}
<div class="sec"><div class="wrap legal">
<h1>{title}</h1>
<p class="small muted">{updated}</p>
{content}
</div></div>
{footer}
</body>
</html>
"""
    open(os.path.join(out, name + ".html"), "w", encoding="utf-8").write(html)

# ---- redirects from the previous site's addresses ---------------------
REDIRECTS = {
    "legal/privacy-policy.html": "privacy-policy.html",
    "legal/terms-of-service.html": "terms-of-service.html",
    "legal/modern-slavery.html": "modern-slavery.html",
    "news/index.html": "news.html",
    "products/ai-studio.html": "platform.html",
    "products/demo.html": "platform.html",
    "products/epi.html": "platform.html",
    "products/track-and-trace.html": "platform.html",
    "services/csv.html": "platform.html",
    "services/data-analytics.html": "platform.html",
    "services/it-infrastructure.html": "platform.html",
    "venture-studio/index.html": "about.html",
    "venture-studio/investment-thesis.html": "about.html",
    "venture-studio/portfolio.html": "about.html",
}
for old, new in REDIRECTS.items():
    depth = old.count("/")
    target = "../" * depth + new
    os.makedirs(os.path.join(out, os.path.dirname(old)), exist_ok=True)
    open(os.path.join(out, old), "w", encoding="utf-8").write(
        f'<!doctype html>\n<html lang="en-GB"><head><meta charset="utf-8">'
        f'<meta name="robots" content="noindex"><title>LydiaRx</title>'
        f'<link rel="canonical" href="{SITE_URL}{new}">'
        f'<meta http-equiv="refresh" content="0; url={target}"></head>'
        f'<body><p>This page has moved. <a href="{target}">Continue to LydiaRx</a>.</p></body></html>\n')

# ---- sitemap and robots.txt -------------------------------------------
urls = "".join(
    f"  <url><loc>{SITE_URL}{'' if p == 'home' else FILE[p]}</loc></url>\n" for p in PAGES)
open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
open(os.path.join(out, "robots.txt"), "w", encoding="utf-8").write(
    "User-agent: *\nDisallow:\n\nSitemap: " + SITE_URL + "sitemap.xml\n")

print("pages:", len(soup.select("section.page")), "images:", len(seen))
