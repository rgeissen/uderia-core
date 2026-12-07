"""Gate: the how-to guides (docs/guides/howto/) — their shape, their index, their links,
and the served walkthrough site (static/howto/) that renders them.

  H1  every guide opens with '# NN · Title' and the track line ('> **Track N — …** · about X minutes')
  H2  every guide carries the fixed sections (Before you start · Check it worked ·
      If something goes wrong · What you just used · Next) and at least one **Checkpoint.**
  H3  the index (README.md) lists every guide exactly once, by its own number, no number twice
  H4  every relative link in every guide (and the index) resolves
  H5  no guide shows an internal profile-type string outside code (Ideate/Focus/Optimize/Coordinate)
  H6  static/howto holds one page per guide plus the index, and nothing else
  H7  the served pages are current with their sources (scripts/render_howto_guides.py --check);
      skipped, and SAID, when the docs tooling (markdown, pymdown-extensions) is not installed
  H8  the application offers the walkthroughs: the user menu item and the welcome-screen link

Run: python3 test/test_howto_pages.py
"""
from __future__ import annotations
import os, re, subprocess, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, "docs", "guides", "howto")
OUT = os.path.join(ROOT, "static", "howto")

PASS = FAIL = 0
def check(name, cond, detail=None):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL {name}" + (f": {detail!r}" if detail is not None else ""))

SECTIONS = ("## Before you start", "## Check it worked", "## If something goes wrong",
            "## What you just used", "## Next")
guides = sorted(f for f in os.listdir(SRC) if re.match(r"\d\d-.+\.md$", f))
check("guides found", len(guides) >= 30, len(guides))

for g in guides:
    text = open(os.path.join(SRC, g), encoding="utf-8").read()
    lines = text.splitlines()
    m = re.match(r"^# (\d\d) · \S", lines[0])
    check(f"H1 {g} title line", m and m.group(1) == g[:2], lines[0])
    check(f"H1 {g} track line", any(re.match(r"^> \*\*Track \d+ — .+\*\* · about \d+ minutes", l)
                                    for l in lines[1:5]))
    for s in SECTIONS:
        check(f"H2 {g} has '{s}'", re.search("^" + re.escape(s) + r"\s*$", text, re.M) is not None)
    check(f"H2 {g} has a checkpoint", "**Checkpoint.**" in text)
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    bad = re.findall(r"\b(llm_only|rag_focused|tool_enabled)\b", prose)
    check(f"H5 {g} no internal type strings in prose", not bad, bad)

index = open(os.path.join(SRC, "README.md"), encoding="utf-8").read()
listed = re.findall(r"^\| (\d\d) \| \[[^\]]+\]\((\d\d-[^)]+\.md)\)", index, re.M)
nums = [n for n, _ in listed]
check("H3 no number listed twice", len(nums) == len(set(nums)), sorted(n for n in nums if nums.count(n) > 1))
check("H3 every guide listed once", sorted(f for _, f in listed) == guides,
      sorted(set(guides) ^ {f for _, f in listed}))
check("H3 each listing uses the guide's own number", all(f.startswith(n + "-") for n, f in listed))
check("H3 nothing left planned", "*planned*" not in index)

for f in guides + ["README.md"]:
    text = open(os.path.join(SRC, f), encoding="utf-8").read()
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if link.startswith(("http://", "https://", "mailto:")):
            continue
        check(f"H4 {f} → {link}", os.path.exists(os.path.normpath(os.path.join(SRC, link))))

pages = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
check("H6 one page per guide plus the index",
      pages == sorted(["index.html"] + [g[:-3] + ".html" for g in guides]),
      sorted(set(pages) ^ set(["index.html"] + [g[:-3] + ".html" for g in guides])))

try:
    import markdown  # noqa: F401
    import pymdownx.superfences  # noqa: F401
    have_tooling = True
except ImportError:
    have_tooling = False
if have_tooling:
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "render_howto_guides.py"), "--check"],
                       capture_output=True, text=True)
    check("H7 served pages are current (run scripts/render_howto_guides.py)", r.returncode == 0,
          (r.stdout + r.stderr).strip()[-300:])
else:
    print("  SKIP H7: markdown / pymdown-extensions not installed (docs tooling)")

tpl = open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8").read()
check("H8 user menu offers the guides", 'id="user-howto-link" href="/static/howto/index.html"' in tpl)
check("H8 welcome screen offers the guides", 'href="/static/howto/index.html" target="_blank" rel="noopener" id="welcome-howto-link"' in tpl)

print(f"\ntest_howto_pages: {PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
