#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained HTML review page for response-letter-r1.md
matching the exact visual shell, typography, and collapsible #review-toc sidebar
of manuscript-cn-r1-review.html."""

from __future__ import annotations

import html
import re
from pathlib import Path

REV = Path(__file__).resolve().parent
IN_MD = REV / "response-letter-r1.md"
OUT_HTML = REV / "response-letter-r1.html"


def inline_fmt(s: str) -> str:
    # Escape HTML first
    s = html.escape(s, quote=False)
    # Handle inline code first so contents are protected
    code_spans: list[str] = []

    def _save_code(m: re.Match[str]) -> str:
        code_spans.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{len(code_spans)-1}\x00"

    s = re.sub(r"`([^`]+)`", _save_code, s)

    # Simple TeX inline math replacements
    def _math(m: re.Match[str]) -> str:
        expr = m.group(1)
        expr = expr.replace(r"\alpha", "&alpha;").replace(r"\ge", "&ge;").replace(r"\le", "&le;")
        expr = expr.replace(r"\Delta", "&Delta;").replace(r"\times", "&times;")
        return f"<span class=\"math\">{expr}</span>"

    s = re.sub(r"\$([^$]+)\$", _math, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for idx, tag in enumerate(code_spans):
        s = s.replace(f"\x00CODE{idx}\x00", tag)
    return s


def md_to_html(md_text: str) -> tuple[str, list[tuple[str, str, str]]]:
    lines = md_text.splitlines()
    out: list[str] = []
    toc: list[tuple[str, str, str]] = []  # (level, id, label)

    i = 0
    h2_idx = 0
    h3_idx = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        if line.startswith("# "):
            i += 1
            continue

        if line.strip() == "---":
            out.append("<hr />")
            i += 1
            continue

        if line.startswith("## "):
            h2_idx += 1
            title = line[3:].strip()
            hid = f"sec-{h2_idx}"
            toc.append(("main", hid, title))
            out.append(f'<h2 id="{hid}">{inline_fmt(title)}</h2>')
            i += 1
            continue

        if line.startswith("### "):
            h3_idx += 1
            title = line[4:].strip()
            hid = f"sub-{h3_idx}"
            toc.append(("sub", hid, title))
            out.append(f'<h3 id="{hid}">{inline_fmt(title)}</h3>')
            i += 1
            continue

        if line.startswith("> "):
            q_lines = []
            while i < len(lines) and lines[i].startswith("> "):
                q_lines.append(lines[i][2:].strip())
                i += 1
            out.append("<blockquote><p>" + " ".join(inline_fmt(x) for x in q_lines) + "</p></blockquote>")
            continue

        # Pipe table
        if line.startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("|---"):
            headers = [c.strip() for c in line.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            widths = ["24%", "58%", "18%"] if len(headers) == 3 else [""] * len(headers)
            ths = "".join(
                f'<th style="width:{w}">{inline_fmt(h)}</th>' if w else f"<th>{inline_fmt(h)}</th>"
                for h, w in zip(headers, widths)
            )
            trs = "".join(
                "<tr>" + "".join(f"<td>{inline_fmt(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f"<table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>")
            continue

        # Unordered list
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline_fmt(lines[i][2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                txt = re.sub(r"^\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li>{inline_fmt(txt)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Paragraph
        p_lines = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not (
            lines[i].startswith(("#", ">", "|", "- ", "---")) or re.match(r"^\d+\.\s+", lines[i])
        ):
            p_lines.append(lines[i].strip())
            i += 1
        out.append("<p>" + "<br />".join(inline_fmt(x) for x in p_lines) + "</p>")

    return "\n".join(out), toc


def main():
    md_text = IN_MD.read_text(encoding="utf-8")
    body_html, toc = md_to_html(md_text)

    toc_items = "\n".join(
        f'      <li class="toc-{lvl}"><a href="#{hid}">{html.escape(lbl)}</a></li>'
        for lvl, hid, lbl in toc
    )

    page = f"""<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="en" xml:lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes" />
  <title>Response Letter · CHI 2027 Paper #7561 (R1 定稿版)</title>
<style>
:root{{color-scheme:light;--ink:#24313d;--muted:#536574;--line:#dce3e7;--accent:#176253}}
*{{box-sizing:border-box}}html{{background:#f0f3f5}}body{{max-width:1060px;margin:36px auto 80px;padding:48px 76px 64px;background:white;color:var(--ink);font:16.5px/1.8 Georgia,"Noto Serif CJK SC","PingFang SC",serif;box-shadow:0 10px 40px #152b3b0d}}
.edition{{font:13px/1.5 system-ui,sans-serif;letter-spacing:.04em;color:var(--muted);border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:26px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
.r1-banner{{background:#f3f8f6;border:1px solid #cce2db;border-left:4px solid var(--accent);border-radius:8px;padding:14px 18px;margin:0 0 28px;font:14px/1.7 system-ui,sans-serif;color:#27443d}}
.r1-banner strong{{color:#134c40}}
h1{{font-size:28px;line-height:1.35;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:22px;line-height:1.45;margin:40px 0 16px;padding-top:14px;border-top:1px solid var(--line)}}
h3{{font-size:18px;line-height:1.5;margin:26px 0 12px;color:var(--accent)}}
p{{margin:0 0 15px}}
ul,ol{{margin:0 0 18px;padding-left:24px}}
li{{margin:0 0 9px}}
hr{{border:0;border-top:1px solid var(--line);margin:28px 0}}
blockquote{{margin:20px 0 14px;padding:12px 18px;background:#f7f9fb;border-left:4px solid #344a87;border-radius:0 8px 8px 0;color:#2c3a4f;font-size:15.5px}}
blockquote p:last-child{{margin-bottom:0}}
a{{color:#176d70;text-decoration-thickness:1px;text-underline-offset:3px}}
strong{{color:#173c36}}
table{{width:100%;border-collapse:collapse;margin:20px 0;font:13.5px/1.6 system-ui,sans-serif;table-layout:fixed}}
th,td{{padding:9px 11px;border:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
th{{background:#eef4f2;text-align:left;font-weight:700;color:#1b3e37}}
tbody tr:nth-child(even){{background:#fafcfc}}
code{{font:85%/1.55 ui-monospace,SFMono-Regular,Menlo,monospace;background:#f2f4f6;padding:1px 5px;border-radius:3px}}
.math{{font-style:italic;font-family:Georgia,serif}}
@media screen{{body{{width:calc(100% - 40px);max-width:1060px;margin-left:auto;margin-right:auto;padding-left:36px;padding-right:36px}}}}
#review-toc{{position:fixed;left:16px;top:24px;bottom:24px;width:248px;z-index:1000;display:flex;flex-direction:column;background:#fff;border:1px solid #d9e0f2;border-radius:12px;box-shadow:0 4px 20px #1b29440d;font:14px/1.6 system-ui,sans-serif;color:#293346}}
#review-toc nav{{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:8px 10px 16px;scrollbar-width:none}}
#review-toc nav::-webkit-scrollbar{{width:0;height:0}}
.review-toc-title{{padding:15px 18px 12px;border-bottom:1px solid #edf0f5;font-weight:700;color:#344a87;display:flex;align-items:center;justify-content:space-between;gap:8px}}
#review-toc ol{{list-style:none;margin:0;padding:0}}
#review-toc a{{display:block;padding:6px 10px;border-radius:6px;color:#465069;text-decoration:none;overflow-wrap:anywhere}}
#review-toc .toc-sub a{{padding-left:22px;font-size:12.8px;color:#697386}}
#review-toc .toc-main a{{font-weight:600;margin-top:3px}}
#review-toc a:hover,#review-toc a:focus-visible{{background:#f1f4fb;outline:2px solid #a9b9e2;outline-offset:-2px}}
#review-toc a[aria-current="location"]{{background:#e9efff;color:#294b98}}
#review-toc-toggle{{font:inherit;font-size:12px;color:#465069;background:#f1f4fb;border:1px solid #d9e0f2;border-radius:6px;padding:4px 8px;cursor:pointer;white-space:nowrap}}
h2,h3{{scroll-margin-top:24px}}
@media screen and (max-width:900px){{#review-toc{{width:196px;left:12px;top:12px;bottom:12px}}}}
@media screen and (max-width:600px){{#review-toc{{width:132px;left:8px;font-size:12px}}body{{width:calc(100% - 16px);padding:20px 14px;font-size:15px}}}}
@media(prefers-reduced-motion:no-preference){{html{{scroll-behavior:smooth}}}}
@media print{{#review-toc{{display:none!important}}body{{width:auto;margin:0;padding:0;box-shadow:none;max-width:none;font-size:10.5pt}}}}
body.review-toc-collapsed #review-toc{{width:auto;bottom:auto}}
body.review-toc-collapsed #review-toc nav,body.review-toc-collapsed .review-toc-title-text{{display:none}}
body.review-toc-collapsed #review-toc .review-toc-title{{padding:8px;border:0}}
body.review-toc-collapsed{{padding-top:72px}}
</style>
</head>
<body>
<div class="edition">
  <span>Response Letter · CHI 2027 Round-1 Major Revision 定稿版</span>
  <span>Submission #7561 · <a href="manuscript-cn-r1-review.html">切换至论文中文全文审阅稿 ↗</a></span>
</div>

<div class="r1-banner">
  <strong>审阅说明：</strong> 本页与交稿版 <code>response-letter-r1.md</code> 完全一致，已同步对齐 <code>workflow-v1-m4-revised</code> 最新统计（M4 接近持平 <code>3.11 vs. 2.96</code>；<code>M11_ext</code> <code>+5.25</code>）、两层审计 Skill 与 3 张去品牌化文档架构示例（Figs. 6–8）。
</div>

<h1>CHI 2027 Paper #7561 — Point-by-Point Response Letter (Round-1 Major Revision)</h1>

{body_html}

<aside id="review-toc" aria-label="Response Letter 目录">
  <div class="review-toc-title">
    <span class="review-toc-title-text">回复信导航</span>
    <button id="review-toc-toggle" type="button" aria-expanded="false" aria-controls="review-toc-nav">收起目录</button>
  </div>
  <nav id="review-toc-nav">
    <ol>
{toc_items}
    </ol>
  </nav>
</aside>

<script>
(function() {{
  const body = document.body;
  const btn = document.getElementById('review-toc-toggle');
  const links = Array.from(document.querySelectorAll('#review-toc a'));
  const targets = links.map(a => document.querySelector(a.getAttribute('href'))).filter(Boolean);

  function setCollapsed(c) {{
    body.classList.toggle('review-toc-collapsed', c);
    btn.textContent = c ? '展开目录' : '收起目录';
    btn.setAttribute('aria-expanded', String(!c));
  }}
  btn.addEventListener('click', () => setCollapsed(!body.classList.contains('review-toc-collapsed')));
  if (window.innerWidth < 1180) setCollapsed(true);

  const observer = new IntersectionObserver((entries) => {{
    for (const e of entries) {{
      if (e.isIntersecting) {{
        links.forEach(a => a.removeAttribute('aria-current'));
        const active = links.find(a => a.getAttribute('href') === '#' + e.target.id);
        if (active) active.setAttribute('aria-current', 'location');
      }}
    }}
  }}, {{ rootMargin: '-15% 0px -75% 0px', threshold: 0 }});
  targets.forEach(t => observer.observe(t));
}})();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
