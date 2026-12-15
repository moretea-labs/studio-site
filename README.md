# Moretea Lab

The official bilingual product hub for https://moretea-lab.tech/.

## Products and release authority

The public catalogue currently contains **five available products** and **four projects still in development or exploration**:

- **App Store:** Avela / Avela Meds, TempoVela, 小小纪念日 / Tiny Moments, and 肾宝保 / Shenbaobao. Avela retains its independent product site; Tiny Moments links to its own official website; Shenbaobao links to its product, support and privacy pages.
- **Open source:** Forge, with its GitHub repository, npm package and documentation as the public destinations.
- **In development or exploration:** Leafspan, Veilspace, TranslateDesk and AgentMail. These remain separate from publicly available products and carry no download or release-date claims.

Product availability is grounded in the official App Store listing or public source release. Do not promote unfinished features as shipped. The TempoVela page deliberately excludes unfinished course flows and score-following. Shenbaobao's current public privacy boundary is stated explicitly: local-first records, with no account sync, cloud backup or cross-device restoration.

## Layout and design

- Forge is the flagship entry, followed by a four-app catalogue; the development section contains only the four projects that are not publicly released.
- Avela and TempoVela use first-party screenshots. Tiny Moments and Shenbaobao use typographic brand panels rather than fabricated app screenshots.
- Forge, TempoVela and Shenbaobao have bilingual product pages; Avela and Tiny Moments retain their independent official product sites.
- Bilingual static HTML/CSS, accessible navigation, keyboard focus, alt text and reduced-motion support.
- Canonical URLs, reciprocal hreflang, sitemap, robots, Open Graph and a JSON-LD public-product list.
- No backend, CMS, tracking, third-party UI libraries or duplicated release authority.

## Acceptance and preview

Run `python3 scripts/check_site.py` for static content, links, structured data and SEO checks. Prefer previewing the actual deployment and adjusting the layout over adding UI automation tests. Visual design acceptance is a separate user gate; do not promote a preview to production without explicit approval.

## Domain and deployment

Continue the existing Vercel `moretea-studio` project and Cloudflare DNS for `moretea-lab.tech`; do not alter the Avela subdomain, unrelated domains or private credentials. The Vercel project is not GitHub-linked, so a GitHub merge does not by itself update production. Use preview deployment first and keep production promotion separate.

Forge Requirement: `REQ-MORETEA-STUDIO-WEBSITE-20261113`
Forge Plan: `PLAN-MORETEA-STUDIO-WEBSITE-20261113`
Progress authority: https://github.com/moretea-labs/studio-site/issues/1
