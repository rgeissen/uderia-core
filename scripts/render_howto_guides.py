#!/usr/bin/env python3
"""Render the how-to guides (docs/guides/howto/*.md) into the served walkthrough site.

The guides are written once, in markdown, and served by every deployment at
``/static/howto/`` — an index grouped by track, and one page per guide with an
"On this page" contents, its diagrams drawn (mermaid), copyable commands, tickable
checklists (kept in the browser) and previous/next navigation. The pages follow the
application's theme (``tda-theme`` in localStorage: ``light`` or a dark theme) and
offer their own toggle.

Usage:
    python scripts/render_howto_guides.py            # render the site
    python scripts/render_howto_guides.py --check    # exit 1 if any page is stale

Link policy (shared with ``scripts/render_trust_docs.py``):
  * another guide or the guide index    → its page in this site
  * a doc rendered in the trust bundle   → ``../trust/<page>.html``
  * a repo file the public core carries  → its page in the public repository
  * anything else                        → unlinked, shown as code

Requires the ``markdown`` and ``pymdown-extensions`` packages (docs tooling only, not
runtime dependencies): ``pip install markdown pymdown-extensions``. SuperFences renders a
fenced block nested in a list item — the guides put commands inside numbered steps.
"""
from __future__ import annotations

import argparse
import glob
import html as html_mod
import json
import os
import re
import sys

try:
    import markdown  # type: ignore
    import pymdownx.superfences  # type: ignore  # noqa: F401
except ImportError:  # pragma: no cover
    sys.exit("This docs tool needs: pip install markdown pymdown-extensions")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_trust_docs as T  # noqa: E402  (shared link/anchor helpers)

ROOT = T.ROOT
SRC_DIR = os.path.join(ROOT, "docs", "guides", "howto")
SRC_REL = "docs/guides/howto"
OUT_DIR = os.path.join(ROOT, "static", "howto")
CSS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "howto_shell.css")
MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"

REQUIRED_SECTIONS = ("## Before you start", "## Check it worked", "## If something goes wrong",
                     "## What you just used", "## Next")


# ── reading the sources ─────────────────────────────────────────────────────

def guide_files() -> list[str]:
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(SRC_DIR, "[0-9][0-9]-*.md")))


def page_name(md_name: str) -> str:
    return md_name[:-3] + ".html"


def _plain(md: str) -> str:
    """Markdown inline → plain text (links keep their label, emphasis is dropped)."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = re.sub(r"[*`]", "", s)
    s = re.sub(r"(?<![\w])_|_(?![\w])", "", s)   # emphasis underscores, not fitness_db's
    return re.sub(r"\s+", " ", s).strip()


def read_guide(md_name: str) -> dict:
    text = open(os.path.join(SRC_DIR, md_name), encoding="utf-8").read()
    lines = text.splitlines()
    m = re.match(r"^# (\d\d) · (.+)$", lines[0])
    if not m:
        raise ValueError(f"{md_name}: the first line must read '# NN · Title'")
    meta_line = next((l for l in lines[1:6] if l.startswith("> ")), "")
    track = re.search(r"\*\*(Track \d+ — [^*]+)\*\*", meta_line)
    minutes = re.search(r"about (\d+) minutes", meta_line)
    # the first outcome bullet under "By the end of this guide you will have:"
    outcome = ""
    if "By the end of this guide you will have:" in text:
        after = text.split("By the end of this guide you will have:", 1)[1]
        b = re.search(r"^- (.+?)(?=\n- |\n\n|\Z)", after, re.M | re.S)
        if b:
            outcome = _plain(b.group(1)).rstrip(".;,")
            if len(outcome) > 150:
                outcome = outcome[:150].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"
    return {
        "md": md_name, "html": page_name(md_name), "num": m.group(1), "title": m.group(2).strip(),
        "track": track.group(1).strip() if track else "", "minutes": minutes.group(1) if minutes else "",
        "outcome": outcome, "text": text,
    }


def read_index() -> list[dict]:
    """The tracks and their guides, in the order docs/guides/howto/README.md lists them."""
    text = open(os.path.join(SRC_DIR, "README.md"), encoding="utf-8").read()
    tracks, current = [], None
    for line in text.splitlines():
        h = re.match(r"^## (Track \d+ — .+)$", line)
        if h:
            current = {"name": h.group(1).strip(), "guides": []}
            tracks.append(current)
            continue
        if line.startswith("## "):
            current = None
            continue
        r = re.match(r"^\| (\d\d) \| \[[^\]]+\]\(([^)]+\.md)\)", line)
        if current is not None and r:
            current["guides"].append(r.group(2))
    return tracks


def intro_paragraph() -> str:
    text = open(os.path.join(SRC_DIR, "README.md"), encoding="utf-8").read()
    para = text.split("\n\n")[1] if "\n\n" in text else ""
    return _plain(re.sub(r"\s+", " ", para))


# ── rendering ───────────────────────────────────────────────────────────────

def rewrite_links(body: str, src_rel: str, public: frozenset, guides: set) -> str:
    def _sub(m):
        href = m.group(1)
        if href.startswith(("#", "http://", "https://", "mailto:")):
            return m.group(0)
        base, frag = (href.split("#", 1) + [""])[:2] if "#" in href else (href, "")
        frag = f"#{frag}" if frag else ""
        name = os.path.basename(base)
        target = os.path.normpath(os.path.join(os.path.dirname(src_rel), base)).replace(os.sep, "/")
        if target == f"{SRC_REL}/README.md":
            return f'href="index.html{frag}"'
        if os.path.dirname(target) == SRC_REL and name in guides:
            return f'href="{page_name(name)}{frag}"'
        if name in T.SIBLING_MAP:
            return f'href="../trust/{T.SIBLING_MAP[name]}{frag}"'
        url = T.public_url(src_rel, base, public)
        if url:
            return f'href="{url}{frag}" target="_blank" rel="noopener"'
        return 'data-unlinked="' + html_mod.escape(href, quote=True) + '"'

    out = re.sub(r'href="([^"]+)"', _sub, body)
    return re.sub(r'<a data-unlinked="[^"]*"[^>]*>(.*?)</a>', r"<code>\1</code>", out, flags=re.S)


def _mermaid_fence(source, language, css_class, options, md, **kwargs):
    return f'<pre class="mermaid">{html_mod.escape(source)}</pre>'


MD_EXTENSIONS = ["tables", "sane_lists", "md_in_html", "pymdownx.highlight", "pymdownx.superfences"]
MD_CONFIG = {"pymdownx.highlight": {"use_pygments": False},   # same bytes with or without Pygments
             "pymdownx.superfences": {
    "custom_fences": [{"name": "mermaid", "class": "mermaid", "format": _mermaid_fence}]}}


def checklists(body: str, page_id: str) -> str:
    n = [0]

    def _sub(m):
        n[0] += 1
        done = m.group(1).lower() == "x"
        return (f'<li class="task"><label><input type="checkbox" data-task="{page_id}:{n[0]}"'
                f'{" checked" if done else ""}> <span>')
    body = re.sub(r"<li>\[([ xX])\] ", _sub, body)
    # close the <span> each task opened, at the end of its list item
    return re.sub(r'(<li class="task"><label>.*?<span>)(.*?)</li>',
                  lambda m: f"{m.group(1)}{m.group(2)}</span></label></li>", body, flags=re.S)


def render_markdown(md_text: str, src_rel: str, public: frozenset, guides: set, page_id: str):
    md_text = re.sub(r"^# .*?\n", "", md_text, count=1)          # the hero carries the title
    md_text = re.sub(r"^> \*\*Track .*?\n", "", md_text, count=1, flags=re.M)  # …and the track line
    body = markdown.markdown(md_text, extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG,
                             output_format="html5")
    body = rewrite_links(body, src_rel, public, guides)
    body, toc = T.add_heading_ids(body)
    body = T.resolve_fragment_links(body)
    body = T.wrap_tables(body)
    body = checklists(body, page_id)
    body = body.replace("<strong>Checkpoint.</strong>", '<strong class="checkpoint">Checkpoint</strong>')
    return body, toc


SCRIPT = """
<script>
(function(){
  var KEY='tda-theme', root=document.documentElement;
  function apply(t){root.setAttribute('data-theme', t==='light'?'light':'dark');}
  var saved=null; try{saved=localStorage.getItem(KEY);}catch(e){}
  apply(saved || (window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light':'dark'));
  window.__howtoToggle=function(){
    var next=root.getAttribute('data-theme')==='light'?'modern':'light';
    try{localStorage.setItem(KEY,next);}catch(e){} apply(next); drawDiagrams(true);
  };
  function drawDiagrams(redraw){
    if(!window.mermaid) return;
    var light=root.getAttribute('data-theme')==='light';
    document.querySelectorAll('pre.mermaid').forEach(function(el){
      if(!el.dataset.src) el.dataset.src=el.textContent;
      if(redraw){el.removeAttribute('data-processed'); el.innerHTML=''; el.textContent=el.dataset.src;}
    });
    mermaid.initialize({startOnLoad:false, theme: light?'neutral':'dark', securityLevel:'strict', flowchart:{useMaxWidth:false}});
    mermaid.run({querySelector:'pre.mermaid'}).catch(function(){});
  }
  document.addEventListener('DOMContentLoaded', function(){
    document.querySelectorAll('article pre:not(.mermaid)').forEach(function(pre){
      var b=document.createElement('button'); b.type='button'; b.className='copy'; b.textContent='Copy';
      b.addEventListener('click', function(){
        var code=pre.querySelector('code'); var t=(code||pre).innerText;
        (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){
          b.textContent='Copied'; setTimeout(function(){b.textContent='Copy';},1400);
        }).catch(function(){b.textContent='Select and copy';});
      });
      pre.appendChild(b);
    });
    document.querySelectorAll('input[data-task]').forEach(function(cb){
      var k='howto-task:'+cb.dataset.task;
      try{ if(localStorage.getItem(k)==='1') cb.checked=true; }catch(e){}
      cb.addEventListener('change', function(){ try{ localStorage.setItem(k, cb.checked?'1':'0'); }catch(e){} });
    });
    var q=document.getElementById('howto-search');
    if(q){ q.addEventListener('input', function(){
      var v=q.value.trim().toLowerCase(); var any=false;
      document.querySelectorAll('.card').forEach(function(c){
        var hit=!v || c.dataset.search.indexOf(v)!==-1; c.hidden=!hit; any=any||hit; });
      document.querySelectorAll('.track').forEach(function(s){
        s.hidden=!s.querySelector('.card:not([hidden])'); });
      document.getElementById('howto-empty').hidden=any;
    }); }
    drawDiagrams(false);
  });
})();
</script>"""

SUN = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" '
       'aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4'
       'M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>')


def page_shell(title: str, crumb: str, css: str, inner: str, mermaid: bool) -> str:
    mer = f'\n<script src="{MERMAID_CDN}" defer></script>' if mermaid else ""
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{css}</style>{mer}{SCRIPT}

<div class="topbar"><div class="topbar-in">
  <a class="brand" href="index.html">How-to guides</a>
  {crumb}
  <span class="spacer"></span>
  <button type="button" class="themebtn" onclick="__howtoToggle()" title="Switch light / dark">{SUN}</button>
  <a class="back" href="/">Open the Uderia platform</a>
</div></div>
{inner}
</html>
"""


def render_guide(g: dict, order: list[dict], css: str, public: frozenset, guides: set) -> str:
    src_rel = f"{SRC_REL}/{g['md']}"
    body, toc = render_markdown(g["text"], src_rel, public, guides, g["num"])
    i = next(k for k, x in enumerate(order) if x["md"] == g["md"])
    prev_g = order[i - 1] if i > 0 else None
    next_g = order[i + 1] if i + 1 < len(order) else None
    pager = '<nav class="pager">'
    pager += (f'<a class="prev" href="{prev_g["html"]}"><span>Previous</span>{prev_g["num"]} · '
              f'{html_mod.escape(prev_g["title"])}</a>' if prev_g else '<span></span>')
    pager += (f'<a class="next" href="{next_g["html"]}"><span>Next</span>{next_g["num"]} · '
              f'{html_mod.escape(next_g["title"])}</a>' if next_g else '<span></span>')
    pager += "</nav>"
    toc_html = "".join(f'<a href="#{slug}" class="lvl-{lvl}">{html_mod.escape(text)}</a>'
                       for lvl, slug, text in toc)
    meta = " · ".join(x for x in (html_mod.escape(g["track"]),
                                  f'about {g["minutes"]} minutes' if g["minutes"] else "") if x)
    source = (f'<a href="{T.PUBLIC_REPO}/blob/main/{src_rel}" target="_blank" rel="noopener"><code>{src_rel}</code></a>'
              if src_rel in public else f"<code>{src_rel}</code>")
    inner = f"""
<div class="shell">
  <header class="hero">
    <p class="eyebrow">Guide {g['num']} · {meta}</p>
    <h1>{html_mod.escape(g['title'])}</h1>
  </header>
  <nav class="toc" aria-label="On this page"><p class="toc-h">On this page</p>{toc_html}</nav>
  <article class="doc">
{body}
  {pager}
  </article>
  <footer class="docfoot">
    Uderia is a framework for trusted data agents; the Uderia platform is its runtime. ·
    Rendered from {source} by <code>scripts/render_howto_guides.py</code> ·
    <a href="index.html">all guides</a>
  </footer>
</div>"""
    crumb = f'<span class="sep">/</span><span class="doc-name">{g["num"]} · {html_mod.escape(g["title"])}</span>'
    return page_shell(f"{g['num']} · {html_mod.escape(g['title'])} — Uderia how-to", crumb, css, inner,
                      mermaid="```mermaid" in g["text"])


def render_index(tracks: list[dict], by_md: dict, css: str) -> str:
    sections = []
    for t in tracks:
        cards = []
        for md in t["guides"]:
            g = by_md[md]
            search = " ".join((g["num"], g["title"], g["outcome"], t["name"])).lower()
            mins = f'<span class="mins">about {g["minutes"]} min</span>' if g["minutes"] else ""
            cards.append(
                f'<a class="card" href="{g["html"]}" data-search="{html_mod.escape(search, quote=True)}">'
                f'<span class="num">{g["num"]}</span>'
                f'<span class="ct">{html_mod.escape(g["title"])}</span>'
                f'<span class="co">{html_mod.escape(g["outcome"])}</span>{mins}</a>')
        sections.append(f'<section class="track"><h2>{html_mod.escape(t["name"])}</h2>'
                        f'<div class="cards">{"".join(cards)}</div></section>')
    total = sum(len(t["guides"]) for t in tracks)
    inner = f"""
<div class="shell index">
  <header class="hero">
    <p class="eyebrow">{total} walkthroughs · {len(tracks)} tracks</p>
    <h1>How-to guides</h1>
    <p class="lede">{html_mod.escape(intro_paragraph())}</p>
    <p class="lede">New here? Start with <a href="{by_md[tracks[0]['guides'][0]]['html']}">guide {by_md[tracks[0]['guides'][0]]['num']}</a>.
    Questions while you work? Ask <strong>@UDERIA</strong>, the built-in help agent — it answers from these guides too.</p>
    <input id="howto-search" type="search" placeholder="Find a guide — e.g. dashboard, REST, trust" aria-label="Find a guide">
  </header>
  <main class="tracks">
    {"".join(sections)}
    <p id="howto-empty" class="empty" hidden>No guide matches. Try a broader word.</p>
  </main>
  <footer class="docfoot">
    Uderia is a framework for trusted data agents; the Uderia platform is its runtime. ·
    Rendered from <code>{SRC_REL}/</code> by <code>scripts/render_howto_guides.py</code>
  </footer>
</div>"""
    return page_shell("How-to guides — Uderia", "", css, inner, mermaid=False)


def build() -> dict:
    """{out file name: html} for the whole site."""
    css = open(CSS_PATH, encoding="utf-8").read()
    public = T.public_core_files()
    names = guide_files()
    guides = set(names)
    by_md = {n: read_guide(n) for n in names}
    tracks = read_index()
    listed = [md for t in tracks for md in t["guides"]]
    missing = sorted(guides - set(listed))
    if missing:
        raise SystemExit(f"guides not listed in {SRC_REL}/README.md: {', '.join(missing)}")
    order = [by_md[md] for md in listed]
    out = {"index.html": render_index(tracks, by_md, css)}
    for g in order:
        out[g["html"]] = render_guide(g, order, css, public, guides)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 if any page differs from its render")
    args = ap.parse_args()
    site = build()
    if args.check:
        stale = [n for n, h in site.items()
                 if not os.path.exists(os.path.join(OUT_DIR, n))
                 or open(os.path.join(OUT_DIR, n), encoding="utf-8").read() != h]
        extra = sorted(set(os.listdir(OUT_DIR)) - set(site)) if os.path.isdir(OUT_DIR) else []
        if stale or extra:
            print("STALE:", ", ".join(stale) or "-", "| EXTRA:", ", ".join(extra) or "-")
            return 1
        print(f"all {len(site)} how-to pages current")
        return 0
    os.makedirs(OUT_DIR, exist_ok=True)
    for name in set(os.listdir(OUT_DIR)) - set(site):
        os.remove(os.path.join(OUT_DIR, name))
    for name, html in site.items():
        open(os.path.join(OUT_DIR, name), "w", encoding="utf-8").write(html)
    print(f"rendered {len(site)} pages into static/howto/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
