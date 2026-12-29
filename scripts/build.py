#!/usr/bin/env python3
"""
Генератор статического сайта-библиотеки сниппетов для Webflow (Cloudflare Pages)
и актуального README.md (подборка инструментов + каталог сниппетов) для GitHub.
"""

import argparse
import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "snippets.json"
SNIPPETS_DIR = ROOT / "snippets"
SITE_DIR = ROOT / "site"
ASSETS_DIR = SITE_DIR / "assets"

WCPE_BASE_URL = (
    "https://chromewebstore.google.com/detail/"
    "wcpe-webflow-code-paste-e/fghmhoahklmdjhmojpppjkjiicgpanlh"
)
REPO_URL = "https://github.com/TRVL5/webflow-snippets"


def wcpe_url(campaign: str) -> str:
    return f"{WCPE_BASE_URL}?utm_source=webflow-snippets&utm_medium=site&utm_campaign={campaign}"


STYLE_CSS = """\
:root {
  --bg: #0c0e14;
  --surface: #131620;
  --surface-2: #1a1e2b;
  --border: rgba(255, 255, 255, 0.09);
  --text: #eef0f6;
  --muted: #9aa3b5;
  --accent: #4c5dff;
  --accent-hover: #6272ff;
  --success: #22c55e;
  --radius: 14px;
  --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --sans: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: var(--sans);
  background: var(--bg);
  color: var(--text);
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
}
a { color: #9aa8ff; text-decoration: none; }
a:hover { text-decoration: underline; }

.container {
  width: 100%;
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 20px;
}

.topbar {
  border-bottom: 1px solid var(--border);
  background: rgba(12, 14, 20, 0.85);
  backdrop-filter: blur(10px);
  position: sticky;
  top: 0;
  z-index: 20;
}
.topbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  height: 60px;
}
.brand {
  font-weight: 700;
  font-size: 16px;
  color: var(--text);
  display: flex;
  align-items: center;
  gap: 10px;
}
.brand:hover { text-decoration: none; }
.brand-badge {
  width: 26px;
  height: 26px;
  border-radius: 7px;
  background: var(--accent);
  color: #fff;
  font-family: var(--mono);
  font-size: 12px;
  font-weight: 700;
  display: grid;
  place-items: center;
}
.nav {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
}
.nav a { color: var(--muted); }
.nav a:hover { color: var(--text); text-decoration: none; }
.nav .nav-cta {
  background: var(--accent);
  color: #fff;
  padding: 7px 14px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 13px;
}
.nav .nav-cta:hover { background: var(--accent-hover); }

.hero {
  padding: 56px 0 32px;
}
.hero-tag {
  display: inline-block;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: #b4beff;
  background: rgba(76, 93, 255, 0.14);
  border: 1px solid rgba(76, 93, 255, 0.35);
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 14px;
}
.hero h1 {
  margin: 0 0 12px;
  font-size: clamp(28px, 4.5vw, 44px);
  line-height: 1.15;
  letter-spacing: -0.02em;
}
.hero p {
  margin: 0;
  max-width: 660px;
  color: var(--muted);
  font-size: 17px;
}

.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  margin: 26px 0 22px;
}
.search-input {
  flex: 1 1 260px;
  max-width: 380px;
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 14px;
  outline: none;
}
.search-input:focus { border-color: var(--accent); }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
  background: var(--surface);
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 7px 14px;
  font-size: 13px;
  cursor: pointer;
}
.chip:hover { color: var(--text); border-color: rgba(255,255,255,0.22); }
.chip.is-active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
  margin-bottom: 44px;
}
.card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 20px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  color: var(--text);
  transition: border-color 0.15s ease, transform 0.15s ease;
}
.card:hover {
  border-color: rgba(76, 93, 255, 0.55);
  transform: translateY(-2px);
  text-decoration: none;
}
.card-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: var(--muted);
}
.pill {
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: #c5cbe0;
  font-size: 11px;
  font-weight: 500;
}
.card h2 {
  margin: 0;
  font-size: 18px;
  line-height: 1.3;
}
.card p {
  margin: 0;
  color: var(--muted);
  font-size: 14px;
  flex: 1;
}
.card-foot {
  font-size: 13px;
  font-weight: 600;
  color: #9aa8ff;
}

.cta-banner {
  background: linear-gradient(135deg, rgba(76,93,255,0.16), rgba(76,93,255,0.05));
  border: 1px solid rgba(76, 93, 255, 0.32);
  border-radius: var(--radius);
  padding: 24px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin: 36px 0;
}
.cta-banner h3 { margin: 0 0 6px; font-size: 19px; }
.cta-banner p { margin: 0; color: var(--muted); font-size: 14px; max-width: 600px; }

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: var(--accent);
  color: #fff;
  border: 1px solid transparent;
  border-radius: 10px;
  padding: 10px 18px;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  white-space: nowrap;
}
.btn:hover { background: var(--accent-hover); text-decoration: none; }
.btn-ghost {
  background: var(--surface-2);
  color: var(--text);
  border-color: var(--border);
}
.btn-ghost:hover { background: #23283a; }
.btn.is-copied { background: var(--success); }

.breadcrumb {
  padding-top: 28px;
  font-size: 13px;
  color: var(--muted);
}
.snippet-header {
  padding: 14px 0 22px;
}
.snippet-header h1 {
  margin: 10px 0 10px;
  font-size: clamp(26px, 4vw, 38px);
  line-height: 1.2;
}
.snippet-header p {
  margin: 0;
  color: var(--muted);
  font-size: 16px;
  max-width: 720px;
}

.code-shell {
  background: #0a0c12;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  margin: 18px 0 28px;
}
.code-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 14px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  font-size: 13px;
  color: var(--muted);
}
.code-bar pre { margin: 0; }
.code-shell pre {
  margin: 0;
  padding: 18px;
  overflow-x: auto;
  font-family: var(--mono);
  font-size: 13px;
  line-height: 1.6;
  color: #e5e9f5;
}

.two-col {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 18px;
  margin-bottom: 28px;
}
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
}
.panel h2 { margin: 0 0 10px; font-size: 17px; }
.panel ol, .panel ul {
  margin: 0;
  padding-left: 20px;
  color: var(--muted);
  font-size: 14px;
}
.panel li { margin-bottom: 6px; }

.related-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 14px;
  margin: 14px 0 40px;
}

.tools-section {
  margin: 44px 0;
}
.tools-section h2 { margin: 0 0 14px; font-size: 22px; }
.tools-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 12px;
}
.tool-item {
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 14px;
}
.tool-item strong { display: block; margin-bottom: 3px; color: var(--text); }
.tool-item span { color: var(--muted); font-size: 13px; }

.empty {
  display: none;
  padding: 36px;
  text-align: center;
  color: var(--muted);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  margin-bottom: 40px;
}

.footer {
  border-top: 1px solid var(--border);
  padding: 24px 0 36px;
  color: var(--muted);
  font-size: 13px;
}
.footer-inner {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
}

@media (max-width: 640px) {
  .nav a.hide-sm { display: none; }
  .hero { padding: 36px 0 22px; }
}
"""

APP_JS = """\
(function () {
  // Кнопка копирования кода на страницах сниппетов
  document.querySelectorAll('[data-copy-target]').forEach((btn) => {
    const label = btn.textContent;
    btn.addEventListener('click', async () => {
      const target = document.getElementById(btn.getAttribute('data-copy-target'));
      if (!target) return;
      const text = target.textContent || '';
      try {
        await navigator.clipboard.writeText(text);
      } catch (_) {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
      }
      btn.textContent = 'Copied!';
      btn.classList.add('is-copied');
      setTimeout(() => {
        btn.textContent = label;
        btn.classList.remove('is-copied');
      }, 1800);
    });
  });

  // Поиск и фильтрация по категориям на главной
  const searchInput = document.getElementById('snippet-search');
  const cards = Array.from(document.querySelectorAll('[data-snippet-card]'));
  const chips = Array.from(document.querySelectorAll('[data-category-chip]'));
  const emptyBox = document.getElementById('empty-state');
  if (!cards.length) return;

  let activeCategory = 'all';

  function applyFilter() {
    const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const cat = card.getAttribute('data-category') || '';
      const haystack = (card.getAttribute('data-search') || '').toLowerCase();
      const catMatch = activeCategory === 'all' || cat === activeCategory;
      const qMatch = !query || haystack.includes(query);
      const show = catMatch && qMatch;
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });
    if (emptyBox) {
      emptyBox.style.display = visible === 0 ? 'block' : 'none';
    }
  }

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      activeCategory = chip.getAttribute('data-category-chip') || 'all';
      chips.forEach((c) => c.classList.toggle('is-active', c === chip));
      applyFilter();
    });
  });

  if (searchInput) {
    searchInput.addEventListener('input', applyFilter);
  }
})();
"""

CURATED_TOOLS = [
    ("WCPE (Chrome Side Panel)", wcpe_url("tools-list"), "Fast HTML/CSS/JS embed editor beside Webflow Designer with CodeMirror highlighting, autosave, and snippet library."),
    ("Lenis", "https://github.com/darkroomengineering/lenis", "Smooth inertial scrolling library popular in modern Webflow builds."),
    ("GSAP", "https://gsap.com/", "Industry-standard JavaScript animation library for scroll and timeline effects."),
    ("Finsweet Attributes", "https://finsweet.com/attributes", "No-code attributes for CMS filtering, load more, sorting, and sliders in Webflow."),
    ("Relume Library", "https://www.relume.io/", "Component library and sitemap/wireframe tooling for faster Webflow layouts."),
    ("Flowbase", "https://www.flowbase.co/", "Webflow templates, cloneables, and UI components."),
    ("Slater", "https://slater.app/", "External code editor and script hosting workflow tailored for Webflow teams."),
    ("Memberstack", "https://www.memberstack.com/", "Authentication, gated content, and memberships for Webflow websites."),
]


def header_html(prefix: str, campaign: str) -> str:
    return f"""\
<header class="topbar">
  <div class="container topbar-inner">
    <a class="brand" href="{prefix}">
      <span class="brand-badge">WF</span>
      <span>Webflow Snippets</span>
    </a>
    <nav class="nav">
      <a class="hide-sm" href="{prefix}#snippets">Snippets</a>
      <a class="hide-sm" href="{prefix}#tools">Tools</a>
      <a class="hide-sm" href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
      <a class="nav-cta" href="{wcpe_url(campaign)}" target="_blank" rel="noopener">WCPE Extension</a>
    </nav>
  </div>
</header>"""


def footer_html() -> str:
    return f"""\
<footer class="footer">
  <div class="container footer-inner">
    <span>Open-source collection maintained on <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub (MIT License)</a>.</span>
    <span>Edit &amp; paste embeds faster with <a href="{wcpe_url('footer')}" target="_blank" rel="noopener">WCPE Side Panel</a>.</span>
  </div>
</footer>"""


def cta_block(campaign: str, heading: str, body: str) -> str:
    return f"""\
<section class="cta-banner">
  <div>
    <h3>{html.escape(heading)}</h3>
    <p>{html.escape(body)}</p>
  </div>
  <a class="btn" href="{wcpe_url(campaign)}" target="_blank" rel="noopener">Get WCPE for Chrome →</a>
</section>"""


def build_index(snippets: list[dict], base_url: str) -> str:
    categories = []
    for s in snippets:
        if s["category"] not in categories:
            categories.append(s["category"])

    chips = ['<button class="chip is-active" type="button" data-category-chip="all">All</button>']
    for cat in categories:
        chips.append(
            f'<button class="chip" type="button" data-category-chip="{html.escape(cat)}">'
            f'{html.escape(cat)}</button>'
        )

    cards = []
    for s in snippets:
        search_blob = " ".join([s["title"], s["description"], s["category"], *s["tags"]])
        cards.append(f"""\
<a class="card" href="./snippets/{s['slug']}/" data-snippet-card data-category="{html.escape(s['category'])}" data-search="{html.escape(search_blob)}">
  <div class="card-meta">
    <span class="pill">{html.escape(s['category'])}</span>
    <span>{html.escape(s['placement'])}</span>
  </div>
  <h2>{html.escape(s['title'])}</h2>
  <p>{html.escape(s['description'])}</p>
  <span class="card-foot">View &amp; copy code →</span>
</a>""")

    tools = []
    for name, url, desc in CURATED_TOOLS:
        tools.append(f"""\
<a class="tool-item" href="{html.escape(url)}" target="_blank" rel="noopener">
  <strong>{html.escape(name)}</strong>
  <span>{html.escape(desc)}</span>
</a>""")

    canonical = f"{base_url.rstrip('/')}/"
    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Webflow Code Snippets & Tools",
        "description": "Free copy-paste HTML, CSS, and JavaScript snippets for Webflow plus a curated list of developer tools and extensions.",
        "url": canonical,
    }, ensure_ascii=False)

    return f"""\
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Webflow Code Snippets &amp; Tools — Free Copy-Paste HTML/CSS/JS</title>
  <meta name="description" content="Production-ready copy-paste HTML, CSS, and JavaScript snippets for Webflow: Lenis smooth scroll, custom scrollbar, marquee, dark mode, calculator, and more." />
  <meta name="google-site-verification" content="cQMwufHC0BaXbaKtTMCnPUbofdHv3sUsjJnDVfToG_I" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="Webflow Code Snippets &amp; Tools" />
  <meta property="og:description" content="Free copy-paste HTML, CSS, and JavaScript snippets for Webflow sites, plus a curated list of Webflow tools." />
  <meta property="og:url" content="{canonical}" />
  <link rel="stylesheet" href="./assets/style.css" />
  <script type="application/ld+json">{json_ld}</script>
</head>
<body>
{header_html("./", "header-home")}
<main class="container">
  <section class="hero">
    <span class="hero-tag">Open-Source Library · {len(snippets)} Snippets</span>
    <h1>Copy-paste code snippets for Webflow.</h1>
    <p>Clean, lightweight HTML, CSS, and JavaScript snippets tested for Webflow layouts — no bloat, scoped styles, and clear instructions on where to paste them.</p>
  </section>

  <section id="snippets">
    <div class="controls">
      <input id="snippet-search" class="search-input" type="search" placeholder="Search snippets (e.g. lenis, marquee, dark mode)..." aria-label="Search snippets" />
      <div class="chips">{''.join(chips)}</div>
    </div>
    <div class="grid">{''.join(cards)}</div>
    <div id="empty-state" class="empty">No snippets matched your filter. Try clearing the search box.</div>
  </section>

  {cta_block(
      "home-banner",
      "Edit & paste Webflow embeds faster with WCPE",
      "Keep a CodeMirror syntax-highlighted editor and your personal snippet library right inside the Chrome Side Panel next to Webflow Designer."
  )}

  <section id="tools" class="tools-section">
    <h2>Curated Webflow Tools &amp; Extensions</h2>
    <div class="tools-list">{''.join(tools)}</div>
  </section>
</main>
{footer_html()}
<script src="./assets/app.js"></script>
</body>
</html>
"""


def build_snippet_page(s: dict, all_snippets: list[dict], base_url: str) -> str:
    canonical = f"{base_url.rstrip('/')}/snippets/{s['slug']}/"
    escaped_code = html.escape(s["code"])
    notes_li = "".join(f"<li>{html.escape(n)}</li>" for n in s["notes"])

    # Подбираем 3 похожих сниппета из той же категории или соседних
    same_cat = [x for x in all_snippets if x["slug"] != s["slug"] and x["category"] == s["category"]]
    others = [x for x in all_snippets if x["slug"] != s["slug"] and x["category"] != s["category"]]
    related = (same_cat + others)[:3]
    related_cards = "".join(f"""\
<a class="card" href="../{r['slug']}/">
  <div class="card-meta"><span class="pill">{html.escape(r['category'])}</span></div>
  <h2>{html.escape(r['short_title'])}</h2>
  <p>{html.escape(r['description'])}</p>
</a>""" for r in related)

    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": s["seo_title"],
        "description": s["description"],
        "url": canonical,
        "author": {"@type": "Organization", "name": "TRVL5"},
        "programmingLanguage": "HTML/CSS/JavaScript",
    }, ensure_ascii=False)

    raw_github_url = f"{REPO_URL}/blob/main/snippets/{s['slug']}.html"

    return f"""\
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(s['seo_title'])} | Webflow Snippets</title>
  <meta name="description" content="{html.escape(s['description'])}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{html.escape(s['seo_title'])}" />
  <meta property="og:description" content="{html.escape(s['description'])}" />
  <meta property="og:url" content="{canonical}" />
  <link rel="stylesheet" href="../../assets/style.css" />
  <script type="application/ld+json">{json_ld}</script>
</head>
<body>
{header_html("../../", f"header-{s['slug']}")}
<main class="container">
  <div class="breadcrumb"><a href="../../">← All snippets</a> · {html.escape(s['category'])}</div>
  <section class="snippet-header">
    <span class="pill">{html.escape(s['placement'])}</span>
    <h1>{html.escape(s['title'])}</h1>
    <p>{html.escape(s['summary'])}</p>
  </section>

  <div class="code-shell">
    <div class="code-bar">
      <span>snippets/{html.escape(s['slug'])}.html · <a href="{raw_github_url}" target="_blank" rel="noopener">View on GitHub</a></span>
      <button type="button" class="btn" data-copy-target="snippet-code">Copy Code</button>
    </div>
    <pre><code id="snippet-code">{escaped_code}</code></pre>
  </div>

  <div class="two-col">
    <div class="panel">
      <h2>How to add it in Webflow</h2>
      <ol>
        <li>Copy the code above with the <strong>Copy Code</strong> button.</li>
        <li>Open your project in <strong>Webflow Designer</strong>.</li>
        <li>Paste it into <strong>{html.escape(s['placement'])}</strong> (or via the <a href="{wcpe_url('steps-' + s['slug'])}" target="_blank" rel="noopener">WCPE Side Panel</a> for syntax highlighting and saved snippets).</li>
        <li>Publish your site to verify the live behavior.</li>
      </ol>
    </div>
    <div class="panel">
      <h2>Notes &amp; customization</h2>
      <ul>{notes_li}</ul>
    </div>
  </div>

  {cta_block(
      s["slug"],
      "Tired of editing code inside Webflow's small modal?",
      "Use WCPE - Webflow Code Paste Embed in Chrome Side Panel: syntax highlighting (CodeMirror), autosave, reusable snippet library, and instant native Embed paste."
  )}

  <section>
    <h2>More Webflow snippets</h2>
    <div class="related-grid">{related_cards}</div>
  </section>
</main>
{footer_html()}
<script src="../../assets/app.js"></script>
</body>
</html>
"""


def build_readme(snippets: list[dict], base_url: str) -> str:
    rows = []
    for s in snippets:
        rows.append(
            f"| [{s['title']}](./snippets/{s['slug']}.html) | {s['category']} | {s['placement']} | "
            f"[Open page]({base_url.rstrip('/')}/snippets/{s['slug']}/) |"
        )
    tool_lines = [f"- **[{name}]({url})** — {desc}" for name, url, desc in CURATED_TOOLS]

    return "\n".join([
        "# Webflow Snippets & Awesome Tools (2026)",
        "",
        "Curated collection of **copy-paste HTML, CSS, and JavaScript snippets** for Webflow sites, plus an up-to-date list of useful tools and extensions for Webflow builders.",
        "",
        f"🌐 **Live searchable library:** {base_url.rstrip('/')}/",
        "",
        "## Snippets Catalog",
        "",
        "| Snippet | Category | Placement | Live Page |",
        "| --- | --- | --- | --- |",
        *rows,
        "",
        "## Awesome Webflow Tools & Extensions",
        "",
        *tool_lines,
        "",
        "## Fast Editing Workflow",
        "",
        "Copy any snippet from [`snippets/`](./snippets/) or the live site, then paste it into a Webflow Code Embed element or Page/Site Custom Code. If you work with custom embeds often, [WCPE - Webflow Code Paste Embed](" + wcpe_url("github-readme") + ") keeps a CodeMirror syntax-highlighted editor and snippet library inside the Chrome Side Panel right beside Webflow Designer.",
        "",
        "## License",
        "",
        "MIT © TRVL5",
        "",
    ])


def build_sitemap(snippets: list[dict], base_url: str) -> str:
    today = dt.datetime.now(tz=dt.timezone.utc).strftime("%Y-%m-%d")
    urls = [f"{base_url.rstrip('/')}/"] + [
        f"{base_url.rstrip('/')}/snippets/{s['slug']}/" for s in snippets
    ]
    entries = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq></url>"
        for u in urls
    )
    return f"""\
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Webflow snippets site & README")
    parser.add_argument("--base-url", default="https://webflow-snippets.pages.dev")
    args = parser.parse_args()

    snippets = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    SNIPPETS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Генерируем исходники сниппетов в snippets/
    for s in snippets:
        (SNIPPETS_DIR / f"{s['slug']}.html").write_text(s["code"].rstrip() + "\n", encoding="utf-8")

    # Генерируем ассеты сайта
    (ASSETS_DIR / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (ASSETS_DIR / "app.js").write_text(APP_JS, encoding="utf-8")

    # Генерируем главную и отдельные SEO-страницы
    (SITE_DIR / "index.html").write_text(build_index(snippets, args.base_url), encoding="utf-8")
    for s in snippets:
        page_dir = SITE_DIR / "snippets" / s["slug"]
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(
            build_snippet_page(s, snippets, args.base_url), encoding="utf-8"
        )

    # Служебные SEO и security файлы для Cloudflare Pages
    (SITE_DIR / "sitemap.xml").write_text(build_sitemap(snippets, args.base_url), encoding="utf-8")
    (SITE_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {args.base_url.rstrip('/')}/sitemap.xml\n",
        encoding="utf-8",
    )
    (SITE_DIR / "_headers").write_text(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n",
        encoding="utf-8",
    )

    # Генерируем README.md
    (ROOT / "README.md").write_text(build_readme(snippets, args.base_url), encoding="utf-8")
    print(f"Built {len(snippets)} snippets -> {SITE_DIR} and {ROOT / 'README.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
