#!/usr/bin/env python3
"""Generate visual-first standalone App-native bilingual product websites for Moretea Lab."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261217-polish"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def render_page(cfg: dict, lang: str) -> str:
    is_zh = lang == "zh-CN"
    c = cfg["zh"] if is_zh else cfg["en"]
    sub = cfg["subdomain"]
    base_url = f"https://{sub}.moretea-lab.tech/"
    en_url = f"https://{sub}.moretea-lab.tech/en/"
    url = base_url if is_zh else en_url
    alt_url = "/en/" if is_zh else "/"
    alt_label = "EN" if is_zh else "中文"
    studio_url = "https://moretea-lab.tech/" if is_zh else "https://moretea-lab.tech/en/"

    og_image = f"https://moretea-lab.tech{c['og_image']}"
    og_locale = "zh_CN" if is_zh else "en_US"

    software_schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": c["schema_name"],
        "applicationCategory": cfg["category"],
        "operatingSystem": cfg["os"],
        "url": url,
        "description": c["description"],
        "featureList": c["feature_list"],
        "publisher": {
            "@type": "Organization",
            "name": "Moretea Lab",
            "url": "https://moretea-lab.tech/",
        },
    }
    if c.get("download_url"):
        software_schema["downloadUrl"] = c["download_url"]
    if cfg.get("software_version"):
        software_schema["softwareVersion"] = cfg["software_version"]

    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Moretea Lab", "item": studio_url},
            {"@type": "ListItem", "position": 2, "name": c["name"], "item": url},
        ],
    }

    icon_html = (
        f'<img class="p-brand-icon" src="{cfg["icon"]}" width="32" height="32" alt="{esc(c["name"])} icon">'
        if cfg.get("icon")
        else f'<span class="p-brand-mark" aria-hidden="true">{esc(cfg["mark"])}</span>'
    )

    if cfg["hero_kind"] == "desktop":
        hs = c["hero_shots"][0]
        hero_visual = (
            f'<div class="p-desktop-frame" data-zoom-src="{hs["src"]}" data-zoom-alt="{esc(hs["alt"])}">'
            f'<img src="{hs["src"]}" width="{hs["w"]}" height="{hs["h"]}" alt="{esc(hs["alt"])}" fetchpriority="high">'
            f"</div>"
        )
    else:
        shots_html = "".join(
            f'<div class="p-phone-shot{" is-lead" if idx == 0 else ""}" data-zoom-src="{s["src"]}" data-zoom-alt="{esc(s["alt"])}">'
            f'<img src="{s["src"]}" width="{s["w"]}" height="{s["h"]}" alt="{esc(s["alt"])}"'
            + (' fetchpriority="high">' if idx == 0 else '>')
            + "</div>"
            for idx, s in enumerate(c["hero_shots"])
        )
        hero_visual = f'<div class="p-phone-cluster">{shots_html}</div>'

    cli_html = ""
    if c.get("cli"):
        cmd = c["cli"]
        copy_label = "复制" if is_zh else "Copy"
        copied_label = "已复制 ✓" if is_zh else "Copied ✓"
        cli_html = (
            f'<div class="p-cli-box"><code>{esc(cmd)}</code>'
            f'<button class="p-copy-btn" type="button" data-copy="{esc(cmd)}" '
            f'data-copied-label="{esc(copied_label)}">{esc(copy_label)}</button></div>'
        )

    secondary_btn = ""
    if c.get("secondary_cta"):
        sc = c["secondary_cta"]
        ext = ' target="_blank" rel="noopener"' if sc["href"].startswith("https://") else ""
        secondary_btn = f'<a class="p-btn p-btn-secondary" href="{esc(sc["href"])}"{ext}>{esc(sc["label"])}</a>'

    # Build deduplicated interactive switcher tabs from hero_shots + showcases
    seen_srcs = set()
    tabs = []
    for hs in c["hero_shots"]:
        if hs["src"] not in seen_srcs:
            seen_srcs.add(hs["src"])
            tabs.append({
                "title": hs["alt"],
                "desc": c["subtitle"],
                "src": hs["src"],
                "w": hs["w"],
                "h": hs["h"],
                "alt": hs["alt"],
                "desktop": cfg["hero_kind"] == "desktop",
            })
    for item in c["showcases"]:
        if item["src"] not in seen_srcs:
            seen_srcs.add(item["src"])
            tabs.append({
                "title": item["title"],
                "desc": item["body"],
                "src": item["src"],
                "w": item["w"],
                "h": item["h"],
                "alt": item["alt"],
                "desktop": bool(item.get("desktop")),
            })
    # Add extra TinyMoments 'all' screen if present
    if sub == "tinymoments":
        extra_src = "/assets/products/tinymoments/zh-all.webp" if is_zh else "/assets/products/tinymoments/en-all.webp"
        if extra_src not in seen_srcs:
            tabs.append({
                "title": "全部事件与分类总览" if is_zh else "All countdowns at a glance",
                "desc": "正数日、倒数日与纪念日分区清晰排列。" if is_zh else "Browse upcoming birthdays, milestones, and past days.",
                "src": extra_src,
                "w": 600,
                "h": 1300,
                "alt": "Tiny Moments all events" if not is_zh else "小小纪念日全部事件",
                "desktop": False,
            })

    tabs = tabs[:4]
    first_tab = tabs[0]
    tabs_html = "".join(
        f'<button class="p-tab-btn" type="button" role="tab" aria-selected="{"true" if idx == 0 else "false"}" '
        f'data-tab-src="{t["src"]}" data-tab-alt="{esc(t["alt"])}" data-tab-desktop="{"1" if t["desktop"] else "0"}">'
        f'<strong>{esc(t["title"])}</strong><span>{esc(t["desc"])}</span></button>'
        for idx, t in enumerate(tabs)
    )
    switcher_title = "点开看看真实界面" if is_zh else "Explore real screens"
    switcher_sub = "点击左侧场景切换真机画面，点击图片可放大。" if is_zh else "Switch views on the left or tap any screen to zoom."
    zoom_hint = "点击放大 ↗" if is_zh else "Tap to zoom ↗"

    showcases_html = "".join(
        f'<article class="p-showcase reveal{" is-flip" if idx % 2 == 1 else ""}">'
        f'<div class="p-showcase-copy"><h2>{esc(item["title"])}</h2><p>{esc(item["body"])}</p></div>'
        f'<div class="p-showcase-media{" is-desktop" if item.get("desktop") else ""}" data-zoom-src="{item["src"]}" data-zoom-alt="{esc(item["alt"])}">'
        f'<img src="{item["src"]}" width="{item["w"]}" height="{item["h"]}" alt="{esc(item["alt"])}" loading="lazy" decoding="async">'
        f'</div></article>'
        for idx, item in enumerate(c["showcases"])
    )

    pills_html = "".join(
        f'<li><i class="p-bento-dot" aria-hidden="true"></i><strong>{esc(p)}</strong></li>'
        for p in c["pills"]
    )

    extra_footer_links = "".join(
        f'<a href="{esc(lk["href"])}" target="_blank" rel="noopener">{esc(lk["label"])}</a>'
        for lk in c.get("extra_links", [])
    )

    skip_label = "跳转到主要内容" if is_zh else "Skip to content"

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="{cfg['theme_color']}">
<title>{esc(c['title'])}</title>
<meta name="description" content="{esc(c['description'])}">
<meta name="author" content="Moretea Lab">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="zh-CN" href="{base_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/standalone-product.css?v={CSS_VER}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(c['name'])} · Moretea Lab">
<meta property="og:locale" content="{og_locale}">
<meta property="og:title" content="{esc(c['title'])}">
<meta property="og:description" content="{esc(c['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(c['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(c['title'])}">
<meta name="twitter:description" content="{esc(c['description'])}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">{json.dumps(software_schema, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(breadcrumb_schema, ensure_ascii=False)}</script>
</head>
<body class="{cfg['theme_class']}">
<a class="skip-link" href="#main">{skip_label}</a>
<header class="p-header">
 <div class="p-header-inner wrap">
  <a class="p-brand" href="{'/' if is_zh else '/en/'}" aria-label="{esc(c['name'])}">
   {icon_html}
   <span>{esc(c['name'])}</span>
  </a>
  <nav class="p-nav" aria-label="{'主导航' if is_zh else 'Primary navigation'}">
   <a class="hide-sm" href="{studio_url}">Moretea Lab ↗</a>
   <a class="p-lang" href="{alt_url}" lang="{'en' if is_zh else 'zh-CN'}">{alt_label}</a>
   <a class="p-nav-cta" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['short'])}</a>
  </nav>
 </div>
</header>

<main id="main">
 <section class="p-hero-band" aria-labelledby="hero-title">
  <div class="wrap">
   <div class="p-hero-center">
    <p class="p-kicker">{esc(c['kicker'])}</p>
    <h1 id="hero-title">{esc(c['h1'])}</h1>
    <p class="p-hero-sub">{esc(c['subtitle'])}</p>
    <div class="p-cta-row">
     <a class="p-btn p-btn-primary" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['label'])}</a>
     {secondary_btn}
    </div>
    {cli_html}
   </div>
   <div class="p-hero-visual">{hero_visual}</div>
  </div>
 </section>

 <section class="p-switcher-band wrap reveal" aria-label="{switcher_title}">
  <div class="p-switcher-head">
   <h2>{switcher_title}</h2>
   <p>{switcher_sub}</p>
  </div>
  <div class="p-switcher-grid">
   <div class="p-tab-list" role="tablist" aria-label="{switcher_title}">
    {tabs_html}
   </div>
   <div class="p-switcher-stage{" is-desktop" if first_tab["desktop"] else ""}" data-switcher-stage>
    <img src="{first_tab["src"]}" width="{first_tab["w"]}" height="{first_tab["h"]}" alt="{esc(first_tab["alt"])}" data-switcher-img data-zoom-src="{first_tab["src"]}" data-zoom-alt="{esc(first_tab["alt"])}">
    <span class="p-zoom-chip">{zoom_hint}</span>
   </div>
  </div>
 </section>

 <section class="p-showcases wrap" aria-label="{'产品界面展示' if is_zh else 'Product showcase'}">
  {showcases_html}
 </section>

 <section class="p-bento-wrap wrap reveal" aria-label="{'更多特性' if is_zh else 'Highlights'}">
  <ul class="p-bento">{pills_html}</ul>
 </section>

 <section class="p-stage-band reveal">
  <div class="wrap">
   <h2>{esc(c['closing_title'])}</h2>
   <p>{esc(c['closing_body'])}</p>
   <div class="p-cta-row">
    <a class="p-btn p-btn-primary" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['label'])}</a>
   </div>
  </div>
 </section>
</main>

<footer class="p-footer">
 <div class="p-footer-inner wrap">
  <span>© 2026 Moretea Lab</span>
  <div class="p-footer-links">
   <a href="{studio_url}">Moretea Lab</a>
   {extra_footer_links}
   <a href="{alt_url}">{alt_label}</a>
  </div>
 </div>
</footer>
<aside class="p-mobile-dock" aria-label="{esc(c['name'])}">
 <div class="p-mobile-dock-info"><strong>{esc(c['name'])}</strong><span>{esc(c['kicker'])}</span></div>
 <a class="p-mobile-dock-btn" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['short'])} ↗</a>
</aside>
<dialog class="p-lightbox" id="p-lightbox" aria-label="{'放大预览' if is_zh else 'Enlarged screenshot'}">
 <button class="p-lightbox-close" type="button" data-lb-close aria-label="{'关闭' if is_zh else 'Close'}">×</button>
 <div class="p-lightbox-inner">
  <img src="{first_tab["src"]}" width="{first_tab["w"]}" height="{first_tab["h"]}" alt="{esc(first_tab["alt"])}" data-lb-img>
  <p class="p-lightbox-cap" data-lb-cap></p>
 </div>
</dialog>
<script>
(function () {{
  var hdr = document.querySelector('.p-header');
  if (hdr) {{
    var onScroll = function () {{ hdr.classList.toggle('is-scrolled', window.scrollY > 12); }};
    onScroll();
    window.addEventListener('scroll', onScroll, {{ passive: true }});
  }}
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {{
    var io = new IntersectionObserver(function (entries) {{
      entries.forEach(function (e) {{
        if (e.isIntersecting) {{
          e.target.classList.add('is-visible');
          io.unobserve(e.target);
        }}
      }});
    }}, {{ threshold: 0.12, rootMargin: '0px 0px -30px 0px' }});
    reveals.forEach(function (el) {{ io.observe(el); }});
  }} else {{
    reveals.forEach(function (el) {{ el.classList.add('is-visible'); }});
  }}

  var stage = document.querySelector('[data-switcher-stage]');
  var stageImg = document.querySelector('[data-switcher-img]');
  var tabBtns = document.querySelectorAll('.p-tab-btn');
  if (stage && stageImg && tabBtns.length) {{
    tabBtns.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        if (btn.getAttribute('aria-selected') === 'true') return;
        tabBtns.forEach(function (b) {{ b.setAttribute('aria-selected', 'false'); }});
        btn.setAttribute('aria-selected', 'true');
        var nextSrc = btn.getAttribute('data-tab-src');
        var nextAlt = btn.getAttribute('data-tab-alt') || '';
        var isDesktop = btn.getAttribute('data-tab-desktop') === '1';
        stageImg.classList.add('is-switching');
        setTimeout(function () {{
          stageImg.src = nextSrc;
          stageImg.alt = nextAlt;
          stageImg.setAttribute('data-zoom-src', nextSrc);
          stageImg.setAttribute('data-zoom-alt', nextAlt);
          stage.classList.toggle('is-desktop', isDesktop);
          stageImg.classList.remove('is-switching');
        }}, 160);
      }});
      btn.addEventListener('keydown', function (ev) {{
        var arr = Array.prototype.slice.call(tabBtns);
        var i = arr.indexOf(btn);
        var next = -1;
        if (ev.key === 'ArrowDown' || ev.key === 'ArrowRight') next = (i + 1) % arr.length;
        if (ev.key === 'ArrowUp' || ev.key === 'ArrowLeft') next = (i - 1 + arr.length) % arr.length;
        if (next >= 0) {{ ev.preventDefault(); arr[next].focus(); arr[next].click(); }}
      }});
    }});
  }}

  var lb = document.getElementById('p-lightbox');
  var lbImg = document.querySelector('[data-lb-img]');
  var lbCap = document.querySelector('[data-lb-cap]');
  if (lb && lbImg) {{
    document.addEventListener('click', function (e) {{
      var trigger = e.target.closest('[data-zoom-src]');
      if (!trigger) return;
      var src = trigger.getAttribute('data-zoom-src');
      var alt = trigger.getAttribute('data-zoom-alt') || '';
      if (!src) return;
      lbImg.src = src;
      lbImg.alt = alt;
      if (lbCap) lbCap.textContent = alt;
      if (lb.showModal) lb.showModal();
    }});
    var closeBtn = document.querySelector('[data-lb-close]');
    if (closeBtn) closeBtn.addEventListener('click', function () {{ lb.close(); }});
    lb.addEventListener('click', function (e) {{
      if (e.target === lb) lb.close();
    }});
  }}
}})();
document.querySelectorAll('[data-copy]').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var val = btn.getAttribute('data-copy');
    var done = btn.getAttribute('data-copied-label') || 'Copied';
    var orig = btn.textContent;
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(val).then(function () {{
        btn.textContent = done;
        setTimeout(function () {{ btn.textContent = orig; }}, 1800);
      }});
    }}
  }});
}});
</script>
<script defer src="/analytics.js?v=20270102"></script>
<script defer src="/_vercel/insights/script.js"></script>
</body>
</html>
"""


PRODUCTS = [
    {
        "slug": "leafspan",
        "subdomain": "leafspan",
        "theme_class": "theme-leafspan",
        "theme_color": "#F7F3EE",
        "icon": "/assets/products/leafspan/icon.webp",
        "category": "ProductivityApplication",
        "os": "macOS, iOS, iPadOS",
        "hero_kind": "desktop",
        "zh": {
            "name": "Leafspan 书叶笔记",
            "schema_name": "Leafspan",
            "title": "Leafspan — 原生本地优先 PDF 批注、所见即所得 Markdown 与导图工作台",
            "description": "Leafspan 是专为 macOS、iPhone 与 iPad 打造的本地优先知识工作台：PDF 原文双向链接回跳、Typora 式所见即所得 Markdown 与自由导图白板。",
            "feature_list": "PDF 原文双向链接回跳, 所见即所得 Markdown 编辑器, 自由导图白板, 纯本地 SwiftData 存储",
            "og_image": "/assets/products/leafspan/mac-hero.webp",
            "og_alt": "Leafspan Mac 工作台界面",
            "kicker": "macOS · iPhone · iPad",
            "h1": "PDF 与笔记，原生合一。",
            "subtitle": "划重点自动生成页码双链，Typora 级所见即所得编辑，零账号纯本地。",
            "primary_cta": {
                "short": "App Store",
                "label": "前往 App Store 下载",
                "href": "https://apps.apple.com/app/id6831932674",
            },
            "download_url": "https://apps.apple.com/app/id6831932674",
            "hero_shots": [
                {"src": "/assets/products/leafspan/mac-hero.webp", "w": 1600, "h": 1000, "alt": "Leafspan Mac 主工作区"},
            ],
            "showcases": [
                {
                    "title": "点一下，跳回 PDF 原文",
                    "body": "在 PDF 里做的每一条批注，都会自动带着页码和位置回链到笔记。",
                    "src": "/assets/products/leafspan/mac-desktop.webp",
                    "w": 1600,
                    "h": 1000,
                    "alt": "Leafspan Mac PDF 阅读与双向链接笔记",
                    "desktop": True,
                },
                {
                    "title": "随身记录与图谱整理",
                    "body": "iPhone 与 iPad 原生同步打开即写，长文、短记和导图都在同一套本地库。",
                    "src": "/assets/products/leafspan/iphone-hub.webp",
                    "w": 900,
                    "h": 1954,
                    "alt": "Leafspan iPhone 知识中心",
                },
            ],
            "pills": ["PDF 原文页码回跳", "Typora 所见即所得", "自由导图白板", "纯本地无需登录"],
            "closing_title": "把阅读和思考，留在自己手里。",
            "closing_body": "支持 macOS、iPhone 与 iPad 通用安装。",
        },
        "en": {
            "name": "Leafspan",
            "schema_name": "Leafspan",
            "title": "Leafspan — Local PDF Notes, Live Markdown & Mind Maps",
            "description": "Local-first knowledge studio for macOS, iPhone, and iPad with PDF deep backlinks, Typora-style live-preview Markdown, and canvas mind maps.",
            "feature_list": "PDF deep backlinks, Live-preview Markdown editor, Canvas mind maps, Local-first SwiftData storage",
            "og_image": "/assets/products/leafspan/en-workspace.webp",
            "og_alt": "Leafspan macOS workspace in English",
            "kicker": "macOS · iPhone · iPad",
            "h1": "PDFs and notes, natively united.",
            "subtitle": "Deep page backlinks, live-preview Markdown, and mind maps—100% local.",
            "primary_cta": {
                "short": "App Store",
                "label": "Download on the App Store",
                "href": "https://apps.apple.com/app/id6831932674",
            },
            "download_url": "https://apps.apple.com/app/id6831932674",
            "hero_shots": [
                {"src": "/assets/products/leafspan/en-workspace.webp", "w": 1600, "h": 989, "alt": "Leafspan macOS main workspace"},
            ],
            "showcases": [
                {
                    "title": "Jump straight to the source page",
                    "body": "Every PDF highlight creates an instant backlink to its exact page and quote.",
                    "src": "/assets/products/leafspan/en-pdf-cite.webp",
                    "w": 1600,
                    "h": 1023,
                    "alt": "Leafspan macOS PDF study split and drag-to-cite",
                    "desktop": True,
                },
                {
                    "title": "Wiki links and live backlinks",
                    "body": "Connect ideas with [[links]] and inspect every incoming reference in real time.",
                    "src": "/assets/products/leafspan/en-backlinks.webp",
                    "w": 1600,
                    "h": 989,
                    "alt": "Leafspan macOS wiki links and backlinks panel",
                    "desktop": True,
                },
                {
                    "title": "Freeform whiteboard sketching",
                    "body": "Map out concepts visually beside your plain-text Markdown vault.",
                    "src": "/assets/products/leafspan/en-whiteboard.webp",
                    "w": 1600,
                    "h": 989,
                    "alt": "Leafspan macOS handwritten whiteboard",
                    "desktop": True,
                },
                {
                    "title": "Editable mind maps",
                    "body": "Turn notes and outlines into clean, structured mind maps without leaving the app.",
                    "src": "/assets/products/leafspan/en-mindmap.webp",
                    "w": 1600,
                    "h": 1023,
                    "alt": "Leafspan macOS editable mind map",
                    "desktop": True,
                },
                {
                    "title": "Instant full-text search",
                    "body": "Find any phrase across notes, PDFs, and mind maps on Apple Silicon speed.",
                    "src": "/assets/products/leafspan/en-search.webp",
                    "w": 1600,
                    "h": 989,
                    "alt": "Leafspan macOS instant full-text search",
                    "desktop": True,
                },
            ],
            "pills": ["PDF Page Backlinks", "Live-Preview Markdown", "Canvas Mind Maps", "Zero Accounts"],
            "closing_title": "Your library stays yours.",
            "closing_body": "Universal app for Mac, iPhone, and iPad.",
        },
    },
    {
        "slug": "tempovela",
        "subdomain": "tempovela",
        "theme_class": "theme-tempovela",
        "theme_color": "#F8F6F2",
        "icon": "/assets/products/tempovela/icon.webp",
        "category": "MusicApplication",
        "os": "iOS",
        "hero_kind": "phone",
        "zh": {
            "name": "TempoVela",
            "schema_name": "TempoVela",
            "title": "TempoVela — 专业节拍器、高精度调音与洞箫古琴民乐练习台",
            "description": "TempoVela 集零漂移专业节拍器、吉他与民乐高精度调音、洞箫古琴音准跟练与离线乐谱库于一体。",
            "feature_list": "零漂移音频引擎节拍器, 吉他与古琴调音, 洞箫民乐音准跟练, 离线乐谱库",
            "og_image": "/assets/og-tempovela-zh.png",
            "og_alt": "TempoVela 节拍器与调音台",
            "kicker": "iPhone · 专业练琴台",
            "h1": "精准节拍，一目了然。",
            "subtitle": "零漂移音频节拍器、高精度调音器与洞箫古琴音准跟练。",
            "primary_cta": {
                "short": "App Store",
                "label": "前往 App Store 下载",
                "href": "https://apps.apple.com/app/id6831952477",
            },
            "download_url": "https://apps.apple.com/app/id6831952477",
            "hero_shots": [
                {"src": "/assets/products/tempovela/zh-metronome.webp", "w": 600, "h": 1300, "alt": "TempoVela 节拍器主界面"},
                {"src": "/assets/products/tempovela/zh-tuner.webp", "w": 600, "h": 1300, "alt": "TempoVela 高精度调音器"},
                {"src": "/assets/products/tempovela/zh-xiao.webp", "w": 600, "h": 1300, "alt": "TempoVela 洞箫音准跟练"},
            ],
            "showcases": [
                {
                    "title": "听得准，也看得清",
                    "body": "硬件级音频时钟驱动，强弱拍与细分节奏一目了然，后台锁屏稳稳走拍。",
                    "src": "/assets/products/tempovela/zh-metronome.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela 节拍器界面",
                },
                {
                    "title": "洞箫、古琴与吉他，一把搞定",
                    "body": "实时音分指针搭配民乐指法音孔图，吹奏音准偏高偏低实时可见。",
                    "src": "/assets/products/tempovela/zh-xiao.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela 洞箫跟练",
                },
                {
                    "title": "乐谱随时翻，横屏上谱架",
                    "body": "自带离线乐谱夹，打开即练，不必在多个软件之间切来切去。",
                    "src": "/assets/products/tempovela/zh-score.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela 乐谱库",
                },
                {
                    "title": "跟练课程，循序进阶",
                    "body": "内置节奏与音准跟练课程，打开就能跟着节拍完成每日练习。",
                    "src": "/assets/products/tempovela/zh-courses.webp",
                    "w": 840,
                    "h": 1826,
                    "alt": "TempoVela 跟练课程",
                },
            ],
            "pills": ["零漂移音频时钟", "吉他 / 古琴调音", "洞箫音准图谱", "离线乐谱夹"],
            "closing_title": "拿起乐器，现在就开始。",
            "closing_body": "专为 iPhone 练琴场景打磨，打开即可使用。",
        },
        "en": {
            "name": "TempoVela",
            "schema_name": "TempoVela",
            "title": "TempoVela — Precision Metronome, Tuner & Score Follow",
            "description": "Zero-drift metronome, studio-grade guitar and guqin tuner, Xiao pitch trainer, and offline score vault for iPhone.",
            "feature_list": "Zero-drift metronome, Guitar & Guqin tuner, Folk pitch trainer, Offline score library",
            "og_image": "/assets/og-tempovela-en.png",
            "og_alt": "TempoVela Metronome and Tuner",
            "kicker": "iPhone · Practice Studio",
            "h1": "Precision rhythm, at a glance.",
            "subtitle": "Zero-drift metronome, studio tuner, and folk pitch training in one app.",
            "primary_cta": {
                "short": "App Store",
                "label": "Download on the App Store",
                "href": "https://apps.apple.com/app/id6831952477",
            },
            "download_url": "https://apps.apple.com/app/id6831952477",
            "hero_shots": [
                {"src": "/assets/products/tempovela/en-metronome.webp", "w": 600, "h": 1300, "alt": "TempoVela Metronome"},
                {"src": "/assets/products/tempovela/en-tuner.webp", "w": 600, "h": 1300, "alt": "TempoVela Tuner"},
                {"src": "/assets/products/tempovela/en-xiao.webp", "w": 600, "h": 1300, "alt": "TempoVela Xiao Pitch Trainer"},
            ],
            "showcases": [
                {
                    "title": "Rock-solid tempo engine",
                    "body": "Sample-accurate audio clock with clear beat subdivisions and background playback.",
                    "src": "/assets/products/tempovela/en-metronome.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela metronome screen",
                },
                {
                    "title": "Tune guitars, guqin, and xiao",
                    "body": "Live cents needle and fingering chart show pitch drift as you play.",
                    "src": "/assets/products/tempovela/en-tuner.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela precision tuner",
                },
                {
                    "title": "Your scores, ready offline",
                    "body": "Organize sheet music in folders and switch to stage view in one tap.",
                    "src": "/assets/products/tempovela/en-score.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "TempoVela score library",
                },
                {
                    "title": "Guided courses, step by step",
                    "body": "Built-in rhythm and pitch drills help you build daily practice consistency.",
                    "src": "/assets/products/tempovela/en-courses.webp",
                    "w": 840,
                    "h": 1826,
                    "alt": "TempoVela guided courses",
                },
            ],
            "pills": ["Sample-Accurate Beat", "Guitar & Folk Tuner", "Live Pitch Chart", "Offline Score Vault"],
            "closing_title": "Pick up your instrument and play.",
            "closing_body": "Built natively for iPhone.",
        },
    },
    {
        "slug": "shenbaobao",
        "subdomain": "shenbaobao",
        "theme_class": "theme-shenbaobao",
        "theme_color": "#F6F8FC",
        "icon": "/assets/products/shenbaobao/icon.webp",
        "category": "MedicalApplication",
        "os": "iOS",
        "hero_kind": "phone",
        "zh": {
            "name": "肾宝保",
            "schema_name": "肾宝保",
            "title": "肾宝保 — 腹透、血透与慢性肾病日常记录 App",
            "description": "面向腹膜透析、血液透析与慢性肾病患者的 iPhone 日常健康记录工具，本地隐私保存超滤、血压、化验趋势与用药。",
            "feature_list": "腹透与血透超滤记录, 血压与体重趋势, 化验指标对比, 本地隐私存储",
            "og_image": "/assets/og-shenbaobao-zh.png",
            "og_alt": "肾宝保 iPhone 界面",
            "kicker": "iPhone · 腹透 · 血透 · 慢病",
            "h1": "透析与日常，一屏清楚。",
            "subtitle": "超滤、血压、化验趋势与用药提醒，数据全部留在本地。",
            "primary_cta": {
                "short": "App Store",
                "label": "前往 App Store 下载",
                "href": "https://apps.apple.com/app/id6771288893",
            },
            "download_url": "https://apps.apple.com/app/id6771288893",
            "hero_shots": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 600, "h": 1300, "alt": "肾宝保首页透析概览"},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 600, "h": 1300, "alt": "肾宝保化验与趋势"},
            ],
            "showcases": [
                {
                    "title": "超滤和血压，记完就算好",
                    "body": "腹透灌入排出、血透脱水与早晚血压一屏录入，复诊打开就能给医生看。",
                    "src": "/assets/products/shenbaobao/home.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "肾宝保每日记录界面",
                },
                {
                    "title": "肌酐、血钾、磷钙趋势一眼看清",
                    "body": "把每次化验单记成连续曲线，指标波动比翻纸质化验单更直观。",
                    "src": "/assets/products/shenbaobao/trends.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "肾宝保指标趋势曲线",
                },
                {
                    "title": "用药与每日记录，一屏核对",
                    "body": "日常服药、超滤出入量与体重血压集中管理，复诊时直接打开给医生看。",
                    "src": "/assets/products/shenbaobao/medication.webp",
                    "w": 840,
                    "h": 1826,
                    "alt": "肾宝保用药管理界面",
                },
                {
                    "title": "换液、吃药与复查，按时提醒",
                    "body": "按个人透析节律设定本地周期提醒，不打扰也更不易遗漏。",
                    "src": "/assets/products/shenbaobao/reminders.webp",
                    "w": 840,
                    "h": 1826,
                    "alt": "肾宝保透析与用药提醒界面",
                },
            ],
            "pills": ["腹透 / 血透记录", "关键化验趋势", "日常用药提醒", "数据仅存本地"],
            "closing_title": "把复杂记录，留给顺手的工具。",
            "closing_body": "无需注册账号，打开即用。",
            "extra_links": [{"label": "技术支持", "href": "/shenbaobao/support/"}, {"label": "隐私政策", "href": "/shenbaobao/privacy/"}],
        },
        "en": {
            "name": "Shenbaobao",
            "schema_name": "Shenbaobao",
            "title": "Shenbaobao — Local-First Dialysis & Kidney Care Tracker for iPhone",
            "description": "Private iPhone health log for peritoneal dialysis, hemodialysis, lab trends, and daily medications.",
            "feature_list": "Peritoneal & hemodialysis logs, Lab trends, Medication reminders, Local-only privacy",
            "og_image": "/assets/og-shenbaobao-en.png",
            "og_alt": "Shenbaobao iPhone App",
            "kicker": "iPhone · Dialysis & Kidney Care",
            "h1": "Dialysis, tracked with calm.",
            "subtitle": "Ultrafiltration, blood pressure, and lab trends—stored privately on your iPhone.",
            "primary_cta": {
                "short": "App Store",
                "label": "Download on the App Store",
                "href": "https://apps.apple.com/app/id6771288893",
            },
            "download_url": "https://apps.apple.com/app/id6771288893",
            "hero_shots": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 600, "h": 1300, "alt": "Shenbaobao daily overview"},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 600, "h": 1300, "alt": "Shenbaobao lab trends"},
            ],
            "showcases": [
                {
                    "title": "Medications and daily logs in one place",
                    "body": "Keep prescriptions, PD/HD fluid balance, and vitals ready for clinic visits.",
                    "src": "/assets/products/shenbaobao/medication.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "Shenbaobao medication log",
                },
                {
                    "title": "Stay on top of dialysis & lab reminders",
                    "body": "Set calm, recurring schedules for exchanges, meds, and follow-up labs.",
                    "src": "/assets/products/shenbaobao/reminders.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "Shenbaobao dialysis and lab reminders",
                },
            ],
            "pills": ["PD & HD Balance", "Lab Trend Charts", "Medication Reminders", "100% On-Device"],
            "closing_title": "Calm daily tracking, zero accounts.",
            "closing_body": "Your health records stay on your iPhone.",
            "extra_links": [{"label": "Support", "href": "/shenbaobao/support/"}, {"label": "Privacy", "href": "/shenbaobao/privacy/"}],
        },
    },
    {
        "slug": "forge",
        "subdomain": "forge",
        "theme_class": "theme-forge",
        "theme_color": "#F7F7F8",
        "mark": "⌘",
        "software_version": "v1.9.0",
        "category": "DeveloperApplication",
        "os": "macOS",
        "hero_kind": "desktop",
        "zh": {
            "name": "Forge",
            "schema_name": "Forge",
            "title": "Forge — 本地优先的 AI 助手 MCP 执行运行时与原生桌面工作台",
            "description": "开源本地优先 MCP 执行引擎与 macOS 原生工作台，把终端、浏览器接管、代码检查与审批收进统一控制面。",
            "feature_list": "本地优先 MCP 运行时, 仓库工作区隔离, Chrome 与桌面自动化, 可视化审批台",
            "og_image": "/assets/products/forge/workbench-cn.webp",
            "og_alt": "Forge macOS 原生工作台",
            "kicker": "macOS · 开源 MCP 运行时 · v1.9.0",
            "h1": "给 AI 装上可控的本地执行力。",
            "subtitle": "统一管理终端、Git 仓库、物理设备与 Chrome 自动化，全程可审计。",
            "primary_cta": {
                "short": "GitHub",
                "label": "前往 GitHub 获取",
                "href": "https://github.com/moretea-labs/forge",
            },
            "cli": "git clone https://github.com/moretea-labs/forge.git && cd forge",
            "hero_shots": [
                {"src": "/assets/products/forge/workbench-cn.webp", "w": 1600, "h": 1000, "alt": "Forge 原生桌面工作台"},
            ],
            "showcases": [
                {
                    "title": "每次执行，都在清晰的边界内",
                    "body": "按仓库隔离工作目录、限制危险命令，所有高风险操作先经过你的确认。",
                    "src": "/assets/products/forge/workbench-cn.webp",
                    "w": 1600,
                    "h": 1000,
                    "alt": "Forge 工作台与任务视图",
                    "desktop": True,
                },
                {
                    "title": "直接接管你的日常浏览器",
                    "body": "复用已登录的 Chrome 会话、点击表单与上传文件，不用反复登录。",
                    "src": "/assets/products/forge/gui-final.webp",
                    "w": 1600,
                    "h": 1000,
                    "alt": "Forge 浏览器与桌面控制界面",
                    "desktop": True,
                },
            ],
            "pills": ["本地 MCP 运行时", "仓库工作区隔离", "Chrome 原生接管", "全链路日志审计"],
            "closing_title": "开源免费，欢迎 Star 与贡献。",
            "closing_body": "支持 macOS 原生桌面端与标准 MCP 协议。",
            "extra_links": [{"label": "GitHub", "href": "https://github.com/moretea-labs/forge"}],
        },
        "en": {
            "name": "Forge",
            "schema_name": "Forge",
            "title": "Forge — Local-First MCP Execution Runtime & Native macOS Workbench",
            "description": "Open-source local-first MCP runtime and native macOS workbench for bounded shell, Git, browser, and device automation.",
            "feature_list": "Local-first MCP runtime, Repo checkout isolation, Native Chrome control, Auditable approvals",
            "og_image": "/assets/products/forge/workbench-en.webp",
            "og_alt": "Forge macOS Workbench",
            "kicker": "macOS · Open Source MCP Runtime · v1.9.0",
            "h1": "Local execution for AI agents.",
            "subtitle": "Run shell commands, Git repos, and Chrome automation inside clear, auditable guardrails.",
            "primary_cta": {
                "short": "GitHub",
                "label": "View on GitHub",
                "href": "https://github.com/moretea-labs/forge",
            },
            "cli": "git clone https://github.com/moretea-labs/forge.git && cd forge",
            "hero_shots": [
                {"src": "/assets/products/forge/workbench-en.webp", "w": 1600, "h": 1000, "alt": "Forge macOS Workbench"},
            ],
            "showcases": [
                {
                    "title": "Scoped by repo, approved by you",
                    "body": "Isolate checkouts, inspect live process logs, and gate sensitive actions explicitly.",
                    "src": "/assets/products/forge/workbench-en.webp",
                    "w": 1600,
                    "h": 1000,
                    "alt": "Forge workbench overview",
                    "desktop": True,
                },
                {
                    "title": "Automate your real Chrome tabs",
                    "body": "Attach to your signed-in macOS Chrome profile for real multi-step workflows.",
                    "src": "/assets/products/forge/gui-final.webp",
                    "w": 1600,
                    "h": 1000,
                    "alt": "Forge browser and GUI automation",
                    "desktop": True,
                },
            ],
            "pills": ["Local MCP Runtime", "Checkout Isolation", "Real Chrome Attach", "Auditable Logs"],
            "closing_title": "Open source and ready to run.",
            "closing_body": "Built natively for macOS and standard MCP clients.",
            "extra_links": [{"label": "GitHub", "href": "https://github.com/moretea-labs/forge"}],
        },
    },
    {
        "slug": "tinymoments",
        "subdomain": "tinymoments",
        "theme_class": "theme-tinymoments",
        "theme_color": "#FBF8F3",
        "icon": "/assets/products/tinymoments/icon.webp",
        "category": "LifestyleApplication",
        "os": "iOS",
        "hero_kind": "phone",
        "zh": {
            "name": "小小纪念日",
            "schema_name": "小小纪念日",
            "title": "小小纪念日 Tiny Moments — 农历生日自动换算与暖色纸感倒数日",
            "description": "把重要日子温柔地放在桌面：自动换算农历生日与闰月，配备暖色纸感 iPhone 桌面小组件，纯净无广告。",
            "feature_list": "农历生日与闰月自动换算, 暖色纸感桌面小组件, 多节点提前提醒, 纯净无广告",
            "og_image": "/assets/og-tinymoments-zh.png",
            "og_alt": "小小纪念日 iPhone 界面",
            "kicker": "iPhone · 桌面小组件 · 农历",
            "h1": "重要日子，温柔倒数。",
            "subtitle": "农历生日自动换算，搭配暖色纸感桌面小组件。",
            "primary_cta": {
                "short": "App Store",
                "label": "前往 App Store 下载",
                "href": "https://apps.apple.com/app/id6796884084",
            },
            "download_url": "https://apps.apple.com/app/id6796884084",
            "hero_shots": [
                {"src": "/assets/products/tinymoments/zh-days.webp", "w": 600, "h": 1300, "alt": "小小纪念日首页"},
                {"src": "/assets/products/tinymoments/zh-lunar.webp", "w": 600, "h": 1300, "alt": "小小纪念日农历换算"},
                {"src": "/assets/products/tinymoments/zh-reminders.webp", "w": 600, "h": 1300, "alt": "小小纪念日提醒设置"},
            ],
            "showcases": [
                {
                    "title": "农历生日，每年自动算对",
                    "body": "支持传统农历与闰月，不用每年自己翻日历算今年是公历哪一天。",
                    "src": "/assets/products/tinymoments/zh-lunar.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "小小纪念日农历生日换算",
                },
                {
                    "title": "提前 7 天、前一天，准时提醒",
                    "body": "为家人生日和纪念日设好缓冲提醒，不再事到临头才匆忙准备。",
                    "src": "/assets/products/tinymoments/zh-reminders.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "小小纪念日多节点提醒",
                },
            ],
            "pills": ["农历与闰月换算", "暖色纸感小组件", "多节点提前提醒", "纯净无广告"],
            "closing_title": "别错过任何一个值得庆祝的日子。",
            "closing_body": "打开 App Store 即可免费下载。",
        },
        "en": {
            "name": "Tiny Moments",
            "schema_name": "Tiny Moments",
            "title": "Tiny Moments — Lunar & Solar Countdowns with Paper Widgets",
            "description": "Calm countdowns for birthdays and anniversaries with automatic lunar calendar conversion and warm paper iPhone widgets.",
            "feature_list": "Automatic lunar birthday conversion, Warm paper iOS widgets, Multi-stage reminders, Ad-free",
            "og_image": "/assets/og-tinymoments-en.png",
            "og_alt": "Tiny Moments iPhone App",
            "kicker": "iPhone · Widgets · Lunar",
            "h1": "Count the days that matter.",
            "subtitle": "Automatic lunar birthdays, warm paper widgets, and zero ads.",
            "primary_cta": {
                "short": "App Store",
                "label": "Download on the App Store",
                "href": "https://apps.apple.com/app/id6796884084",
            },
            "download_url": "https://apps.apple.com/app/id6796884084",
            "hero_shots": [
                {"src": "/assets/products/tinymoments/en-days.webp", "w": 600, "h": 1300, "alt": "Tiny Moments days view"},
                {"src": "/assets/products/tinymoments/en-lunar.webp", "w": 600, "h": 1300, "alt": "Tiny Moments lunar calendar"},
                {"src": "/assets/products/tinymoments/en-reminders.webp", "w": 600, "h": 1300, "alt": "Tiny Moments reminders"},
            ],
            "showcases": [
                {
                    "title": "Lunar dates handled automatically",
                    "body": "Tracks traditional lunar birthdays and leap months without manual math.",
                    "src": "/assets/products/tinymoments/zh-lunar.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "Tiny Moments lunar screen",
                },
                {
                    "title": "Gentle reminders ahead of time",
                    "body": "Get nudged a week or a day early so you always have time to prepare.",
                    "src": "/assets/products/tinymoments/zh-reminders.webp",
                    "w": 600,
                    "h": 1300,
                    "alt": "Tiny Moments reminders screen",
                },
            ],
            "pills": ["Lunar Auto-Convert", "Warm Paper Widgets", "Early Reminders", "Zero Ads"],
            "closing_title": "Keep the days you love in view.",
            "closing_body": "Free on the App Store for iPhone.",
        },
    },
]


def main():
    for cfg in PRODUCTS:
        sub = cfg["subdomain"]
        zh_dir = ROOT / sub
        en_dir = ROOT / "en" / sub
        zh_dir.mkdir(parents=True, exist_ok=True)
        en_dir.mkdir(parents=True, exist_ok=True)
        (zh_dir / "index.html").write_text(render_page(cfg, "zh-CN"), encoding="utf-8")
        (en_dir / "index.html").write_text(render_page(cfg, "en"), encoding="utf-8")
        print(f"Generated /{sub}/index.html and /en/{sub}/index.html")


if __name__ == "__main__":
    main()
