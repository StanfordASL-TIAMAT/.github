#!/usr/bin/env python3
"""Generate profile/workflow.svg: the RSS 2027 student workflow (setup -> submit)."""
from html import escape
from pathlib import Path

W = 720
NX, NW = 120, 540            # stage node box
CX = NX + NW // 2            # arrow column
REVIEW = "work with Rosario & Yousef until pass"

out = []
y = 16


def text(x, y, s, cls, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>')


def arrow(y0, y1):
    out.append(f'<line x1="{CX}" y1="{y0}" x2="{CX}" y2="{y1 - 2}" class="edge" marker-end="url(#a)"/>')


def node(y, h, accent, tag, title, lines, x=NX, w=NW, check=None):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="box"/>')
    out.append(f'<rect x="{x}" y="{y}" width="7" height="{h}" rx="3" fill="{accent}"/>')
    if tag:
        text(x + 22, y + 22, tag, "tag")
        out[-1] = out[-1].replace('class="tag"', f'class="tag" fill="{accent}"')
    ty = y + (44 if tag else 27)
    text(x + 22, ty, title, "title")
    for i, l in enumerate(lines):
        text(x + 22, ty + 22 + 19 * i, l, "body")
    if check:
        cy = ty + 22 + 19 * len(lines) + 6
        out.append(f'<rect x="{x + 18}" y="{cy - 15}" width="{w - 36}" height="23" rx="5" class="chk"/>')
        text(x + 28, cy + 1, "$ " + check[0], "code")
        text(x + w - 28, cy + 1, check[1], "codenote", "end")


def review_edge(y0, node_top, node_mid):
    """Arrow down with the review pill on it, and a 'revise' loop back to the node."""
    y1 = y0 + 84
    arrow(y0, y1)
    pw, ph, py = 330, 30, y0 + 27
    px = CX - pw // 2
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="15" class="pill"/>')
    text(CX, py + 20, REVIEW, "pilltext", "middle")
    # revise loop: from the pill's left end back up into the node's left side
    lx = NX - 48
    out.append(f'<path d="M {px} {py + ph // 2} H {lx + 12} Q {lx} {py + ph // 2} {lx} {py + ph // 2 - 12} '
               f'V {node_mid + 12} Q {lx} {node_mid} {lx + 12} {node_mid} H {NX - 3}" '
               f'class="loop" marker-end="url(#b)"/>')
    text(lx - 8, (py + node_mid) // 2 + 4, "revise", "looptext", "end")
    pass_y = py + ph + 15
    text(CX + 10, pass_y + 2, "pass", "passtext")
    return y1


# ---- setup group ------------------------------------------------------------
g_top = y
y += 40
setup = [
    ("1  Join the org", ["Accept the invite to github.com/StanfordASL-TIAMAT"]),
    ("2  Paste the quick-start prompt into your agent",
     ["From rss-project-template: makes rss27-<slug> and its -code repo"]),
    ("3  Create the Overleaf project and share it",
     ["Blank project + git token; Share > rosario@cs.uw.edu > Can edit"]),
    ("4  Check the paper builds", []),
]
SETUP_CHECK = {3: ("python3 tools/rsscheck.py", "0 FAIL for seedling")}
SX, SW = NX + 20, NW - 40
for i, (t, ls) in enumerate(setup):
    h = 62 if ls else 30
    chk = SETUP_CHECK.get(i)
    if chk:
        h += 40
    node(y, h, "#8b949e", None, t, ls, x=SX, w=SW, check=chk)
    y += h
    if i < len(setup) - 1:
        arrow(y, y + 22)
        y += 22
y += 16
out.insert(0, f'<rect x="{NX}" y="{g_top}" width="{NW}" height="{y - g_top}" rx="14" class="group"/>')
out.insert(1, f'<text x="{NX + 20}" y="{g_top + 26}" class="tag" fill="#8b949e">SETUP (ONCE, ABOUT 15 MIN)</text>')
y = review_edge(y, g_top, g_top + 26 - 4)

# ---- stages -----------------------------------------------------------------
stages = [
    ("#2da44e", "SEEDLING", "Write the key ideas, by hand",
     ["One sharp claim per bullet, in every section's key-ideas box,",
      "plus the hypothesis. No agent writes these for you.",
      "On pass: the key ideas are LOCKED."],
     ("python3 tools/rsscheck.py", "0 FAIL; unfilled key ideas warn")),
    ("#1f883d", "SAPLING", "Write the sections to fit the locked key ideas",
     ["Every paragraph serves a locked key idea. Plus:",
      "hero figure (page 1, top right): the real robot doing the task",
      "system overview figure (top of page 2)",
      "the method, as an algorithm or a flow chart; 15+ references"],
     ("python3 tools/rsscheck.py", "0 FAIL for sapling")),
    ("#0969da", "SELF-REVIEW", "Review your own paper like an RSS reviewer",
     ["Score Value of Hypothesis and Feasibility of Conclusion (1-4),",
      "justify each, tick the checklists yourself,",
      "and switch to \\paperview{submission}."],
     ("python3 tools/rsscheck.py --submit", "0 FAIL: every RSS rule")),
]
for i, (acc, tag, title, lines, chk) in enumerate(stages):
    h = 52 + 22 + 19 * len(lines) + 24
    node(y, h, acc, tag, title, lines, check=chk)
    top = y
    y += h
    y = review_edge(y, top, top + 22)

node(y, 74, "#cf222e", "SUBMIT", "Extended abstract to RSS 2027 (Dec 4, AoE)",
     [])
out[-1:] = out[-1:]
text(NX + 22, y + 66 - 2, "Upload the PDF that passed --submit; tag the commit; back to draft", "body")
y += 74 + 12

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
<style>
  .bg {{ fill: #ffffff; }}
  .box {{ fill: #f6f8fa; stroke: #d0d7de; }}
  .group {{ fill: none; stroke: #8b949e; stroke-dasharray: 5 4; }}
  .title {{ font-size: 15px; font-weight: 600; fill: #1f2328; }}
  .body {{ font-size: 13px; fill: #59636e; }}
  .tag {{ font-size: 11px; font-weight: 700; letter-spacing: 0.08em; }}
  .edge {{ stroke: #59636e; stroke-width: 1.6; }}
  .pill {{ fill: #fff8c5; stroke: #d4a72c; }}
  .pilltext {{ font-size: 12.5px; font-weight: 600; fill: #7d4e00; }}
  .loop {{ fill: none; stroke: #d4a72c; stroke-width: 1.4; stroke-dasharray: 4 3; }}
  .looptext {{ font-size: 11.5px; font-style: italic; fill: #9a6700; }}
  .passtext {{ font-size: 11.5px; font-weight: 600; fill: #1a7f37; }}
  .arrowfill {{ fill: #59636e; }}
  .chk {{ fill: #eaeef2; }}
  .code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; fill: #1f2328; }}
  .codenote {{ font-size: 11.5px; fill: #1a7f37; font-weight: 600; }}
  .loopfill {{ fill: #d4a72c; }}
  @media (prefers-color-scheme: dark) {{
    .bg {{ fill: #0d1117; }}
    .box {{ fill: #161b22; stroke: #30363d; }}
    .title {{ fill: #e6edf3; }}
    .body {{ fill: #9198a1; }}
    .edge {{ stroke: #9198a1; }}
    .arrowfill {{ fill: #9198a1; }}
    .chk {{ fill: #21262d; }}
    .code {{ fill: #e6edf3; }}
    .codenote {{ fill: #3fb950; }}
    .pill {{ fill: #2e2a16; stroke: #bb8009; }}
    .pilltext {{ fill: #e3b341; }}
    .looptext {{ fill: #d29922; }}
    .passtext {{ fill: #3fb950; }}
  }}
</style>
<defs>
  <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arrowfill"/></marker>
  <marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="loopfill"/></marker>
</defs>
<rect width="100%" height="100%" class="bg" rx="12"/>
{chr(10).join(out)}
</svg>
'''
Path(__file__).with_name("profile").mkdir(exist_ok=True)
Path(__file__).with_name("profile").joinpath("workflow.svg").write_text(svg)
print("height", y)
