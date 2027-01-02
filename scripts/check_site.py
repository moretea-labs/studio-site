#!/usr/bin/env python3
"""Static bilingual site acceptance, without dependencies or network."""
from pathlib import Path
from html.parser import HTMLParser
import json
import sys
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent


class SitePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []
        self.ids = []
        self.sections = []
        self.h1 = 0
        self.titles = 0
        self.canonical = []
        self.languages = {}
        self.meta = {}
        self.schemas = []
        self.json_script = False
        self.json_buffer = ""

    def handle_starttag(self, tag, attrs):
        p = dict(attrs)
        if p.get("id"):
            self.ids.append(p["id"])
        if tag == "section":
            self.sections.append(p)
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.titles += 1
        if tag == "a":
            self.links.append(p)
        if tag == "img":
            self.images.append(p)
        if tag == "link":
            if p.get("rel") == "canonical":
                self.canonical.append(p.get("href"))
            if p.get("rel") == "alternate":
                self.languages[p.get("hreflang")] = p.get("href")
        if tag == "meta":
            self.meta[p.get("name") or p.get("property")] = p.get("content")
        if tag == "script" and p.get("type") == "application/ld+json":
            self.json_script = True
            self.json_buffer = ""

    def handle_data(self, data):
        if self.json_script:
            self.json_buffer += data

    def handle_endtag(self, tag):
        if tag == "script" and self.json_script:
            self.schemas.append(json.loads(self.json_buffer))
            self.json_script = False


def check(value, label):
    if not value:
        raise AssertionError(label)


def check_home(path, lang):
    source = "index.html" if not path else path + "index.html"
    html = (ROOT / source).read_text(encoding="utf8")
    parsed = SitePage()
    parsed.feed(html)
    check('href="/product-site.css?v=20261209-amie-craft"' in html, "versioned product hub stylesheet: " + source)
    url = "https://moretea-lab.tech/" + path
    check('lang="' + lang + '"' in html, "html lang: " + source)
    check(parsed.h1 == 1 and parsed.titles == 1, "headings: " + source)
    check(parsed.canonical == [url], "canonical: " + source)
    check({"zh-CN", "en", "x-default"} <= set(parsed.languages), "hreflang: " + source)
    description = parsed.meta.get("description", "")
    check(60 <= len(description) <= 170, "description length: " + source)
    check(parsed.meta.get("og:url") == url, "Open Graph canonical: " + source)
    social = "https://moretea-lab.tech/assets/og-home-zh.png" if lang == "zh-CN" else "https://moretea-lab.tech/assets/og-home-en.png"
    check(parsed.meta.get("og:image") == social and parsed.meta.get("twitter:image") == social, "localized product hub social image: " + source)
    check(parsed.meta.get("og:image:width") == "1200" and parsed.meta.get("og:image:height") == "630", "social image dimensions metadata: " + source)
    check(len(parsed.schemas) == 2 and all(schema.get("@context") == "https://schema.org" for schema in parsed.schemas), "homepage JSON-LD: " + source)
    organization = next((schema for schema in parsed.schemas if schema.get("@type") == "Organization"), None)
    item_list = next((schema for schema in parsed.schemas if schema.get("@type") == "ItemList"), None)
    check(organization and organization.get("url") == "https://moretea-lab.tech/", "Organization schema: " + source)
    items = item_list.get("itemListElement", []) if item_list else []
    expected_names = {"Forge", "Avela" if lang == "zh-CN" else "Avela Meds", "TempoVela", "小小纪念日" if lang == "zh-CN" else "Tiny Moments", "肾宝保" if lang == "zh-CN" else "Shenbaobao", "Leafspan"}
    check(len(items) == 6 and {item.get("name") for item in items} == expected_names, "public product ItemList schema: " + source)
    check('class="hub-hero wrap"' in html and 'class="hero-stage"' in html, "Amie + Craft hero and stage preview: " + source)
    check('href="https://moretea-lab.tech/forge/"' in html if lang == "zh-CN" else 'href="https://moretea-lab.tech/en/forge/"' in html, "Forge standalone subdomain: " + source)
    check('class="available-grid"' in html and all(f'id="{product_id}"' in html for product_id in ("forge", "avela", "shenbaobao", "tempovela", "tinymoments", "leafspan")), "six products in catalogue: " + source)
    check(all(f'id="{excluded_id}"' not in html for excluded_id in ("veilspace", "translatedesk", "agentmail")), "excluded plugins omitted from homepage: " + source)
    check(all(f'id="{filter_id}"' in html for filter_id in ("filter-all", "filter-ai", "filter-health", "filter-life")), "category filters present: " + source)
    check('v1.9.0' in html and 'v1.0.7' in html, "verified product versions: " + source)
    check('id="product-palette"' in html and 'src="/hub.js"' in html, "quick product palette switcher: " + source)
    tempo_store = "https://apps.apple.com/app/id6831952477"
    avela_store = "https://apps.apple.com/cn/app/id6775778505" if lang == "zh-CN" else "https://apps.apple.com/us/app/id6775778505"
    check(any(a.get("href") == tempo_store for a in parsed.links), "TempoVela regional App Store CTA: " + source)
    check(any(a.get("href") == avela_store for a in parsed.links), "Avela regional App Store CTA: " + source)
    check(any("avela.moretea-lab.tech" in a.get("href", "") for a in parsed.links), "Avela official site: " + source)
    check(any(a.get("href") == ("https://moretea-lab.tech/tempovela/" if lang == "zh-CN" else "https://moretea-lab.tech/en/tempovela/") for a in parsed.links), "TempoVela standalone subdomain link: " + source)
    check(any(a.get("href") == "https://apps.apple.com/app/id6796884084" for a in parsed.links), "Tiny Moments App Store CTA: " + source)
    check(any(a.get("href") == "https://apps.apple.com/app/id6771288893" for a in parsed.links), "Shenbaobao App Store CTA: " + source)
    check(any(a.get("href") == ("https://moretea-lab.tech/tinymoments/" if lang == "zh-CN" else "https://moretea-lab.tech/en/tinymoments/") for a in parsed.links), "Tiny Moments standalone subdomain link: " + source)
    check(any(a.get("href") == ("https://moretea-lab.tech/shenbaobao/" if lang == "zh-CN" else "https://moretea-lab.tech/en/shenbaobao/") for a in parsed.links), "Shenbaobao standalone subdomain link: " + source)
    if lang == "en":
        required_images = {
            "/assets/avela-icon.jpg", "/assets/avela-reminder-en.webp", "/assets/avela-today-en.webp",
            "/assets/tempovela-icon.jpg", "/assets/products/tempovela/en-tuner.webp", "/assets/products/tempovela/en-metronome.webp",
        }
    else:
        required_images = {
            "/assets/avela-icon.jpg", "/assets/avela-reminder.webp", "/assets/avela-today.webp",
            "/assets/tempovela-icon.jpg", "/assets/tempovela-explore.jpg", "/assets/tempovela-metronome.jpg",
        }
    actual_images = {image.get("src") for image in parsed.images}
    check(required_images <= actual_images, "authentic first-party product imagery: " + source)
    check("/assets/tempovela-courses.jpg" not in actual_images, "unfinished course screen not promoted: " + source)
    for image in parsed.images:
        check(image.get("alt") and image.get("width") and image.get("height"), "image alt/dimensions: " + source)
        check((ROOT / image.get("src", "").lstrip("/")).is_file(), "image file: " + str(image))
    check(len(parsed.ids) == len(set(parsed.ids)), "duplicate anchor id: " + source)
    check(any(a.get("href") == ("/en/" if lang == "zh-CN" else "/") for a in parsed.links), "language switch: " + source)
    for a in parsed.links:
        href = a.get("href", "")
        check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe href: " + str(a))
        if href.startswith("#"):
            check(href[1:] in parsed.ids, "broken in-page navigation: " + href + " in " + source)
        if a.get("target") == "_blank":
            check("noopener" in a.get("rel", ""), "noopener: " + str(a))
    print("PASS", url, "product hub hierarchy, real release states, updates, first-party screenshots and bilingual SEO")


def check_tempovela(source, url, lang, store_url, social_asset):
    html = (ROOT / source).read_text(encoding="utf8")
    parsed = SitePage()
    parsed.feed(html)
    description = parsed.meta.get("description", "")
    check('lang="' + lang + '"' in html, "TempoVela language: " + source)
    check(parsed.h1 == 1 and parsed.titles == 1, "TempoVela title/headings: " + source)
    check(parsed.canonical == [url], "TempoVela canonical: " + source)
    check({"zh-CN", "en", "x-default"} <= set(parsed.languages), "TempoVela hreflang: " + source)
    check((40 if lang == "zh-CN" else 60) <= len(description) <= 170, "TempoVela description length: " + source)
    check(parsed.meta.get("og:url") == url and parsed.meta.get("og:description") == description, "TempoVela Open Graph: " + source)
    image_url = "https://moretea-lab.tech/" + social_asset
    check(parsed.meta.get("og:image") == image_url and parsed.meta.get("twitter:image") == image_url, "TempoVela social image: " + source)
    check(len(parsed.schemas) >= 2 and any(schema.get("@type") == "SoftwareApplication" and schema.get("name") == "TempoVela" for schema in parsed.schemas), "TempoVela SoftwareApplication schema: " + source)
    check(any(schema.get("@type") == "BreadcrumbList" for schema in parsed.schemas), "TempoVela breadcrumb schema: " + source)
    check(any(a.get("href") == store_url for a in parsed.links), "TempoVela regional App Store CTA: " + source)
    check("iOS" in html, "TempoVela compatibility: " + source)
    check('/tempovela.css' in html and 'tv-console' in html and 'tv-rack' in html and 'tv-score-stage' in html, "TempoVela bespoke studio sections: " + source)
    check("/assets/products/tempovela/" in html, "TempoVela real screenshots: " + source)
    check("/assets/tempovela-courses.jpg" not in html, "TempoVela unfinished course screen not promoted: " + source)
    check("score-following" not in html and "谱面跟拍" not in html, "unfinished score-following not promoted: " + source)
    for image in parsed.images:
        check(image.get("alt") and image.get("width") and image.get("height"), "TempoVela image alt/dimensions: " + source)
        check((ROOT / image.get("src", "").lstrip("/")).is_file(), "TempoVela image file: " + str(image))
    for a in parsed.links:
        href = a.get("href", "")
        check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe TempoVela href: " + str(a))
        if href.startswith("#"):
            check(href[1:] in parsed.ids, "broken TempoVela in-page navigation: " + href + " in " + source)
        if a.get("target") == "_blank":
            check("noopener" in a.get("rel", ""), "noopener: " + str(a))
    print("PASS", url, "product details, real feature scope, regional store CTA and SEO")


def check_shenbaobao(source, url, lang):
    html = (ROOT / source).read_text(encoding="utf8")
    parsed = SitePage()
    parsed.feed(html)
    description = parsed.meta.get("description", "")
    check('lang="' + lang + '"' in html, "Shenbaobao language: " + source)
    check(parsed.h1 == 1 and parsed.titles == 1, "Shenbaobao title/headings: " + source)
    check(parsed.canonical == [url], "Shenbaobao canonical: " + source)
    check({"zh-CN", "en", "x-default"} <= set(parsed.languages), "Shenbaobao hreflang: " + source)
    check((40 if lang == "zh-CN" else 60) <= len(description) <= 170, "Shenbaobao description length: " + source)
    check(parsed.meta.get("og:url") == url and parsed.meta.get("og:description") == description, "Shenbaobao Open Graph: " + source)
    check(len(parsed.schemas) >= 2 and any(schema.get("@type") == "SoftwareApplication" and schema.get("name") in ("肾宝保", "Shenbaobao") for schema in parsed.schemas), "Shenbaobao SoftwareApplication schema: " + source)
    check(any(a.get("href") == "https://apps.apple.com/app/id6771288893" for a in parsed.links), "Shenbaobao App Store CTA: " + source)
    check(any(a.get("href") == "/shenbaobao/support/" for a in parsed.links), "Shenbaobao support center: " + source)
    check(any(a.get("href") == "/shenbaobao/privacy/" for a in parsed.links), "Shenbaobao privacy policy: " + source)
    boundary = ("iOS" in html and "本地" in html) if lang == "zh-CN" else ("iOS" in html and "local" in html.lower())
    check(boundary, "Shenbaobao compatibility and local-first boundary: " + source)
    check('class="p-showcases wrap"' in html and 'p-stage-band' in html and 'p-switcher-band' in html, "Shenbaobao visual-first sections: " + source)
    expected_language_link = "/en/" if lang == "zh-CN" else "/"
    check(any(a.get("href") == expected_language_link for a in parsed.links), "Shenbaobao language switch: " + source)
    for a in parsed.links:
        href = a.get("href", "")
        check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe Shenbaobao href: " + str(a))
        if href.startswith("#"):
            check(href[1:] in parsed.ids, "broken Shenbaobao in-page navigation: " + href + " in " + source)
        if a.get("target") == "_blank":
            check("noopener" in a.get("rel", ""), "Shenbaobao noopener: " + str(a))
    print("PASS", url, "public product scope, local-first privacy, App Store CTA and bilingual SEO")



def check_shinkokusnap(source, url, lang, lang_switch):
    html = (ROOT / source).read_text(encoding="utf8")
    parsed = SitePage()
    parsed.feed(html)
    description = parsed.meta.get("description", "")
    check('lang="' + lang + '"' in html, "ShinkokuSnap language: " + source)
    check(parsed.h1 == 1 and parsed.titles == 1, "ShinkokuSnap title/headings: " + source)
    check(parsed.canonical == [url], "ShinkokuSnap canonical: " + source)
    check({"ja", "en", "x-default"} <= set(parsed.languages), "ShinkokuSnap hreflang: " + source)
    check(60 <= len(description) <= 200, "ShinkokuSnap description length: " + source)
    check('class="theme-shinkokusnap"' in html, "ShinkokuSnap theme class: " + source)
    check("standalone-product.css?v=20270102-wave3" in html, "ShinkokuSnap Wave 3 CSS cache-bust: " + source)
    check(any(schema.get("@type") == "FAQPage" for schema in parsed.schemas), "ShinkokuSnap FAQPage schema: " + source)
    check(parsed.meta.get("og:url") == url and len(parsed.meta.get("og:description", "")) >= 30, "ShinkokuSnap Open Graph: " + source)
    check(any(a.get("href") == lang_switch for a in parsed.links), "ShinkokuSnap language switch: " + source)
    for a in parsed.links:
        href = a.get("href", "")
        check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe ShinkokuSnap href: " + str(a))
        if href.startswith("#"):
            check(href[1:] in parsed.ids, "broken ShinkokuSnap in-page navigation: " + href + " in " + source)
        if a.get("target") == "_blank":
            check("noopener" in a.get("rel", ""), "ShinkokuSnap noopener: " + str(a))
    print("PASS", url, "ShinkokuSnap Wave 3 theme, FAQPage JSON-LD, bilingual SEO and links")

def run():
    check_home("", "zh-CN")
    check_home("en/", "en")
    css = (ROOT / "styles.css").read_text(encoding="utf8")
    product_css = (ROOT / "product-site.css").read_text(encoding="utf8")
    check("prefers-reduced-motion: reduce" in css and "prefers-reduced-motion: reduce" in product_css, "reduced motion support")
    check(":focus-visible" in css, "visible keyboard focus")
    check("@media (max-width: 760px)" in product_css and ".available-grid" in product_css, "responsive product hub")
    check(".hero-stage" in product_css and ".available-card" in product_css and ".guides-grid" in product_css, "Amie + Craft hub layout")
    check(".tempo-hero" in product_css and ".tempo-features" in product_css, "TempoVela product-detail layout")
    check(".mockup-mac" in product_css and ".mockup-phone" in product_css and ".shenbao-hero" in product_css, "UI placeholder mockups and Shenbaobao detail layout")
    check(".eyebrow {" in css, "shared legal page eyebrow style")
    def css_rule(selector):
        start = css.index(selector + " {")
        return css[start:css.index("}", start) + 1]

    for selector, label in (
        (".site-nav a", "header navigation"),
        (".product-link", "product actions"),
        (".footer-inner nav a", "footer navigation"),
        (".policy footer a, .support footer a", "legal-page footer navigation"),
    ):
        rule = css_rule(selector)
        check("min-width: 44px;" in rule and "min-height: 44px;" in rule, "44x44px " + label + " targets")
    for selector, label in ((".brand", "header brand"), (".footer-brand", "footer brand"), (".skip-link", "skip link")):
        check("min-height: 44px;" in css_rule(selector), "44px " + label + " target height")
    check("min-height: 34px !important" not in css, "language switch retains shared navigation target")
    check("@media (hover: hover)" in css, "hover-only product motion")

    page_specs = [
        ("veilspace/privacy/index.html", "https://moretea-lab.tech/veilspace/privacy/", "Veilspace Privacy Policy — Moretea Lab", "privacy"),
        ("veilspace/support/index.html", "https://moretea-lab.tech/veilspace/support/", "Veilspace Support — Moretea Lab", "support"),
    ]
    for source, url, title, kind in page_specs:
        html = (ROOT / source).read_text(encoding="utf8")
        check('href="/styles.css?v=20261118-portfolio"' in html, "versioned shared stylesheet: " + url)
        parsed = SitePage()
        parsed.feed(html)
        description = parsed.meta.get("description", "")
        check('lang="en"' in html, "html lang: " + source)
        check('class="site-header wrap"' in html and 'class="site-nav"' in html, "shared site header: " + source)
        check('class="brand-mark"' in html and 'class="brand-name"' in html, "shared brand styling: " + source)
        check(parsed.h1 == 1 and parsed.titles == 1, "headings: " + source)
        check(parsed.canonical == [url], "canonical: " + source)
        check(90 <= len(description) <= 160, "description length: " + source)
        check(parsed.meta.get("og:type") == "website", "Open Graph type: " + source)
        check(parsed.meta.get("og:title") == title, "Open Graph title: " + source)
        check(parsed.meta.get("og:description") == description, "Open Graph description: " + source)
        check(parsed.meta.get("og:url") == url, "Open Graph canonical: " + source)
        check(parsed.meta.get("og:image") == "https://moretea-lab.tech/assets/og-studio.png", "social image: " + source)
        check('lang="zh-CN"' in html, "Chinese language section: " + source)
        if kind == "privacy":
            check("Chrome Web Store Limited Use" in html, "privacy disclosure: " + source)
            check(any(a.get("href") == "/veilspace/support/" for a in parsed.links), "privacy support link")
            check('id="中文"' in html and 'class="language-title"' in html, "Chinese policy heading")
        else:
            check("中文支持" in html, "Chinese support content")
            check(any(a.get("href") == "/veilspace/privacy/" for a in parsed.links), "support privacy link")
            support_actions = [a for a in parsed.links if "github.com/moretea-labs/studio-site/issues/new" in a.get("href", "")]
            check(len(support_actions) == 2 and all("action" in a.get("class", "").split() for a in support_actions), "bilingual support CTAs")
            check("Do not include passwords, private URLs, personal health information" in html, "support privacy warning")
        for a in parsed.links:
            href = a.get("href", "")
            check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe href: " + str(a))
            if href.startswith("#"):
                check(href[1:] in parsed.ids, "broken in-page navigation: " + href + " in " + source)
            if a.get("target") == "_blank":
                check("noopener" in a.get("rel", ""), "noopener: " + str(a))
        print("PASS", url, "SEO, bilingual content, links")

    forge_specs = [
        ("forge/index.html", "https://moretea-lab.tech/forge/", "zh-CN", "assets/forge-og-zh.png"),
        ("en/forge/index.html", "https://moretea-lab.tech/en/forge/", "en", "assets/forge-og-en.png"),
    ]
    for source, url, lang, social_asset in forge_specs:
        html = (ROOT / source).read_text(encoding="utf8")
        parsed = SitePage()
        parsed.feed(html)
        description = parsed.meta.get("description", "")
        check(f'lang="{lang}"' in html, "Forge page language: " + source)
        check(parsed.h1 == 1 and parsed.titles == 1, "Forge page heading/title: " + source)
        check(parsed.canonical == [url], "Forge canonical: " + source)
        check({"zh-CN", "en", "x-default"} <= set(parsed.languages), "Forge hreflang: " + source)
        check((40 if lang == "zh-CN" else 60) <= len(description) <= 170, "Forge description length: " + source)
        check(parsed.meta.get("og:url") == url and parsed.meta.get("og:description") == description, "Forge Open Graph metadata: " + source)
        check(parsed.meta.get("og:image") == "https://moretea-lab.tech/" + social_asset, "Forge social image: " + source)
        check(parsed.meta.get("twitter:image") == parsed.meta.get("og:image"), "Forge Twitter image: " + source)
        check(len(parsed.schemas) >= 2, "Forge structured data: " + source)
        check(any(schema.get("@type") == "SoftwareApplication" and schema.get("softwareVersion") in ("1.9.0", "v1.9.0") for schema in parsed.schemas), "Forge SoftwareApplication schema: " + source)
        check("git clone https://github.com/moretea-labs/forge.git" in html or "npm install -g @moretea-labs/forge@latest" in html, "Forge installation command: " + source)
        check("github.com/moretea-labs/forge" in html, "Forge official links: " + source)
        for a in parsed.links:
            href = a.get("href", "")
            check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe Forge href: " + str(a))
            if href.startswith("#"):
                check(href[1:] in parsed.ids, "broken Forge in-page navigation: " + href + " in " + source)
            if a.get("target") == "_blank":
                check("noopener" in a.get("rel", ""), "Forge noopener: " + str(a))
        check((ROOT / social_asset).is_file(), "Forge social image asset: " + social_asset)
        print("PASS", url, "localized SEO, structured data, installation and official links")

    tempo_specs = [
        ("tempovela/index.html", "https://moretea-lab.tech/tempovela/", "zh-CN", "https://apps.apple.com/app/id6831952477", "assets/og-tempovela-zh.png"),
        ("en/tempovela/index.html", "https://moretea-lab.tech/en/tempovela/", "en", "https://apps.apple.com/app/id6831952477", "assets/og-tempovela-en.png"),
    ]
    for source, url, lang, store_url, social_asset in tempo_specs:
        check_tempovela(source, url, lang, store_url, social_asset)
        check((ROOT / social_asset).is_file(), "TempoVela social asset: " + social_asset)

    shenbao_specs = [
        ("shenbaobao/index.html", "https://moretea-lab.tech/shenbaobao/", "zh-CN"),
        ("en/shenbaobao/index.html", "https://moretea-lab.tech/en/shenbaobao/", "en"),
    ]
    for source, url, lang in shenbao_specs:
        check_shenbaobao(source, url, lang)

    shinkoku_specs = [
        ("shinkokusnap/index.html", "https://moretea-lab.tech/shinkokusnap/", "ja", "/en/shinkokusnap/"),
        ("en/shinkokusnap/index.html", "https://moretea-lab.tech/en/shinkokusnap/", "en", "/shinkokusnap/"),
    ]
    for source, url, lang, lang_switch in shinkoku_specs:
        check_shinkokusnap(source, url, lang, lang_switch)

    subpage_specs = [
        ("avela/index.html", "https://moretea-lab.tech/avela/", "zh-CN", "/en/avela/"),
        ("en/avela/index.html", "https://moretea-lab.tech/en/avela/", "en", "/avela/"),
        ("leafspan/index.html", "https://moretea-lab.tech/leafspan/", "zh-CN", "/en/"),
        ("en/leafspan/index.html", "https://moretea-lab.tech/en/leafspan/", "en", "/"),
        ("tinymoments/index.html", "https://moretea-lab.tech/tinymoments/", "zh-CN", "/en/"),
        ("en/tinymoments/index.html", "https://moretea-lab.tech/en/tinymoments/", "en", "/"),
    ]
    for source, url, lang, lang_switch in subpage_specs:
        html = (ROOT / source).read_text(encoding="utf8")
        parsed = SitePage()
        parsed.feed(html)
        description = parsed.meta.get("description", "")
        check(f'lang="{lang}"' in html, "subpage language: " + source)
        check(parsed.h1 == 1 and parsed.titles == 1, "subpage heading/title: " + source)
        check(parsed.canonical == [url], "subpage canonical: " + source)
        check({"zh-CN", "en", "x-default"} <= set(parsed.languages), "subpage hreflang: " + source)
        check((40 if lang == "zh-CN" else 60) <= len(description) <= 170, "subpage description length: " + source)
        check(parsed.meta.get("og:url") == url and parsed.meta.get("og:description") == description, "subpage Open Graph: " + source)
        og_img = parsed.meta.get("og:image", "")
        check(og_img.startswith("https://moretea-lab.tech/assets/") and parsed.meta.get("twitter:image") == og_img, "subpage social image: " + source)
        check(any(a.get("href") == lang_switch for a in parsed.links), "subpage language switch: " + source)
        for image in parsed.images:
            check(image.get("alt") and image.get("width") and image.get("height"), "subpage image alt/dimensions: " + source)
            check((ROOT / image.get("src", "").lstrip("/")).is_file(), "subpage image file: " + str(image))
        for a in parsed.links:
            href = a.get("href", "")
            check(href.startswith(("/", "#", "https://", "mailto:")), "unsafe subpage href: " + str(a))
            if href.startswith("#"):
                check(href[1:] in parsed.ids, "broken subpage in-page navigation: " + href + " in " + source)
            if a.get("target") == "_blank":
                check("noopener" in a.get("rel", ""), "subpage noopener: " + str(a))
        print("PASS", url, "bilingual product detail SEO, Open Graph, images and links")

    sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
    check(sitemap.tag.endswith("urlset"), "sitemap root")
    check(all(node.tag.endswith("url") for node in sitemap), "sitemap URL entries")
    check(not (sitemap.text or "").strip() and all(not (node.tail or "").strip() for node in sitemap), "sitemap whitespace")
    sitemap_ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    sitemap_urls = {node.text for node in sitemap.iter(sitemap_ns)}
    required_urls = {
        "https://moretea-lab.tech/",
        "https://moretea-lab.tech/en/",
        "https://moretea-lab.tech/forge/",
        "https://moretea-lab.tech/en/forge/",
        "https://moretea-lab.tech/tempovela/",
        "https://moretea-lab.tech/en/tempovela/",
        "https://moretea-lab.tech/shenbaobao/",
        "https://moretea-lab.tech/en/shenbaobao/",
        "https://moretea-lab.tech/avela/",
        "https://moretea-lab.tech/en/avela/",
        "https://moretea-lab.tech/leafspan/",
        "https://moretea-lab.tech/en/leafspan/",
        "https://moretea-lab.tech/tinymoments/",
        "https://moretea-lab.tech/en/tinymoments/",
        "https://moretea-lab.tech/shinkokusnap/",
        "https://moretea-lab.tech/en/shinkokusnap/",
        "https://moretea-lab.tech/veilspace/privacy/",
        "https://moretea-lab.tech/veilspace/support/",
    }
    check(required_urls <= sitemap_urls, "sitemap page coverage")
    robots = (ROOT / "robots.txt").read_text(encoding="utf8").splitlines()
    check("User-agent: *" in robots and "Allow: /" in robots and "Sitemap: https://moretea-lab.tech/sitemap.xml" in robots, "robots")
    check((ROOT / "favicon.svg").is_file() and (ROOT / "assets/og-studio.png").is_file(), "legal social assets")
    for asset in ("og-home-zh.png", "og-home-en.png", "og-tempovela-zh.png", "og-tempovela-en.png", "og-shenbaobao-zh.png", "og-shenbaobao-en.png", "og-tinymoments-zh.png", "og-tinymoments-en.png"):
        social_data = (ROOT / "assets" / asset).read_bytes()
        check(len(social_data) >= 24 and social_data[:8] == bytes.fromhex("89504e470d0a1a0a") and struct.unpack(">II", social_data[16:24]) == (1200, 630), "product social image dimensions: " + asset)
    vercel = json.loads((ROOT / "vercel.json").read_text(encoding="utf8"))
    expected_asset_cache = "public, max-age=86400, s-maxage=604800, stale-while-revalidate=86400"
    expected_css_cache = "public, max-age=0, must-revalidate"

    def has_cache_rule(source, expected_cache):
        if any(
            rule.get("source") == source and any(
                header.get("key", "").lower() == "cache-control" and header.get("value") == expected_cache
                for header in rule.get("headers", [])
            )
            for rule in vercel.get("headers", [])
        ):
            return True
        return any(
            rule.get("src") == source and any(
                k.lower() == "cache-control" and v == expected_cache
                for k, v in (rule.get("headers") or {}).items()
            )
            for rule in vercel.get("routes", [])
        )

    for source in ["/assets/(.*)", "/favicon.svg"]:
        check(has_cache_rule(source, expected_asset_cache), "static asset cache policy: " + source)
    check(has_cache_rule("/styles.css", expected_css_cache), "stylesheet revalidation cache policy")
    check(has_cache_rule("/product-site.css", expected_css_cache), "product stylesheet revalidation cache policy")
    print("PASS sitemap, robots, static asset cache headers, social image")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except (AssertionError, OSError, ET.ParseError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        sys.exit(1)
