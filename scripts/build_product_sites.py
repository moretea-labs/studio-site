#!/usr/bin/env python3
"""Generate standalone App-native bilingual product websites for Moretea Lab subdomains."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent.parent

CSS_VER = "20261217-app-native"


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

    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in c["faq"]
        ],
    }

    icon_html = (
        f'<img class="p-brand-icon" src="{cfg["icon"]}" width="34" height="34" alt="{esc(c["name"])} icon">'
        if cfg.get("icon")
        else f'<span class="p-brand-mark" aria-hidden="true">{esc(cfg["mark"])}</span>'
    )

    chips_html = "".join(f"<li>{esc(ch)}</li>" for ch in c["chips"])

    if cfg["hero_kind"] == "desktop":
        hs = c["hero_shots"][0]
        hero_visual = (
            f'<div class="p-desktop-frame">'
            f'<img src="{hs["src"]}" width="{hs["w"]}" height="{hs["h"]}" alt="{esc(hs["alt"])}" fetchpriority="high">'
            f"</div>"
        )
        grid_cls = "p-hero-grid"
    else:
        shots_html = "".join(
            f'<div class="p-phone-shot{" is-lead" if idx == 0 else ""}">'
            f'<img src="{s["src"]}" width="{s["w"]}" height="{s["h"]}" alt="{esc(s["alt"])}"'
            + (' fetchpriority="high">' if idx == 0 else '>')
            + "</div>"
            for idx, s in enumerate(c["hero_shots"])
        )
        hero_visual = f'<div class="p-phone-cluster">{shots_html}</div>'
        grid_cls = "p-hero-grid is-phone"

    gallery_count = len(c["gallery"])
    gallery_cls = "p-gallery-grid"
    if gallery_count == 2:
        gallery_cls += " is-two"
    elif gallery_count == 4:
        gallery_cls += " is-four"

    gallery_html = "".join(
        f'<figure class="p-shot-card">'
        f'<img src="{g["src"]}" width="{g["w"]}" height="{g["h"]}" alt="{esc(g["alt"])}" loading="lazy" decoding="async">'
        f'<figcaption><strong>{esc(g["title"])}</strong><span>{esc(g["caption"])}</span></figcaption>'
        f"</figure>"
        for g in c["gallery"]
    )

    features_html = "".join(
        f'<article class="p-card">'
        f'<span class="p-card-num">{esc(num)}</span>'
        f"<h3>{esc(title)}</h3>"
        f"<p>{esc(body)}</p>"
        f"</article>"
        for num, title, body in c["features"]
    )

    cli_html = ""
    if c.get("cli"):
        cmd = c["cli"]
        copy_label = "复制命令" if is_zh else "Copy"
        copied_label = "已复制 ✓" if is_zh else "Copied ✓"
        cli_html = (
            f'<div class="p-cli-box"><code>{esc(cmd)}</code>'
            f'<button class="p-copy-btn" type="button" data-copy="{esc(cmd)}" '
            f'data-copied-label="{esc(copied_label)}">{esc(copy_label)}</button></div>'
        )

    compare_html = ""
    if c.get("compare"):
        cmp = c["compare"]
        ths = "".join(f"<th>{esc(h)}</th>" for h in cmp["headers"])
        rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in cmp["rows"]
        )
        compare_html = f"""
  <section class="p-section wrap" id="compare">
   <div class="p-section-head">
    <p class="p-kicker">{esc(cmp["kicker"])}</p>
    <h2>{esc(cmp["title"])}</h2>
   </div>
   <div class="p-table-wrap">
    <table class="p-table">
     <thead><tr>{ths}</tr></thead>
     <tbody>{rows}</tbody>
    </table>
   </div>
  </section>"""

    faq_html = "".join(
        f'<article class="p-faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></article>'
        for q, a in c["faq"]
    )

    secondary_btn = ""
    if c.get("secondary_cta"):
        sc = c["secondary_cta"]
        ext = ' target="_blank" rel="noopener"' if sc["href"].startswith("https://") else ""
        secondary_btn = f'<a class="p-btn p-btn-secondary" href="{esc(sc["href"])}"{ext}>{esc(sc["label"])}</a>'

    extra_footer_links = "".join(
        f'<a href="{esc(lk["href"])}" target="_blank" rel="noopener">{esc(lk["label"])}</a>'
        for lk in c.get("extra_links", [])
    )

    nav_shots = "实机界面" if is_zh else "Screenshots"
    nav_features = "核心亮点" if is_zh else "Features"
    nav_faq = "常见问题" if is_zh else "FAQ"
    nav_studio = "Moretea Lab ↗"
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
<meta property="og:image:alt" content="{esc(c['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(c['title'])}">
<meta name="twitter:description" content="{esc(c['description'])}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">{json.dumps(software_schema, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(breadcrumb_schema, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_schema, ensure_ascii=False)}</script>
</head>
<body class="{cfg['theme_class']}">
<a class="skip-link" href="#main">{skip_label}</a>
<header class="p-header">
 <div class="p-header-inner wrap">
  <a class="p-brand" href="{'/' if is_zh else '/en/'}" aria-label="{esc(c['name'])}">
   {icon_html}
   <span>{esc(c['name'])}<small class="p-brand-sub">{esc(cfg['subtitle_tag'])}</small></span>
  </a>
  <nav class="p-nav" aria-label="{'主导航' if is_zh else 'Primary navigation'}">
   <a class="hide-sm" href="#screenshots">{nav_shots}</a>
   <a class="hide-sm" href="#features">{nav_features}</a>
   <a class="hide-sm" href="#faq">{nav_faq}</a>
   <a class="hide-sm" href="{studio_url}">{nav_studio}</a>
   <a class="p-lang" href="{alt_url}" lang="{'en' if is_zh else 'zh-CN'}">{alt_label}</a>
   <a class="p-nav-cta" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['short'])}</a>
  </nav>
 </div>
</header>

<main id="main">
 <section class="p-hero-band" aria-labelledby="hero-title">
  <div class="wrap {grid_cls}">
   <div class="p-hero">
    <p class="p-eyebrow">{esc(c['eyebrow'])}</p>
    <h1 id="hero-title">{c['h1_html']}</h1>
    <p class="p-lead">{esc(c['lead'])}</p>
    <ul class="p-chips">{chips_html}</ul>
    <div class="p-actions" id="download">
     <a class="p-btn p-btn-primary" href="{esc(c['primary_cta']['href'])}" target="_blank" rel="noopener">{esc(c['primary_cta']['label'])}</a>
     {secondary_btn}
    </div>
    {cli_html}
    <p class="p-meta-note">{esc(c['meta_note'])}</p>
   </div>
   {hero_visual}
  </div>
 </section>

 <section class="p-section wrap" id="screenshots">
  <div class="p-stage-band">
   <div class="p-section-head">
    <p class="p-kicker">{esc(c['gallery_kicker'])}</p>
    <h2>{esc(c['gallery_title'])}</h2>
    <p>{esc(c['gallery_desc'])}</p>
   </div>
   <div class="{gallery_cls}">{gallery_html}</div>
  </div>
 </section>

 <section class="p-section wrap" id="features">
  <div class="p-section-head">
   <p class="p-kicker">{esc(c['features_kicker'])}</p>
   <h2>{esc(c['features_title'])}</h2>
   <p>{esc(c['features_desc'])}</p>
  </div>
  <div class="p-bento">{features_html}</div>
 </section>
 {compare_html}

 <section class="p-section wrap" id="faq">
  <div class="p-section-head">
   <p class="p-kicker">FAQ</p>
   <h2>{'常见问题' if is_zh else 'Frequently Asked Questions'}</h2>
  </div>
  <div class="p-faq-grid">{faq_html}</div>
 </section>
</main>

<footer class="p-footer">
 <div class="p-footer-inner wrap">
  <span>© 2026 {esc(c['name'])} · Moretea Lab</span>
  <div class="p-footer-links">
   <a href="{studio_url}">{'Moretea Lab 工作室' if is_zh else 'Moretea Lab Studio'}</a>
   {extra_footer_links}
   <a href="https://github.com/moretea-labs" target="_blank" rel="noopener">GitHub</a>
  </div>
 </div>
</footer>
<script src="/hub.js" defer></script>
</body>
</html>
"""


PRODUCTS = [
    {
        "slug": "leafspan",
        "subdomain": "leafspan",
        "theme_class": "theme-leafspan",
        "theme_color": "#F7F3EE",
        "subtitle_tag": "MACOS · IPADOS · IOS",
        "icon": "/assets/products/leafspan/icon.webp",
        "category": "ProductivityApplication",
        "os": "macOS, iPadOS, iOS",
        "hero_kind": "desktop",
        "zh": {
            "name": "Leafspan",
            "schema_name": "Leafspan",
            "title": "Leafspan — 原生本地优先 PDF 批注、Typora 所见即所得 Markdown 与导图工作台",
            "description": "Leafspan 面向 Mac、iPad 与 iPhone，把 Typora 即时渲染 Markdown、PDF 拖拽页码回跳锚点、双链思维导图与手绘转 Mermaid 放进同一个本地标准文件夹。",
            "og_image": "/assets/products/leafspan/mac-hero.webp",
            "og_alt": "Leafspan macOS 实机界面：Typora 所见即所得编辑与 PDF 摘录联动",
            "eyebrow": "MACOS · IPAD · IPHONE · LOCAL-FIRST",
            "h1_html": "PDF 精读、所见即所得 Markdown 与<em>双链导图</em>，原生合一。",
            "lead": "不再在 PDF 阅读器、Markdown 编辑器和导图工具之间来回复制粘贴。Leafspan 直接读写你本地的标准 .md 文件夹，拖拽划词即生成页码回跳锚点，手绘草图一键导出 Mermaid。",
            "chips": ["Typora 即时渲染", "PDF 页码回跳锚点", "Markdown ↔ 导图双向同步", "手绘白板转 Mermaid", "纯文本 .md 零锁定"],
            "primary_cta": {"label": "在 App Store 下载 ↗", "short": "App Store ↗", "href": "https://apps.apple.com/cn/app/leafspan/id6831932674"},
            "secondary_cta": {"label": "查看实机界面", "href": "#screenshots"},
            "meta_note": "原生 SwiftUI 打造 · 支持 macOS / iPadOS / iOS · 本地标准文件夹与 iCloud 同步",
            "download_url": "https://apps.apple.com/cn/app/leafspan/id6831932674",
            "feature_list": [
                "Typora 风格所见即所得 Markdown 即时渲染",
                "PDF 拖拽摘录自动生成可回跳页码锚点",
                "Markdown 大纲与思维导图双向实时同步",
                "手绘白板与流程图一键导出 Mermaid 代码",
                "纯文本 .md 本地标准目录直接读写，零数据库锁定",
            ],
            "hero_shots": [
                {"src": "/assets/products/leafspan/mac-hero.webp", "w": 1600, "h": 1000, "alt": "Leafspan macOS 主工作台实机截图"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS / 最新实机界面",
            "gallery_title": "Mac 深度精读，iPhone 轻盈快记",
            "gallery_desc": "温暖纸感视觉主题（Leafspan Linen）专为长时间阅读与写作调校，桌面端专注深度研究，移动端收敛为极简快记与知识库检索。",
            "gallery": [
                {"src": "/assets/products/leafspan/mac-hero.webp", "w": 1600, "h": 1000, "alt": "Leafspan Mac 所见即所得编辑与知识联动", "title": "Typora 即时渲染主编辑区", "caption": "默认单栏所见即所得写作体验，标题、引用、代码块与双链实时渲染，不再被分屏源码打断。"},
                {"src": "/assets/products/leafspan/mac-desktop.webp", "w": 1600, "h": 989, "alt": "Leafspan Mac 多文档与 PDF 研读工作台", "title": "PDF 精读与导图多视图联动", "caption": "拖拽摘录自动绑定原文页码坐标，点击笔记里的回跳锚点即可精准定位回 PDF 对应段落。"},
                {"src": "/assets/products/leafspan/iphone-hub.webp", "w": 840, "h": 1826, "alt": "Leafspan iPhone 极简知识库与快记界面", "title": "iPhone 极简知识库与闪念快记", "caption": "去繁就简的移动端入口：统一 Short Notes 快记与语音录入，随时检索全库笔记与 PDF 摘录。"},
            ],
            "features_kicker": "HIGHLIGHTS / 真正拉开差距的核心能力",
            "features_title": "把研究工作流的断点全部接通",
            "features_desc": "每一项功能都围绕「少切换窗口、少丢失上下文、数据永远属于你」设计。",
            "features": [
                ("01 / PDF BACKLINKS", "PDF 拖选摘录，一键回跳原文页码", "在长篇论文或技术手册里划词摘录，自动写入带页码坐标的引用锚点。几个月后复盘，点一下就能回到原文高亮位置。"),
                ("02 / TYPORA LIVE PREVIEW", "默认所见即所得，拒绝割裂分屏", "打开即享流畅的 Typora 风格实时渲染，WikiLink 双链、LaTeX、表格与富文本块即时呈现，同时保留纯文本 .md 底稿。"),
                ("03 / OUTLINE ↔ MIND MAP", "大纲与思维导图实时双向同步", "同一份 Markdown 既是线性文章也是结构化导图。拖拽调整导图节点，笔记层级同步重排，梳理复杂架构毫不费力。"),
                ("04 / SKETCH → MERMAID", "手绘草图与流程图导出 Mermaid", "随手勾勒架构框图或思路草图，直接转换为标准 Mermaid 文本代码块嵌回笔记，Git Diff 清晰可读。"),
            ],
            "compare": {
                "kicker": "COMPARISON / 对比传统组合",
                "title": "为什么把 PDF、Markdown 和导图放进同一个本地目录？",
                "headers": ["对比维度", "Leafspan", "传统 PDF 工具 + 独立笔记软件"],
                "rows": [
                    ["原文回跳", "PDF 摘录自动绑定页码坐标，一键直达原文", "复制粘贴丢失页码上下文，回顾耗时"],
                    ["文件归属", "标准本地文件夹 + 纯文本 .md，兼容 Finder / Git / Obsidian", "专有数据库封装，迁移与版本控制困难"],
                    ["结构梳理", "Markdown 大纲与思维导图实时双向同步", "需要在多款软件间手动重建导图结构"],
                    ["草图沉淀", "手绘白板与流程图支持导出标准 Mermaid 代码", "只能贴静态截图，难以二次修改和检索"],
                ],
            },
            "faq": [
                ("Leafspan 的笔记会锁定在专有数据库里吗？", "不会。Leafspan 直接读写你本地的标准文件夹和纯文本 .md 文件，完全兼容 Finder、Git、Obsidian 与任何文本编辑器。"),
                ("Mac、iPad 和 iPhone 之间如何同步？", "基于本地目录与 iCloud Drive 原生同步，桌面端专注长文与 PDF 深度研读，iPhone 端专注统一 Short Notes 语音/文字快记与随身查阅。"),
                ("手绘白板导出的 Mermaid 可以在其他工具里渲染吗？", "可以。导出的是标准 Mermaid 语法文本，直接粘贴到 GitHub、Notion、Typora 或任意 Markdown 预览器都能正常渲染。"),
                ("如何联系支持或反馈建议？", "可通过 Moretea Lab 官网或 GitHub 联系我们，持续根据真实研读场景打磨跨功能联动体验。"),
            ],
        },
        "en": {
            "name": "Leafspan",
            "schema_name": "Leafspan",
            "title": "Leafspan — Local-First PDF Backlinks, Live-Preview Markdown & Mind Maps for Apple Devices",
            "description": "Leafspan unites live-preview Markdown, drag-and-drop PDF page backlinks, bi-directional mind maps, and sketch-to-Mermaid in plain local folders.",
            "og_image": "/assets/products/leafspan/mac-hero.webp",
            "og_alt": "Leafspan macOS workspace showing live-preview Markdown and PDF study linkage",
            "eyebrow": "MACOS · IPADOS · IOS · LOCAL-FIRST",
            "h1_html": "PDF study, live-preview Markdown, and <em>linked mind maps</em> in one local vault.",
            "lead": "Stop copy-pasting between PDF readers, note apps, and diagram tools. Leafspan reads and writes plain .md folders directly, binds every PDF excerpt to its exact page, and exports sketches to Mermaid.",
            "chips": ["Typora Live Preview", "PDF Page Backlinks", "Markdown ↔ Mind Map Sync", "Sketch → Mermaid", "Plain .md Folders"],
            "primary_cta": {"label": "Download on App Store ↗", "short": "App Store ↗", "href": "https://apps.apple.com/us/app/leafspan/id6831932674"},
            "secondary_cta": {"label": "See Screenshots", "href": "#screenshots"},
            "meta_note": "Native SwiftUI · macOS, iPadOS & iOS · Standard local folders with iCloud sync",
            "download_url": "https://apps.apple.com/us/app/leafspan/id6831932674",
            "feature_list": [
                "Typora-style live-preview Markdown editing",
                "Drag-and-drop PDF excerpts with clickable page-jump backlinks",
                "Bi-directional sync between Markdown outlines and mind maps",
                "Freehand canvas and flowcharts exported to standard Mermaid syntax",
                "Plain local .md folders with zero proprietary database lock-in",
            ],
            "hero_shots": [
                {"src": "/assets/products/leafspan/mac-hero.webp", "w": 1600, "h": 1000, "alt": "Leafspan macOS main workspace screenshot"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS",
            "gallery_title": "Deep research on Mac, effortless capture on iPhone",
            "gallery_desc": "Crafted in Leafspan's warm Linen paper palette for hours of reading and synthesis, pairing a deep desktop workspace with a clean mobile Quick Note library.",
            "gallery": [
                {"src": "/assets/products/leafspan/mac-hero.webp", "w": 1600, "h": 1000, "alt": "Leafspan Mac live-preview Markdown editor", "title": "Typora-Style Live Preview", "caption": "Write in a distraction-free single-pane live preview with instant WikiLinks, code blocks, and rich blocks over plain .md files."},
                {"src": "/assets/products/leafspan/mac-desktop.webp", "w": 1600, "h": 989, "alt": "Leafspan Mac PDF study and mind map workspace", "title": "PDF Study & Mind Map Linkage", "caption": "Drag PDF excerpts directly into notes with exact page anchors—click any backlink to jump straight back to the source paragraph."},
                {"src": "/assets/products/leafspan/iphone-hub.webp", "w": 840, "h": 1826, "alt": "Leafspan iPhone compact library and Quick Note", "title": "Focused iPhone Capture & Library", "caption": "Streamlined mobile hub for unified Short Notes, live voice capture, and instant lookup across your entire local vault."},
            ],
            "features_kicker": "HIGHLIGHTS",
            "features_title": "Built to remove friction between reading and thinking",
            "features_desc": "Every capability connects back to your existing files instead of trapping you in another silo.",
            "features": [
                ("01 / PDF BACKLINKS", "Exact Page-Jump Anchors", "Select passages in long papers or technical manuals to create excerpts bound to their exact PDF page and context."),
                ("02 / LIVE PREVIEW", "Single-Pane Typora Feel", "Enjoy clean inline Markdown rendering by default while keeping 100% standard plain-text .md files on disk."),
                ("03 / BI-DIRECTIONAL MAP", "Outline ↔ Mind Map Sync", "Switch between linear prose and visual mind maps seamlessly—reordering a branch updates your Markdown headings automatically."),
                ("04 / SKETCH TO MERMAID", "Editable Diagrams as Text", "Sketch architecture ideas on the canvas and export clean Mermaid syntax straight into your notes for Git-friendly versioning."),
            ],
            "compare": {
                "kicker": "COMPARISON",
                "title": "Why unify PDFs, Markdown, and mind maps in one local directory?",
                "headers": ["Dimension", "Leafspan", "Separate PDF + Note + Diagram Apps"],
                "rows": [
                    ["Source Jump", "Excerpts keep exact PDF page anchors for one-click return", "Copy-paste loses page context immediately"],
                    ["File Ownership", "Standard local folders + plain .md files (Finder, Git, Obsidian)", "Proprietary database lock-in and fragile exports"],
                    ["Visual Structure", "Real-time two-way sync between outline and mind map", "Manual copy-paste to keep diagrams updated"],
                    ["Diagrams", "Freehand canvas exports clean Mermaid syntax", "Static screenshots that are hard to edit or diff"],
                ],
            },
            "faq": [
                ("Does Leafspan lock my notes in a proprietary database?", "No. Leafspan reads and writes standard local folders and plain .md files directly, staying fully compatible with Finder, Git, and Obsidian."),
                ("How do Mac, iPad, and iPhone stay in sync?", "Through standard iCloud Drive folders. Mac and iPad focus on deep PDF study and writing, while iPhone delivers fast Short Notes capture and vault search."),
                ("Can exported Mermaid diagrams be used outside Leafspan?", "Yes. Leafspan outputs standard Mermaid syntax that renders in GitHub, Notion, Typora, and any Markdown tool."),
                ("What Apple devices are supported?", "Leafspan is a native Universal app for macOS, iPadOS, and iOS built with SwiftUI."),
            ],
        },
    },
    {
        "slug": "tempovela",
        "subdomain": "tempovela",
        "theme_class": "theme-tempovela",
        "theme_color": "#F8F6F2",
        "subtitle_tag": "IPHONE · IPAD · MUSIC PRACTICE",
        "icon": "/assets/products/tempovela/icon.webp",
        "category": "MusicApplication",
        "os": "iOS 17+, iPadOS",
        "hero_kind": "phone",
        "zh": {
            "name": "TempoVela",
            "schema_name": "TempoVela",
            "title": "TempoVela — 专业节拍器、高精度吉他调音、洞箫古琴民乐音准与乐谱库",
            "description": "TempoVela 是专为乐手与民乐爱好者打造的 iPhone 练习工作台：专业节拍器、高精度吉他与 20+ 乐器调音、洞箫/古琴跟练课程与 PDF/GP 乐谱库，离线无广告。",
            "og_image": "/assets/products/tempovela/zh-metronome.webp",
            "og_alt": "TempoVela 节拍器与民乐音准实机界面",
            "eyebrow": "IOS 17+ · 离线无广告 · 专业练琴工作台",
            "h1_html": "精准节拍、高精度调音与<em>民乐音准跟练</em>，一台搞定。",
            "lead": "专为真实练琴场景打磨：自由拍号视觉律动节拍器、录音棚级 6 弦吉他与 20+ 乐器调音器、洞箫与古琴专项指法音准训练，以及支持分组管理的 PDF/GP 乐谱库。",
            "chips": ["自由拍号节拍器", "高精度吉他调音", "洞箫/古琴民乐课程", "PDF/GP 乐谱库", "离线无广告"],
            "primary_cta": {"label": "在 App Store 下载 ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6831952477"},
            "secondary_cta": {"label": "浏览实机界面", "href": "#screenshots"},
            "meta_note": "支持 iOS 17+ · 22 节基础乐理 100% 免费 · 离线可用无开屏广告",
            "download_url": "https://apps.apple.com/app/id6831952477",
            "feature_list": [
                "专业低延迟节拍器与视觉节拍律动，支持 12/8 等完整拍号",
                "录音棚级吉他调音器与 20+ 西洋/民乐调音预设",
                "洞箫、古琴、吉他、鼓组与视唱练耳专项练习课程",
                "PDF/GP 个人乐谱库与自定义文件夹色彩分类",
                "100% 离线可用，无开屏广告与干扰弹窗",
            ],
            "hero_shots": [
                {"src": "/assets/products/tempovela/zh-metronome.webp", "w": 840, "h": 1826, "alt": "TempoVela 深色舞台节拍器实机截图"},
                {"src": "/assets/products/tempovela/zh-tuner.webp", "w": 840, "h": 1826, "alt": "TempoVela 高精度吉他调音器实机截图"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS / 最新实机界面",
            "gallery_title": "深邃舞台视觉，专注每一次起拍与音准",
            "gallery_desc": "采用暖瓷底色与矿物石墨舞台对比，搭配高辨识度暖橙主控按钮，弱光琴房或排练厅一眼看清拍点与音分偏差。",
            "gallery": [
                {"src": "/assets/products/tempovela/zh-metronome.webp", "w": 840, "h": 1826, "alt": "TempoVela 节拍器主界面", "title": "视觉律动节拍器", "caption": "精准低延迟音频引擎，支持完整拍号、细分重音、预备拍倒计时与后台持续播放。"},
                {"src": "/assets/products/tempovela/zh-tuner.webp", "w": 840, "h": 1826, "alt": "TempoVela 吉他调音器界面", "title": "高精度吉他与 20+ 乐器调音", "caption": "5 刻度精密表盘、7 套吉他定弦预设、6 弦完成进度追踪与防误判锁定保护。"},
                {"src": "/assets/products/tempovela/zh-xiao.webp", "w": 840, "h": 1826, "alt": "TempoVela 洞箫指法与实时音准界面", "title": "洞箫与民乐实时音准训练", "caption": "专为洞箫、古琴等民族乐器定制指法提示、实时音高监测与自然颤音合成参考。"},
                {"src": "/assets/products/tempovela/zh-courses.webp", "w": 840, "h": 1826, "alt": "TempoVela 乐器课程与视奏挑战界面", "title": "系统课程与视奏挑战", "caption": "覆盖 22 节免费乐理、吉他、鼓组、民乐与练耳模块，配套多档位视奏挑战评分。"},
            ],
            "features_kicker": "HIGHLIGHTS / 专为乐手打磨",
            "features_title": "比普通节拍器多走一步，但绝不臃肿",
            "features_desc": "练琴时不需要社交动态和广告横幅，只需要稳定、顺手、可离线信赖的工具。",
            "features": [
                ("01 / PRECISION METRONOME", "稳定节拍引擎与自由拍号", "支持 4/4、3/4、6/8、12/8 等完整拍号与细分节奏，预备拍倒计时与后台播放不中断。"),
                ("02 / STUDIO TUNER", "高精度表盘与防误判调音", "涵盖标准定弦、D Standard、Open G/D 等 7 种吉他预设及 20+ 乐器，自动切弦清晰稳健。"),
                ("03 / FOLK & GUITAR", "洞箫、古琴与吉他深度支持", "内置民乐指法图与音准反馈、自定义洞箫简谱导入，以及横屏无白屏虚拟舞台视图。"),
                ("04 / SCORE VAULT", "本地乐谱库与离线隐私", "统一管理个人 PDF 与 Guitar Pro 乐谱，支持彩色文件夹分类，全部功能离线即开即用。"),
            ],
            "faq": [
                ("TempoVela 需要联网或看广告吗？", "不需要。节拍器、调音器、乐谱库和练习模块全部支持离线运行，没有任何开屏广告。"),
                ("基础乐理和调音器需要付费吗？", "核心节拍器、调音器、22 节系统乐理课程及各乐器体验课均免费开放，高级曲目与进阶课程支持按需解锁 Pro。"),
                ("支持哪些乐器和调音模式？", "内置高精度吉他调音（含 7 种定弦预设）以及洞箫、古琴、二胡、尤克里里等 20+ 种中西乐器调音与练习支持。"),
                ("最低支持什么系统版本？", "支持 iOS 17 及以上系统的 iPhone 与 iPad。"),
            ],
        },
        "en": {
            "name": "TempoVela",
            "schema_name": "TempoVela",
            "title": "TempoVela — Precision Metronome, Guitar & Folk Tuner, and Offline Practice Studio",
            "description": "Ad-free offline iPhone practice studio: precision metronome, guitar & 20+ instrument tuner, Xiao & Guqin pitch coaching, and PDF/GP score library.",
            "og_image": "/assets/products/tempovela/en-metronome.webp",
            "og_alt": "TempoVela dark-stage metronome and tuner screenshots on iPhone",
            "eyebrow": "IOS 17+ · OFFLINE · AD-FREE PRACTICE STUDIO",
            "h1_html": "Precision beat, studio-grade tuning, and <em>guided instrument practice</em>.",
            "lead": "Built for real rehearsal rooms: low-latency metronome with full time signatures, 6-string guitar & 20+ instrument precision tuner, Xiao/Guqin/Guitar courses, and an organized PDF/GP Score Vault.",
            "chips": ["Full Time Signatures", "Studio Guitar Tuner", "Xiao & Guqin Pitch", "PDF/GP Score Vault", "100% Offline & Ad-Free"],
            "primary_cta": {"label": "Download on App Store ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6831952477"},
            "secondary_cta": {"label": "See Screenshots", "href": "#screenshots"},
            "meta_note": "Requires iOS 17+ · 22 Music Theory lessons 100% free · Zero ads",
            "download_url": "https://apps.apple.com/app/id6831952477",
            "feature_list": [
                "Low-latency visual metronome supporting full musical time signatures like 12/8",
                "Precision guitar tuner with 7 tuning presets and 20+ Western & folk instruments",
                "Guided courses for Music Theory, Guitar, Drums, Ear Training, Xiao, and Guqin",
                "Personal PDF & Guitar Pro Score Vault with color-coded folders",
                "Fully offline with zero splash ads or distracting popups",
            ],
            "hero_shots": [
                {"src": "/assets/products/tempovela/en-metronome.webp", "w": 840, "h": 1826, "alt": "TempoVela precision metronome screenshot"},
                {"src": "/assets/products/tempovela/en-tuner.webp", "w": 840, "h": 1826, "alt": "TempoVela studio guitar tuner screenshot"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS",
            "gallery_title": "Calibrated for rehearsal rooms and low-light stages",
            "gallery_desc": "Warm porcelain surfaces paired with mineral-graphite stages and high-visibility warm-orange transport controls keep your eyes on tempo and pitch.",
            "gallery": [
                {"src": "/assets/products/tempovela/en-metronome.webp", "w": 840, "h": 1826, "alt": "TempoVela metronome interface", "title": "Visual Precision Metronome", "caption": "Rock-solid audio engine with count-in animation, continuous background playback, and unrestricted musical time signatures."},
                {"src": "/assets/products/tempovela/en-tuner.webp", "w": 840, "h": 1826, "alt": "TempoVela guitar tuner interface", "title": "Studio Guitar & 20+ Tuners", "caption": "5-landmark precision gauge, 7 guitar tuning presets, 6-string progress tracker, and anti-mis-tuning safeguards."},
                {"src": "/assets/products/tempovela/en-xiao.webp", "w": 840, "h": 1826, "alt": "TempoVela folk instrument pitch training", "title": "Xiao, Guqin & Folk Coaching", "caption": "Dedicated fingering guidance, real-time pitch feedback, and organic breath-vibrato reference synthesis."},
                {"src": "/assets/products/tempovela/en-courses.webp", "w": 840, "h": 1826, "alt": "TempoVela courses and sight-reading challenges", "title": "Courses & Sight-Reading", "caption": "22 free Music Theory lessons plus Guitar, Drums, Folk, Ear Training, and multi-tier sight-reading challenges."},
            ],
            "features_kicker": "HIGHLIGHTS",
            "features_title": "Everything a daily practice session needs—nothing it doesn't",
            "features_desc": "Designed with quiet card affordances and large 44pt+ tap targets so you never miss a beat.",
            "features": [
                ("01 / METRONOME", "Unrestricted Musical Meters", "Practice 4/4, 3/4, 5/4, 6/8, or 12/8 with clean visual beats, pre-start count-in, and uninterrupted background playback."),
                ("02 / TUNER", "Zero-Pause Guitar Tuning", "Switch seamlessly across Standard, D Standard, Open G/D, and 20+ instruments with live Hz readout and smart auto-string lock."),
                ("03 / COURSES", "Theory, Guitar, Drums & Folk", "All 22 Music Theory chapters are 100% free, alongside interactive Guitar, Drum Studio, Ear Training, Xiao, and Guqin lessons."),
                ("04 / SCORE VAULT", "Organized Local Sheet Music", "Store your PDF and Guitar Pro scores in custom color-coded folders, always accessible offline."),
            ],
            "faq": [
                ("Does TempoVela work completely offline?", "Yes. The metronome, tuners, Score Vault, and practice tools all work offline with zero ads."),
                ("What is included for free?", "Core metronome, precision tuner, all 22 Music Theory lessons, and trial instrument lessons are free; Pro unlocks advanced repertoire and Drum Studio."),
                ("Which instruments are supported?", "Guitar (7 tuning presets), Drums, Piano/Ear Training, plus traditional folk instruments including Xiao, Guqin, Erhu, and 20+ tuner presets."),
                ("What iOS version is required?", "TempoVela requires iOS 17 or later on iPhone and iPad."),
            ],
        },
    },
    {
        "slug": "shenbaobao",
        "subdomain": "shenbaobao",
        "theme_class": "theme-shenbaobao",
        "theme_color": "#F6F8FC",
        "subtitle_tag": "IPHONE · KIDNEY & DIALYSIS CARE",
        "icon": "/assets/products/shenbaobao/icon.webp",
        "category": "MedicalApplication",
        "os": "iOS 26+",
        "hero_kind": "phone",
        "zh": {
            "name": "肾宝保",
            "schema_name": "肾宝保",
            "title": "肾宝保 — 腹透、血透、肾移植与慢性肾病日常健康记录 App",
            "description": "肾宝保是一款本机隐私优先的 iPhone 肾脏与透析健康记录应用，覆盖腹透超滤、血透体重、饮水出入量、肌酐血钾化验趋势、用药库存与医疗原件档案。",
            "og_image": "/assets/products/shenbaobao/home-card.webp",
            "og_alt": "肾宝保 iPhone 今日监测与化验趋势实机截图",
            "eyebrow": "IOS 26+ · 本机隐私优先 · 全周期肾脏照护",
            "h1_html": "透析超滤、化验趋势与用药库存，<em>一屏清晰掌握</em>。",
            "lead": "为腹膜透析、血液透析、肾移植及慢性肾病患者打造的安静记录工具。每日出入量、血压体重、肌酐与血钾趋势、用药余量提醒与医疗原件档案全部安全存于本机，复诊沟通更有依据。",
            "chips": ["腹透/血透/移植/慢病", "出入量与超滤趋势", "用药提醒与药盒库存", "医疗原件档案", "本机隐私无强制云备份"],
            "primary_cta": {"label": "在 App Store 下载 ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6771288893"},
            "secondary_cta": {"label": "支持中心与隐私政策 ↗", "href": "https://touxi-riji-legal-site.vercel.app/"},
            "meta_note": "支持 iOS 26+ · 数据默认仅保存在你的 iPhone 本机，无强制云备份 · 仅作日常记录辅助，不替代临床诊疗",
            "download_url": "https://apps.apple.com/app/id6771288893",
            "extra_links": [
                {"label": "支持中心", "href": "https://touxi-riji-legal-site.vercel.app/"},
                {"label": "隐私政策", "href": "https://touxi-riji-legal-site.vercel.app/privacy"},
            ],
            "feature_list": [
                "支持腹膜透析、血液透析、肾移植与慢性肾病多阶段照护模式",
                "每日液量入出、腹透超滤量、体重与血压直观记录",
                "肌酐、eGFR、血钾、血磷等复查指标长期趋势图",
                "用药计划提醒、药盒余量自动扣减与肾移植饮水提醒",
                "医疗原件档案本机归档，数据不强制上传云端",
            ],
            "hero_shots": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 840, "h": 1826, "alt": "肾宝保 iPhone 首页今日监测实机截图"},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 840, "h": 1826, "alt": "肾宝保 iPhone 数据与化验趋势实机截图"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS / 最新实机界面",
            "gallery_title": "医护蓝清晰层级，复诊时一秒翻出关键趋势",
            "gallery_desc": "延续清爽医护蓝渐变 Hero 与全域无边框胶囊交互，信息克制易读，长辈与患者日常记录零负担。",
            "gallery": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 840, "h": 1826, "alt": "肾宝保今日监测首页", "title": "今日照护与监测总览", "caption": "按腹透、血透、移植或慢病模式自动聚合当日待办、体重血压与饮水超滤关键指标。"},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 840, "h": 1826, "alt": "肾宝保数据趋势与化验追踪", "title": "超滤、体重与化验长期趋势", "caption": "清晰对比肌酐、eGFR、血钾及每日出入量变化，帮助医生快速把握近期波动。"},
                {"src": "/assets/products/shenbaobao/home-card.webp", "w": 840, "h": 1824, "alt": "肾宝保医护一致化监测卡片视图", "title": "复诊友好的一页摘要", "caption": "结构化呈现核心体征与近期记录，配合本机医疗原件档案，复查沟通更高效。"},
            ],
            "features_kicker": "HIGHLIGHTS / 贴合真实肾病照护流程",
            "features_title": "让每天必须完成的记录，变得安静而轻松",
            "features_desc": "没有多余打卡焦虑与弹窗干扰，只聚焦对患者和主治医生真正有用的日常数据。",
            "features": [
                ("01 / CARE MODES", "覆盖腹透、血透、移植与慢病", "一键切换对应阶段，自动展示换液超滤、干体重、移植饮水目标或慢病随访卡片。"),
                ("02 / LAB TRENDS", "关键化验指标长期追踪", "集中记录肌酐、eGFR、血钾、血磷、血红蛋白等化验项，历史曲线一目了然。"),
                ("03 / MEDICATION & REFILL", "用药提醒与药盒余量倒数", "按方案准时提醒服药，清晰显示剩余库存与预计可用天数，避免断药慌乱。"),
                ("04 / LOCAL-FIRST PRIVACY", "本机隐私存储与医疗原件档案", "所有健康记录与检查单原件均默认保存在设备本地，无强制云备份，完整掌控个人隐私。"),
            ],
            "faq": [
                ("肾宝保会强制把我的健康数据上传到云端吗？", "不会。肾宝保坚持本机隐私优先，日常透析、化验与医疗原件默认仅保存在你的 iPhone 本地，不强制云备份。"),
                ("支持哪些肾脏照护阶段？", "支持腹膜透析（CAPD/APD）、血液透析、肾移植术后（含饮水提醒）及慢性肾病（CKD）日常管理。"),
                ("最低支持什么 iOS 版本？", "支持 iOS 26 及以上系统，充分适配原生界面交互体验。"),
                ("哪里可以查看支持文档和隐私政策？", "可随时访问肾宝保支持中心（touxi-riji-legal-site.vercel.app）及隐私政策页面。"),
            ],
        },
        "en": {
            "name": "Shenbaobao",
            "schema_name": "Shenbaobao",
            "title": "Shenbaobao — Local-First Kidney, Peritoneal & Hemodialysis Tracker for iPhone",
            "description": "Local-first iPhone tracker for peritoneal dialysis, hemodialysis, kidney transplant, and CKD—fluid balance, lab trends, meds, and medical archives.",
            "og_image": "/assets/products/shenbaobao/home-card.webp",
            "og_alt": "Shenbaobao iPhone daily kidney monitoring and lab trends screenshots",
            "eyebrow": "IOS 26+ · LOCAL-FIRST PRIVACY · KIDNEY CARE",
            "h1_html": "Dialysis balance, lab trends, and meds—<em>calmly organized</em>.",
            "lead": "Built for peritoneal dialysis, hemodialysis, kidney transplant, and CKD daily routines. Track ultrafiltration, blood pressure, weight, creatinine/eGFR labs, medication stock, and original medical documents privately on device.",
            "chips": ["PD / HD / Transplant / CKD", "Fluid & UF Trends", "Med Stock & Reminders", "Medical Doc Archive", "Local-First (No Forced Cloud)"],
            "primary_cta": {"label": "Download on App Store ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6771288893"},
            "secondary_cta": {"label": "Support & Privacy ↗", "href": "https://touxi-riji-legal-site.vercel.app/"},
            "meta_note": "Requires iOS 26+ · Local-first storage with no forced cloud backup · Personal tracking aid, not medical advice",
            "download_url": "https://apps.apple.com/app/id6771288893",
            "extra_links": [
                {"label": "Support Center", "href": "https://touxi-riji-legal-site.vercel.app/"},
                {"label": "Privacy Policy", "href": "https://touxi-riji-legal-site.vercel.app/privacy"},
            ],
            "feature_list": [
                "Dedicated modes for Peritoneal Dialysis, Hemodialysis, Kidney Transplant, and CKD",
                "Daily fluid intake/output, ultrafiltration, blood pressure, and weight tracking",
                "Long-term lab charts for creatinine, eGFR, potassium, and phosphorus",
                "Medication schedules, inventory countdown, and transplant hydration reminders",
                "On-device medical document archive with no forced cloud backup",
            ],
            "hero_shots": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 840, "h": 1826, "alt": "Shenbaobao iPhone Today monitoring screenshot"},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 840, "h": 1826, "alt": "Shenbaobao iPhone trends and lab tracking screenshot"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS",
            "gallery_title": "Calm medical clarity designed for clinic visits",
            "gallery_desc": "Clean clinical blue gradients and borderless native capsules keep daily numbers effortless to log and easy to review with your nephrologist.",
            "gallery": [
                {"src": "/assets/products/shenbaobao/home.webp", "w": 840, "h": 1826, "alt": "Shenbaobao Today care dashboard", "title": "Today Monitoring Hub", "caption": "Adapts to PD, HD, Transplant, or CKD mode to highlight today's fluid balance, vitals, and care checklist."},
                {"src": "/assets/products/shenbaobao/trends.webp", "w": 840, "h": 1826, "alt": "Shenbaobao lab and fluid trend charts", "title": "Fluid, Weight & Lab Trends", "caption": "Visualize ultrafiltration, weight shifts, creatinine, eGFR, and potassium trends across weeks and months."},
                {"src": "/assets/products/shenbaobao/home-card.webp", "w": 840, "h": 1824, "alt": "Shenbaobao clinical summary cards", "title": "Visit-Ready Records", "caption": "Structured summaries paired with your local medical document archive make follow-up appointments smoother."},
            ],
            "features_kicker": "HIGHLIGHTS",
            "features_title": "Built around real kidney care routines",
            "features_desc": "Calm, structured, and private—zero social clutter or intrusive ads.",
            "features": [
                ("01 / CARE MODES", "PD, HD, Transplant & CKD", "Tailored cards for dialysis exchanges, dry weight, post-transplant hydration targets, and routine follow-ups."),
                ("02 / LAB TRACKING", "Long-Term Biomarker History", "Keep creatinine, eGFR, potassium, phosphorus, and hemoglobin trends clearly charted in one place."),
                ("03 / MEDICATIONS", "Schedules & Refill Awareness", "Dose reminders paired with clear remaining inventory counts so critical prescriptions never run dry."),
                ("04 / PRIVACY FIRST", "On-Device Storage & Archives", "All health entries and scanned medical originals stay on your iPhone with no forced cloud backup."),
            ],
            "faq": [
                ("Does Shenbaobao require cloud backup?", "No. Shenbaobao is local-first by default—your dialysis logs, labs, and medical originals stay on your iPhone without forced cloud backup."),
                ("Which kidney care stages are supported?", "Peritoneal dialysis, hemodialysis, kidney transplant recovery (including hydration reminders), and chronic kidney disease (CKD)."),
                ("What iOS version is required?", "Shenbaobao supports iOS 26 and later."),
                ("Where can I find the Support Center and Privacy Policy?", "Visit touxi-riji-legal-site.vercel.app for support guides and the full privacy policy."),
            ],
        },
    },
    {
        "slug": "forge",
        "subdomain": "forge",
        "software_version": "1.9.0",
        "theme_class": "theme-forge",
        "theme_color": "#F7F7F8",
        "subtitle_tag": "MACOS · LINUX · MCP RUNTIME",
        "mark": "F",
        "category": "DeveloperApplication",
        "os": "macOS, Linux, WSL2",
        "hero_kind": "desktop",
        "zh": {
            "name": "Forge",
            "schema_name": "Forge",
            "title": "Forge — 本地优先的 AI 助手 MCP 执行运行时与原生桌面工作台",
            "description": "Forge 是本地优先、支持 Claude、Codex、Gemini 与 ChatGPT 的 MCP 执行运行时，提供工作区权限边界、原生 macOS 桌面客户端 V3、长任务断点续跑与可验证交付。",
            "og_image": "/assets/products/forge/workbench-cn.webp",
            "og_alt": "Forge 本地优先 MCP 运行时与工作台架构界面",
            "eyebrow": "V1.9.0 · OPEN SOURCE · LOCAL-FIRST MCP RUNTIME",
            "h1_html": "给 AI 助手装上<em>可控的本地执行引擎</em>。",
            "lead": "让 Claude、Gemini、Codex 与 ChatGPT 通过标准 MCP 协议安全操作你的本地代码仓、终端、iOS 真机与浏览器。工作区权限边界清晰可审计，长任务支持后台持久化与断点续跑。",
            "chips": ["标准 MCP 协议", "工作区权限边界", "原生 macOS 工作台", "长任务断点续跑", "多仓库并发编排"],
            "primary_cta": {"label": "在 GitHub 查看源码 ↗", "short": "GitHub ↗", "href": "https://github.com/moretea-labs/forge"},
            "secondary_cta": {"label": "查看运行界面", "href": "#screenshots"},
            "cli": "npm install -g @moretea-labs/forge@latest",
            "meta_note": "开源支持 macOS / Linux / WSL2 · 兼容 Claude Desktop、Gemini、Codex 与任意 MCP 客户端",
            "download_url": "https://github.com/moretea-labs/forge",
            "extra_links": [{"label": "官方文档", "href": "https://moretea-labs.github.io/forge/"}],
            "feature_list": [
                "统一 MCP 运行时连接本地终端、Git 仓库、iOS 构建与桌面浏览器",
                "显式工作区授权边界与高风险操作确认机制",
                "持久化 Process Runtime 支持长任务后台运行与断线重连",
                "原生 SwiftUI macOS 桌面客户端 V3，扁平高效",
                "支持多仓库隔离与资源租约并发编排",
            ],
            "hero_shots": [
                {"src": "/assets/products/forge/workbench-cn.webp", "w": 1448, "h": 1086, "alt": "Forge 本地 MCP 执行运行时工作流示意图"},
            ],
            "gallery_kicker": "WORKBENCH / 运行架构与桌面端实景",
            "gallery_title": "从命令行运行时到原生桌面工作台",
            "gallery_desc": "采用 Precision Porcelain / Precision Graphite 扁平工作台视觉，拒绝浮夸装饰，把每个进程状态、授权边界与验证结果直接摊开在眼前。",
            "gallery": [
                {"src": "/assets/products/forge/workbench-cn.webp", "w": 1448, "h": 1086, "alt": "Forge MCP 多端编排架构", "title": "统一 MCP 执行中枢", "caption": "把代码仓读写、构建检查、GitHub Issues、iOS 真机安装与浏览器操作收敛为受控的强类型能力。"},
                {"src": "/assets/products/forge/gui-final.webp", "w": 1600, "h": 1024, "alt": "Forge 原生桌面工作台实机截图", "title": "原生桌面工作台界面", "caption": "扁平清晰的会话、仓库与任务视图，支持浅色/深色主题与实时执行日志追踪。"},
            ],
            "features_kicker": "HIGHLIGHTS / 工程级可靠性",
            "features_title": "不止能执行命令，更能为结果负责",
            "features_desc": "为高频真实开发场景设计的运行时底座，解决 AI 编码时常见的权限失控、长任务超时与状态丢失问题。",
            "features": [
                ("01 / WORKSPACE POLICY", "细粒度工作区与命令边界", "所有文件写入、Git 操作与高危命令都在显式策略与授权边界内运行，拒绝盲目越权修改。"),
                ("02 / DURABLE PROCESSES", "持久化进程与断点续跑", "编译、全量回归或部署任务由独立 Process Runtime 托管，会话刷新或中断也不丢状态。"),
                ("03 / PLUGIN ECOSYSTEM", "强类型插件：iOS / GitHub / Computer", "开箱覆盖 Xcode 构建真机安装、App Store Connect、GitHub 协作与原生桌面/Chrome 自动化。"),
                ("04 / MULTI-REPO", "多仓库租约与并发隔离", "精准按仓库、分支与物理设备协调锁资源，互不冲突的任务可安全并行推进。"),
            ],
            "faq": [
                ("Forge 支持哪些 AI 模型或客户端？", "Forge 基于标准 MCP（Model Context Protocol）协议，支持接入 Gemini、Claude、Codex、ChatGPT 及任意兼容 MCP 的客户端。"),
                ("代码和敏感凭证会上传到第三方服务器吗？", "不会。Forge 是本地优先运行时，代码读写、命令执行与仓库状态全部运行在你自己的 Mac 或 Linux 主机上。"),
                ("如何快速安装体验？", "通过 `npm install -g @moretea-labs/forge@latest` 安装，或在 GitHub 仓库查看完整部署与客户端接入文档。"),
                ("适合哪些开发场景？", "适合需要跨仓库协作、自动化构建测试、iOS/macOS 真机调试验证以及长链路工程交付的开发者与独立工作室。"),
            ],
        },
        "en": {
            "name": "Forge",
            "schema_name": "Forge",
            "title": "Forge — Local-First MCP Execution Runtime & Native Desktop Workbench",
            "description": "Forge is a local-first MCP execution runtime for Claude, Codex, Gemini, and ChatGPT with explicit workspace boundaries, durable processes, and a native macOS workbench.",
            "og_image": "/assets/products/forge/workbench-en.webp",
            "og_alt": "Forge local-first MCP execution runtime workflow and workbench",
            "eyebrow": "V1.9.0 · OPEN SOURCE · LOCAL-FIRST MCP RUNTIME",
            "h1_html": "A <em>controlled local runtime</em> for your AI coding agents.",
            "lead": "Connect Claude, Gemini, Codex, or ChatGPT to your real Git repositories, terminal checks, iOS devices, and browser via standard MCP—backed by explicit workspace policies and durable process recovery.",
            "chips": ["Standard MCP", "Workspace Boundaries", "Native macOS Workbench", "Durable Processes", "Multi-Repo Orchestration"],
            "primary_cta": {"label": "View on GitHub ↗", "short": "GitHub ↗", "href": "https://github.com/moretea-labs/forge"},
            "secondary_cta": {"label": "See Workbench", "href": "#screenshots"},
            "cli": "npm install -g @moretea-labs/forge@latest",
            "meta_note": "Open source for macOS, Linux & WSL2 · Works with Gemini, Claude, Codex & any MCP client",
            "download_url": "https://github.com/moretea-labs/forge",
            "extra_links": [{"label": "Docs", "href": "https://moretea-labs.github.io/forge/"}],
            "feature_list": [
                "Unified MCP runtime for local repositories, builds, iOS devices, and desktop browser control",
                "Explicit workspace authorization boundaries and auditable confirmation gates",
                "Durable Process Runtime surviving client reconnects and long builds",
                "Flat native macOS desktop workbench in Precision Porcelain & Graphite",
                "Resource-leased multi-repository parallel orchestration",
            ],
            "hero_shots": [
                {"src": "/assets/products/forge/workbench-en.webp", "w": 1536, "h": 1024, "alt": "Forge local MCP execution runtime architecture"},
            ],
            "gallery_kicker": "WORKBENCH & ARCHITECTURE",
            "gallery_title": "From CLI runtime to native macOS workbench",
            "gallery_desc": "Built in Precision Porcelain and Precision Graphite with flat, zero-clutter surfaces that keep process state, approvals, and verification evidence front and center.",
            "gallery": [
                {"src": "/assets/products/forge/workbench-en.webp", "w": 1536, "h": 1024, "alt": "Forge MCP multi-model execution runtime", "title": "Unified MCP Execution Hub", "caption": "Exposes repository edits, focused checks, GitHub workflows, iOS device installs, and desktop automation through strongly typed capabilities."},
                {"src": "/assets/products/forge/gui-final.webp", "w": 1600, "h": 1024, "alt": "Forge native desktop workbench screenshot", "title": "Native Desktop Workbench", "caption": "Flat, high-clarity workspace for active sessions, repository status, and live streaming build/test logs."},
            ],
            "features_kicker": "HIGHLIGHTS",
            "features_title": "Engineered for verifiable delivery, not blind shell scripts",
            "features_desc": "Solves the real operational gaps of agentic software engineering: runaway permissions, dropped builds, and multi-repo collisions.",
            "features": [
                ("01 / WORKSPACE POLICY", "Explicit Authorization Boundaries", "Scoped repository permissions and confirmation gates ensure agents never touch unintended paths or destructive commands."),
                ("02 / DURABLE RUNTIME", "Resumable Long-Running Jobs", "Builds, test suites, and deploys run in a managed Process Runtime that survives reconnects without duplicating side effects."),
                ("03 / TYPED PLUGINS", "iOS, GitHub & Computer GUI", "First-party typed plugins cover Xcode/Simulator/device builds, App Store Connect, GitHub Issues, and macOS/Chrome automation."),
                ("04 / CONCURRENCY", "Resource-Safe Multi-Repo", "Leases isolate real conflicts like Git refs, build caches, and physical iPhones while independent repos run in parallel."),
            ],
            "faq": [
                ("Which AI models and clients work with Forge?", "Forge speaks standard MCP (Model Context Protocol), working with Gemini, Claude, Codex, ChatGPT, and any MCP-compatible client."),
                ("Does Forge send my source code to a third-party cloud?", "No. Forge runs local-first on your own Mac or Linux machine—your repositories and execution state remain under your control."),
                ("How do I install Forge?", "Run `npm install -g @moretea-labs/forge@latest` or follow the setup guide in the GitHub repository."),
                ("Who is Forge built for?", "Solo makers and engineering teams who want auditable, repeatable AI-assisted development across real codebases and Apple devices."),
            ],
        },
    },
    {
        "slug": "tinymoments",
        "subdomain": "tinymoments",
        "theme_class": "theme-tinymoments",
        "theme_color": "#FBF8F3",
        "subtitle_tag": "IPHONE · LUNAR & COUNTDOWN WIDGETS",
        "icon": "/assets/products/tinymoments/icon.webp",
        "category": "LifestyleApplication",
        "os": "iOS 17+",
        "hero_kind": "phone",
        "zh": {
            "name": "小小纪念日",
            "schema_name": "小小纪念日",
            "title": "小小纪念日 Tiny Moments — 农历生日自动换算与暖色纸感桌面倒数日",
            "description": "小小纪念日是一款安静好看的 iPhone 倒数日与纪念日 App，支持公历与农历生日自动重复（含闰月）、提前多档提醒以及暖色纸感主屏与锁屏小组件。",
            "og_image": "/assets/products/tinymoments/zh-days.webp",
            "og_alt": "小小纪念日 iPhone 重要日子与农历生日实机截图",
            "eyebrow": "IPHONE · 公历与农历自动换算 · 安静无广告",
            "h1_html": "把重要的日子，<em>温柔地放在桌面</em>。",
            "lead": "不再每年手动翻日历算爸妈的农历生日。小小纪念日自动换算每年农历与闰月，用温暖克制的纸感卡片和主屏/锁屏小组件，提前提醒每一个值得珍惜的纪念日。",
            "chips": ["农历生日自动重复", "闰月精准换算", "暖色纸感小组件", "提前多档提醒", "零账号本机隐私"],
            "primary_cta": {"label": "在 App Store 下载 ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6796884084"},
            "secondary_cta": {"label": "查看实机界面", "href": "#screenshots"},
            "meta_note": "支持 iPhone · 无需注册登录 · 无广告无信息流",
            "download_url": "https://apps.apple.com/app/id6796884084",
            "feature_list": [
                "公历与农历生日/纪念日自动重复，精准处理农历闰月",
                "主屏与锁屏暖色纸感小组件，抬手即见倒数天数",
                "支持当天、提前 1 天、3 天、7 天等多档温和提醒",
                "纯净无广告、无需登录账号，全部日子保存在本机",
            ],
            "hero_shots": [
                {"src": "/assets/products/tinymoments/zh-days.webp", "w": 840, "h": 1817, "alt": "小小纪念日重要日子倒数主界面"},
                {"src": "/assets/products/tinymoments/zh-lunar.webp", "w": 840, "h": 1817, "alt": "小小纪念日农历生日自动换算界面"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS / 最新实机界面",
            "gallery_title": "像一张放在书桌上的暖色卡片",
            "gallery_desc": "摒弃花哨社交与弹窗广告，以温润纸感底色与克制珊瑚红点缀，让家人和爱人的重要日子一眼可见。",
            "gallery": [
                {"src": "/assets/products/tinymoments/zh-days.webp", "w": 840, "h": 1817, "alt": "小小纪念日重要日子首页", "title": "重要日子一眼总览", "caption": "即将到来的生日、纪念日与倒数日按时间轻盈排列，主次分明。"},
                {"src": "/assets/products/tinymoments/zh-lunar.webp", "w": 840, "h": 1817, "alt": "小小纪念日农历生日设置", "title": "农历生日与闰月自动换算", "caption": "一次录入农历日期，每年自动计算对应公历日期与剩余天数。"},
                {"src": "/assets/products/tinymoments/zh-reminders.webp", "w": 840, "h": 1817, "alt": "小小纪念日提前提醒设置", "title": "刚刚好的提前提醒", "caption": "自由组合提前天数与提醒时刻，从容准备礼物和祝福。"},
                {"src": "/assets/products/tinymoments/zh-all.webp", "w": 840, "h": 1817, "alt": "小小纪念日全部事件列表", "title": "清爽归档全部纪念日", "caption": "正数「已经在一起」与倒数「距离下次生日」清晰区分，随时检索。"},
            ],
            "features_kicker": "HIGHLIGHTS / 小而美的设计细节",
            "features_title": "安静陪伴，不打扰你的日常",
            "features_desc": "每一处交互都尽量简单直观，打开即记，记完就安心交给小组件和提醒。",
            "features": [
                ("01 / LUNAR CALENDAR", "农历与闰月精准自动重复", "完美支持家人的农历生日和传统节日，无需每年重新查万年历修改提醒。"),
                ("02 / PAPER WIDGETS", "主屏与锁屏暖色纸感小组件", "自然融入 iOS 桌面风格，不破坏壁纸美感，解锁前就能看到临近的重要日子。"),
                ("03 / GENTLE REMINDERS", "提前多档自定义提醒", "支持当天、提前 1 天、3 天或一周提醒，留出从容订花、买礼物的时间。"),
                ("04 / PURE & PRIVATE", "零账号、零广告、零追踪", "不需要手机号登录，也没有开屏广告，所有私人纪念日安安静静留在你的 iPhone 里。"),
            ],
            "faq": [
                ("支持农历闰月生日吗？", "支持。小小纪念日内置完整的农历历法换算，每年自动计算对应的公历提醒日期。"),
                ("需要注册账号才能使用吗？", "不需要。打开 App 即可直接记录，不收集个人隐私，也没有任何广告推送。"),
                ("支持桌面和锁屏小组件吗？", "支持多种尺寸的 iOS 主屏与锁屏小组件，可直接固定最关心的一两个重要日子。"),
                ("正数纪念日（如相恋第几天）也支持吗？", "支持。无论是已经走过的天数，还是距离下一次生日的倒数，都能清晰呈现。"),
            ],
        },
        "en": {
            "name": "Tiny Moments",
            "schema_name": "Tiny Moments",
            "title": "Tiny Moments — Calm Lunar & Solar Countdown App with Warm Paper Widgets",
            "description": "Quiet, ad-free iPhone countdown app with automatic lunar & solar birthday repeats, gentle advance reminders, and warm paper widgets.",
            "og_image": "/assets/products/tinymoments/raw-home.webp",
            "og_alt": "Tiny Moments iPhone countdown and warm paper anniversary interface",
            "eyebrow": "IPHONE · LUNAR & SOLAR COUNTDOWNS · AD-FREE",
            "h1_html": "Keep the days that matter <em>gently in sight</em>.",
            "lead": "Never miss a family lunar birthday or anniversary again. Tiny Moments handles solar and lunar repeats automatically, pairing calm advance reminders with warm paper-toned Home & Lock Screen widgets.",
            "chips": ["Lunar & Solar Repeats", "Leap Month Aware", "Warm Paper Widgets", "Gentle Reminders", "Zero Account & Ad-Free"],
            "primary_cta": {"label": "Download on App Store ↗", "short": "App Store ↗", "href": "https://apps.apple.com/app/id6796884084"},
            "secondary_cta": {"label": "See Screenshots", "href": "#screenshots"},
            "meta_note": "For iPhone · No account required · 100% ad-free and private",
            "download_url": "https://apps.apple.com/app/id6796884084",
            "feature_list": [
                "Automatic solar and Chinese lunar birthday/anniversary repeats including leap months",
                "Warm paper-inspired Home Screen and Lock Screen widgets",
                "Flexible advance reminders (same day, 1 day, 3 days, 1 week ahead)",
                "No sign-up, no ads, and private on-device storage",
            ],
            "hero_shots": [
                {"src": "/assets/products/tinymoments/raw-home.webp", "w": 840, "h": 1825, "alt": "Tiny Moments iPhone Home screen"},
                {"src": "/assets/products/tinymoments/raw-all.webp", "w": 840, "h": 1825, "alt": "Tiny Moments all events list"},
            ],
            "gallery_kicker": "REAL SCREENSHOTS",
            "gallery_title": "Calm like a warm paper card on your desk",
            "gallery_desc": "Zero social clutter or flashy banners—just warm paper tones, clear day counts, and effortless lunar/solar scheduling.",
            "gallery": [
                {"src": "/assets/products/tinymoments/raw-home.webp", "w": 840, "h": 1825, "alt": "Tiny Moments home view", "title": "Upcoming Moments at a Glance", "caption": "See your nearest birthdays, anniversaries, and milestones in a calm, distraction-free layout."},
                {"src": "/assets/products/tinymoments/raw-new.webp", "w": 840, "h": 1825, "alt": "Tiny Moments create lunar or solar event", "title": "Solar & Lunar Date Picker", "caption": "Set lunar birthdays once—Tiny Moments converts them to the exact solar date every year automatically."},
                {"src": "/assets/products/tinymoments/raw-all.webp", "w": 840, "h": 1825, "alt": "Tiny Moments all events archive", "title": "Clean Milestone Archive", "caption": "Track both count-ups (days together) and countdowns (days until next birthday) in one tidy list."},
            ],
            "features_kicker": "HIGHLIGHTS",
            "features_title": "Quiet utility crafted for everyday warmth",
            "features_desc": "Open, add a date in seconds, and let gentle widgets and reminders do the rest.",
            "features": [
                ("01 / LUNAR ENGINE", "Automatic Lunar & Leap-Month Repeats", "Handles Chinese lunar birthdays accurately year after year without manual calendar math."),
                ("02 / PAPER WIDGETS", "Home & Lock Screen Widgets", "Tasteful warm-paper widgets blend naturally with your iOS wallpaper while keeping key dates visible."),
                ("03 / REMINDERS", "Thoughtful Advance Alerts", "Schedule reminders days ahead so you always have time to plan a thoughtful gift or call."),
                ("04 / PRIVACY", "No Sign-Up, No Ads", "Everything stays privately on your iPhone with zero accounts, tracking, or intrusive popups."),
            ],
            "faq": [
                ("Does Tiny Moments support lunar birthdays and leap months?", "Yes. Enter a lunar birthday once and Tiny Moments automatically calculates the right date every year."),
                ("Do I need to create an account?", "No. Tiny Moments works immediately on-device with no account and zero ads."),
                ("Are Home Screen and Lock Screen widgets included?", "Yes, multiple warm paper-toned widget sizes are included for both Home and Lock Screen."),
                ("Can it track both count-ups and countdowns?", "Yes—track how many days since an anniversary as well as countdowns to upcoming milestones."),
            ],
        },
    },
]


def main():
    for prod in PRODUCTS:
        slug = prod["slug"]
        zh_path = ROOT / slug / "index.html"
        en_path = ROOT / "en" / slug / "index.html"
        zh_path.parent.mkdir(parents=True, exist_ok=True)
        en_path.parent.mkdir(parents=True, exist_ok=True)
        zh_path.write_text(render_page(prod, "zh-CN"), encoding="utf8")
        en_path.write_text(render_page(prod, "en"), encoding="utf8")
        print(f"GENERATED {slug}/index.html & en/{slug}/index.html -> https://{prod['subdomain']}.moretea-lab.tech/")


if __name__ == "__main__":
    main()
