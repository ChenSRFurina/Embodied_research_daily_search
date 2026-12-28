#!/usr/bin/env python3
"""Build static daily embodied AI research portal and per-paper deep-read HTML pages."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DAYS_DIR = ROOT / "days"

SHARED_CSS = """
:root {
  --bg: #f6f7fb;
  --surface: #ffffff;
  --surface-2: #f0f3f9;
  --text: #111827;
  --text-muted: #4b5563;
  --border: #e5e7eb;
  --accent: #2563eb;
  --accent-soft: #eff6ff;
  --accent-border: #bfdbfe;
  --emerald: #047857;
  --emerald-soft: #ecfdf5;
  --amber: #b45309;
  --amber-soft: #fffbeb;
  --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  --shadow-hover: 0 10px 26px rgba(15, 23, 42, 0.10);
  --radius: 14px;
}

[data-theme="dark"] {
  --bg: #0b1020;
  --surface: #121a2f;
  --surface-2: #18233d;
  --text: #f3f4f6;
  --text-muted: #9ca3af;
  --border: #243252;
  --accent: #60a5fa;
  --accent-soft: rgba(59, 130, 246, 0.14);
  --accent-border: rgba(96, 165, 250, 0.35);
  --emerald: #34d399;
  --emerald-soft: rgba(16, 185, 129, 0.14);
  --amber: #fbbf24;
  --amber-soft: rgba(245, 158, 11, 0.14);
  --shadow: 0 2px 12px rgba(0, 0, 0, 0.35);
  --shadow-hover: 0 12px 28px rgba(0, 0, 0, 0.5);
}

* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }

.container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 24px 20px 64px;
}

.topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 24px;
}
.brand {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.brand h1 {
  margin: 0;
  font-size: 1.65rem;
  letter-spacing: -0.02em;
}
.brand p {
  margin: 0;
  font-size: 0.92rem;
  color: var(--text-muted);
}
.theme-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  padding: 8px 14px;
  border-radius: 999px;
  cursor: pointer;
  font-size: 0.88rem;
  font-weight: 500;
  box-shadow: var(--shadow);
}
.theme-btn:hover { border-color: var(--accent); }

.controls {
  display: flex;
  flex-direction: column;
  gap: 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 18px;
  box-shadow: var(--shadow);
  margin-bottom: 22px;
}
.control-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.control-label {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--text-muted);
  margin-right: 4px;
}
.pill {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.84rem;
  cursor: pointer;
  transition: all 0.15s ease;
}
.pill:hover { border-color: var(--accent); }
.pill.active {
  background: var(--accent);
  color: #ffffff;
  border-color: var(--accent);
  font-weight: 600;
}
.search-input {
  flex: 1;
  min-width: 220px;
  padding: 9px 14px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-size: 0.92rem;
  outline: none;
}
.search-input:focus { border-color: var(--accent); background: var(--surface); }

.day-section { margin-bottom: 34px; }
.day-header {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}
.day-title {
  font-size: 1.28rem;
  font-weight: 700;
  margin: 0;
}
.day-count {
  font-size: 0.85rem;
  color: var(--text-muted);
}
.day-summary {
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  border-radius: 12px;
  padding: 12px 16px;
  margin-bottom: 16px;
  font-size: 0.93rem;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
  gap: 16px;
}

.card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px;
  box-shadow: var(--shadow);
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}
.card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
  border-color: var(--accent-border);
}
.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}
.tag {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
}
.card-title-cn {
  margin: 0 0 4px;
  font-size: 1.06rem;
  font-weight: 700;
  line-height: 1.4;
}
.card-title-cn a { color: var(--text); }
.card-title-cn a:hover { color: var(--accent); text-decoration: none; }
.card-title-en {
  font-size: 0.82rem;
  color: var(--text-muted);
  margin: 0 0 10px;
  line-height: 1.4;
}
.badge-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 10px;
}
.badge-endorse {
  font-size: 0.8rem;
  padding: 5px 9px;
  border-radius: 8px;
  background: var(--amber-soft);
  color: var(--amber);
  font-weight: 500;
}
.badge-exp {
  font-size: 0.8rem;
  padding: 5px 9px;
  border-radius: 8px;
  background: var(--emerald-soft);
  color: var(--emerald);
  font-weight: 600;
}
.card-tldr {
  font-size: 0.9rem;
  color: var(--text);
  margin: 0 0 14px;
}
.card-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  font-size: 0.84rem;
}
.ext-links { display: flex; gap: 10px; flex-wrap: wrap; }
.read-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: var(--accent);
  color: #ffffff !important;
  padding: 6px 12px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.83rem;
}
.read-btn:hover { opacity: 0.92; text-decoration: none; }

/* Deep-read article page */
.article-wrap {
  max-width: 860px;
  margin: 0 auto;
  padding: 24px 20px 72px;
}
.back-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 12px;
}
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  font-size: 0.92rem;
}
.article-hero {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px 26px;
  box-shadow: var(--shadow);
  margin-bottom: 20px;
}
.article-hero h1 {
  margin: 10px 0 6px;
  font-size: 1.55rem;
  line-height: 1.35;
}
.article-hero .en-title {
  margin: 0 0 12px;
  color: var(--text-muted);
  font-size: 0.98rem;
}
.meta-list {
  display: grid;
  gap: 6px;
  font-size: 0.88rem;
  color: var(--text-muted);
  margin-bottom: 14px;
}
.meta-list strong { color: var(--text); }
.link-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}
.link-chip {
  display: inline-flex;
  align-items: center;
  padding: 7px 13px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-size: 0.85rem;
  font-weight: 600;
}
.link-chip:hover { border-color: var(--accent); color: var(--accent); text-decoration: none; }

.section-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 24px;
  box-shadow: var(--shadow);
  margin-bottom: 16px;
}
.section-card h2 {
  margin: 0 0 10px;
  font-size: 1.12rem;
  border-left: 4px solid var(--accent);
  padding-left: 10px;
}
.section-card p { margin: 0; }
.section-card ul {
  margin: 0;
  padding-left: 20px;
}
.section-card li { margin-bottom: 8px; }
.section-card li:last-child { margin-bottom: 0; }

/* Embedded paper figures & lightbox */
.figure-list {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
  margin-top: 16px;
}
.figure-card {
  margin: 0;
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  background: var(--surface-2);
}
.figure-stage {
  background: #ffffff;
  padding: 10px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: zoom-in;
}
.figure-stage img {
  display: block;
  max-width: 100%;
  max-height: 460px;
  width: auto;
  height: auto;
  object-fit: contain;
  border-radius: 4px;
}
.figure-caption {
  padding: 10px 14px;
  font-size: 0.84rem;
  color: var(--text-muted);
  border-top: 1px solid var(--border);
  line-height: 1.55;
}
.figure-caption strong { color: var(--text); }
.tag-fig {
  background: var(--emerald-soft);
  color: var(--emerald);
}
.lightbox {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: none;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 12px;
  padding: 24px;
  background: rgba(15, 23, 42, 0.88);
  cursor: zoom-out;
}
.lightbox.open { display: flex; }
.lightbox img {
  max-width: 94vw;
  max-height: 84vh;
  background: #ffffff;
  padding: 8px;
  border-radius: 10px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
}
.lightbox-cap {
  max-width: 900px;
  color: #f3f4f6;
  font-size: 0.9rem;
  text-align: center;
  line-height: 1.5;
}

.pager {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
  margin-top: 26px;
}
.pager a {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--text);
}
.pager a:hover { border-color: var(--accent); color: var(--accent); text-decoration: none; }

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-muted);
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
}

@media (max-width: 640px) {
  .grid { grid-template-columns: 1fr; }
  .article-hero, .section-card { padding: 18px; }
}
"""

THEME_JS = """
(function() {
  const saved = localStorage.getItem('embodied-theme');
  if (saved) document.documentElement.setAttribute('data-theme', saved);
  else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    document.documentElement.setAttribute('data-theme', 'dark');
  }
  window.toggleTheme = function() {
    const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', cur);
    localStorage.setItem('embodied-theme', cur);
  };
})();
"""


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_figures(figures: list[dict] | None) -> str:
    if not figures:
        return ""
    blocks = []
    for fig in figures:
        src = fig.get("src", "").strip()
        if not src:
            continue
        href = src if src.startswith(("http://", "https://", "/")) else f"../../{src.lstrip('./')}"
        cap = fig.get("caption", "").strip()
        alt = fig.get("alt", cap or "Paper figure")
        cap_html = f'<figcaption class="figure-caption"><strong>图注：</strong>{esc(cap)}</figcaption>' if cap else ""
        blocks.append(f"""
        <figure class="figure-card">
          <div class="figure-stage" onclick="openLightbox('{esc(href)}', '{esc(cap)}')" title="点击放大查看">
            <img src="{esc(href)}" alt="{esc(alt)}" loading="lazy" />
          </div>
          {cap_html}
        </figure>""")
    if not blocks:
        return ""
    return f'<div class="figure-list">{"".join(blocks)}</div>'


def render_deep_read(day_data: dict, paper: dict, prev_p: dict | None, next_p: dict | None) -> str:
    date = day_data["date"]
    dr = paper["deep_read"]
    figs = dr.get("figures") or {}
    mot_figs_html = render_figures(figs.get("motivation"))
    method_figs_html = render_figures(figs.get("method"))
    exp_figs_html = render_figures(figs.get("experiments"))
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in paper.get("tags", []))
    links = paper.get("links", {})
    link_labels = [
        ("arxiv", "📄 arXiv 原文"),
        ("project", "🌐 项目主页"),
        ("code", "💻 开源代码"),
        ("dataset", "📦 数据集"),
    ]
    seen_urls = set()
    link_chips = []
    for key, label in link_labels:
        url = links.get(key)
        if url and url not in seen_urls:
            seen_urls.add(url)
            link_chips.append(f'<a class="link-chip" href="{esc(url)}" target="_blank" rel="noopener">{label}</a>')

    method_items = "".join(f"<li>{esc(x)}</li>" for x in dr.get("method", []))
    exp_items = "".join(f"<li>{esc(x)}</li>" for x in dr.get("experiments", []))
    takeaway_items = "".join(f"<li>{esc(x)}</li>" for x in dr.get("limitations_and_takeaways", []))

    prev_html = (
        f'<a href="{esc(prev_p["slug"])}.html">← 上一篇：{esc(prev_p["short_title"])}</a>'
        if prev_p
        else "<span></span>"
    )
    next_html = (
        f'<a href="{esc(next_p["slug"])}.html">下一篇：{esc(next_p["short_title"])} →</a>'
        if next_p
        else "<span></span>"
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(paper["short_title"])} | 具身智能每日精读 ({esc(date)})</title>
  <style>{SHARED_CSS}</style>
  <script>{THEME_JS}</script>
</head>
<body>
  <div class="article-wrap">
    <div class="back-bar">
      <a class="back-link" href="../../index.html?date={esc(date)}">← 返回 {esc(date)} 每日列表</a>
      <button class="theme-btn" onclick="toggleTheme()">🌓 切换主题</button>
    </div>

    <header class="article-hero">
      <div class="card-meta">{tags_html}</div>
      <h1>{esc(paper["short_title"])}</h1>
      <p class="en-title">{esc(paper["title"])}</p>
      <div class="meta-list">
        <div><strong>arXiv / ID：</strong>{esc(paper["id"])}（发布时间：{esc(paper.get("published", date))}）</div>
        <div><strong>作者：</strong>{esc(paper["authors"])}</div>
        <div><strong>机构：</strong>{esc(" · ".join(paper.get("institutions", [])))}</div>
      </div>
      <div class="badge-row">
        <div class="badge-endorse">🏛 背书：{esc(paper["endorsement"])}</div>
        <div class="badge-exp">🧪 实验亮点：{esc(paper["experiment_badge"])}</div>
      </div>
      <div class="link-bar">{"".join(link_chips)}</div>
    </header>

    <section class="section-card">
      <h2>一句话总结（TL;DR）</h2>
      <p>{esc(paper["tldr"])}</p>
    </section>

    <section class="section-card">
      <h2>1. 核心问题与动机</h2>
      <p>{esc(dr["motivation"])}</p>
      {mot_figs_html}
    </section>

    <section class="section-card">
      <h2>2. 方法架构与关键创新</h2>
      <ul>{method_items}</ul>
      {method_figs_html}
    </section>

    <section class="section-card">
      <h2>3. 实验设置与核心定量结果</h2>
      <ul>{exp_items}</ul>
      {exp_figs_html}
    </section>

    <section class="section-card">
      <h2>4. 开源代码与复现要点</h2>
      <p>{esc(dr["reproducibility"])}</p>
    </section>

    <section class="section-card">
      <h2>5. 局限性与研究启发</h2>
      <ul>{takeaway_items}</ul>
    </section>

    <nav class="pager">
      {prev_html}
      {next_html}
    </nav>
  </div>
  <div id="lightbox" class="lightbox" onclick="closeLightbox()">
    <img id="lightbox-img" src="" alt="Enlarged figure" />
    <div id="lightbox-cap" class="lightbox-cap"></div>
  </div>
  <script>
    function openLightbox(src, cap) {{
      const lb = document.getElementById('lightbox');
      document.getElementById('lightbox-img').src = src;
      document.getElementById('lightbox-cap').textContent = cap || '';
      lb.classList.add('open');
    }}
    function closeLightbox() {{
      document.getElementById('lightbox').classList.remove('open');
    }}
    document.addEventListener('keydown', e => {{ if (e.key === 'Escape') closeLightbox(); }});
  </script>
</body>
</html>
"""


def render_index(days: list[dict]) -> str:
    all_tags = ["具身智能", "机械臂操作", "灵巧手", "Agent/Harness", "VLA/WAM/JEPA"]
    latest_date = days[0]["date"] if days else ""
    total_papers = sum(len(d.get("papers", [])) for d in days)

    date_pills = [
        f'<button class="pill{" active" if i == 0 else ""}" data-date="{esc(d["date"])}">{esc(d["date"])} ({len(d.get("papers", []))})</button>'
        for i, d in enumerate(days)
    ]
    date_pills.append('<button class="pill" data-date="ALL">全部日期</button>')

    tag_pills = ['<button class="pill active" data-tag="ALL">全部方向</button>'] + [
        f'<button class="pill" data-tag="{esc(t)}">{esc(t)}</button>' for t in all_tags
    ]

    sections_html = []
    for d in days:
        date = d["date"]
        papers = d.get("papers", [])
        cards_html = []
        for p in papers:
            detail_href = f"days/{date}/{p['slug']}.html"
            tags_str = "|".join(p.get("tags", []))
            search_blob = " ".join([
                p["title"],
                p["short_title"],
                p["authors"],
                " ".join(p.get("institutions", [])),
                p["tldr"],
                p["endorsement"],
                p["experiment_badge"],
                " ".join(p.get("tags", [])),
            ]).lower()
            tags_badges = "".join(f'<span class="tag">{esc(t)}</span>' for t in p.get("tags", []))
            figs_dict = p.get("deep_read", {}).get("figures") or {}
            fig_cnt = sum(len(v) for v in figs_dict.values() if isinstance(v, list))
            if fig_cnt > 0:
                tags_badges += f'<span class="tag tag-fig">🖼 {fig_cnt} 图</span>'
            links = p.get("links", {})
            ext_parts = []
            if links.get("arxiv"):
                ext_parts.append(f'<a href="{esc(links["arxiv"])}" target="_blank" rel="noopener">arXiv</a>')
            if links.get("code") and links.get("code") != links.get("arxiv"):
                ext_parts.append(f'<a href="{esc(links["code"])}" target="_blank" rel="noopener">Code/Project</a>')

            cards_html.append(f"""
      <article class="card" data-tags="{esc(tags_str)}" data-search="{esc(search_blob)}">
        <div>
          <div class="card-meta">{tags_badges}</div>
          <h3 class="card-title-cn"><a href="{esc(detail_href)}">{esc(p["short_title"])}</a></h3>
          <p class="card-title-en">{esc(p["title"])}</p>
          <div class="badge-row">
            <div class="badge-endorse">🏛 {esc(p["endorsement"])}</div>
            <div class="badge-exp">🧪 {esc(p["experiment_badge"])}</div>
          </div>
          <p class="card-tldr">{esc(p["tldr"])}</p>
        </div>
        <div class="card-footer">
          <div class="ext-links">{"".join(ext_parts)}</div>
          <a class="read-btn" href="{esc(detail_href)}">进入精读 →</a>
        </div>
      </article>""")

        sections_html.append(f"""
    <section class="day-section" data-section-date="{esc(date)}">
      <div class="day-header">
        <h2 class="day-title">📅 {esc(date)} 精选论文与项目</h2>
        <span class="day-count">共 {len(papers)} 篇</span>
      </div>
      <div class="day-summary"><strong>今日导读：</strong>{esc(d.get("daily_summary", ""))}</div>
      <div class="grid">{"".join(cards_html)}</div>
    </section>""")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>具身智能每日精选 | Embodied AI Daily Research</title>
  <style>{SHARED_CSS}</style>
  <script>{THEME_JS}</script>
</head>
<body>
  <div class="container">
    <header class="topbar">
      <div class="brand">
        <h1>🤖 具身智能每日精选 · Embodied AI Daily</h1>
        <p>每日追踪有实验支撑、有强背书的具身智能 / 机械臂操作 / 灵巧手 / Embodied Agent &amp; Harness / VLA·WAM·JEPA 前沿论文与项目（已收录 {len(days)} 天 · {total_papers} 篇）</p>
      </div>
      <button class="theme-btn" onclick="toggleTheme()">🌓 切换主题</button>
    </header>

    <section class="controls">
      <div class="control-row" id="date-bar">
        <span class="control-label">日期：</span>
        {"".join(date_pills)}
      </div>
      <div class="control-row" id="tag-bar">
        <span class="control-label">方向：</span>
        {"".join(tag_pills)}
      </div>
      <div class="control-row">
        <input id="search-input" class="search-input" type="search" placeholder="搜索论文标题、机构、关键词（如 VLA、JEPA、灵巧手、Harness、π0.5）..." />
      </div>
    </section>

    <main id="content">
      {"".join(sections_html)}
    </main>
    <div id="empty-state" class="empty-state" style="display:none;">当前筛选条件下暂无匹配论文，请切换日期或清空关键词。</div>
  </div>

  <script>
    (function() {{
      const params = new URLSearchParams(window.location.search);
      let activeDate = params.get('date') || '{esc(latest_date)}';
      let activeTag = 'ALL';
      let query = '';

      const dateBtns = Array.from(document.querySelectorAll('#date-bar .pill'));
      const tagBtns = Array.from(document.querySelectorAll('#tag-bar .pill'));
      const searchInput = document.getElementById('search-input');
      const sections = Array.from(document.querySelectorAll('.day-section'));
      const emptyEl = document.getElementById('empty-state');

      if (!dateBtns.some(b => b.dataset.date === activeDate)) {{
        activeDate = '{esc(latest_date)}';
      }}

      function applyFilters() {{
        dateBtns.forEach(b => b.classList.toggle('active', b.dataset.date === activeDate));
        tagBtns.forEach(b => b.classList.toggle('active', b.dataset.tag === activeTag));

        let visibleTotal = 0;
        sections.forEach(sec => {{
          const matchDate = (activeDate === 'ALL' || sec.dataset.sectionDate === activeDate);
          if (!matchDate) {{
            sec.style.display = 'none';
            return;
          }}
          let secVisible = 0;
          sec.querySelectorAll('.card').forEach(card => {{
            const tags = (card.dataset.tags || '').split('|');
            const blob = card.dataset.search || '';
            const okTag = (activeTag === 'ALL' || tags.includes(activeTag));
            const okQ = (!query || blob.includes(query));
            const show = okTag && okQ;
            card.style.display = show ? 'flex' : 'none';
            if (show) secVisible++;
          }});
          sec.style.display = secVisible > 0 ? 'block' : 'none';
          visibleTotal += secVisible;
        }});
        emptyEl.style.display = visibleTotal === 0 ? 'block' : 'none';
      }}

      dateBtns.forEach(btn => btn.addEventListener('click', () => {{
        activeDate = btn.dataset.date;
        applyFilters();
      }}));
      tagBtns.forEach(btn => btn.addEventListener('click', () => {{
        activeTag = btn.dataset.tag;
        applyFilters();
      }}));
      searchInput.addEventListener('input', e => {{
        query = e.target.value.trim().toLowerCase();
        applyFilters();
      }});

      applyFilters();
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DAYS_DIR.mkdir(parents=True, exist_ok=True)

    day_files = sorted(
        [p for p in DATA_DIR.glob("*.json") if p.name != "index.json"],
        reverse=True,
    )
    days = []
    seen_ids = []

    for f in day_files:
        data = json.loads(f.read_text(encoding="utf-8"))
        days.append(data)
        day_dir = DAYS_DIR / data["date"]
        day_dir.mkdir(parents=True, exist_ok=True)
        papers = data.get("papers", [])
        for idx, p in enumerate(papers):
            seen_ids.append({
                "id": p["id"],
                "slug": p["slug"],
                "title": p["title"],
                "date": data["date"],
            })
            prev_p = papers[idx - 1] if idx > 0 else None
            next_p = papers[idx + 1] if idx + 1 < len(papers) else None
            out_path = day_dir / f"{p['slug']}.html"
            out_path.write_text(render_deep_read(data, p, prev_p, next_p), encoding="utf-8")

    (ROOT / "index.html").write_text(render_index(days), encoding="utf-8")
    (DATA_DIR / "index.json").write_text(
        json.dumps({"days": [d["date"] for d in days], "papers": seen_ids}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Built site: {len(days)} day(s), {len(seen_ids)} paper(s).")


if __name__ == "__main__":
    main()
