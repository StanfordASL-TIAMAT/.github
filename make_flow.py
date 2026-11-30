#!/usr/bin/env python3
"""Generate profile/flow/*.svg: the RSS 2027 student workflow, one image per stage.

The org README stacks the images and wraps each in a link to its section (links inside
an SVG don't work when GitHub shows it as an image). Each image is one stage box plus
the review arrow below it. Page thumbnails (profile/stages/thumbs/*.jpg, made by
build.sh) are embedded as data URIs, because GitHub doesn't load external images from
inside an SVG.
"""
import base64
import os
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = HERE / "profile"
THUMBS = PROFILE / "stages" / "thumbs"

W = 880
NX, NW = 120, 720            # stage box
CX = NX + NW // 2            # arrow column
# Per-org settings (the EMBER mirror overrides them; see mirror.py).
ORG = os.environ.get("FLOW_ORG", "StanfordASL-TIAMAT")
REVIEW = f"work with {os.environ.get('FLOW_REVIEWERS', 'Rosario & Yousef')} until pass"
OUT = Path(os.environ.get("FLOW_OUT", PROFILE / "flow"))
PAGE = 11 / 8.5              # page aspect (h / w)

STYLE = '''<style>
  .box { fill: #f6f8fa; stroke: #d0d7de; }
  .group { fill: none; stroke: #8b949e; stroke-dasharray: 5 4; }
  .title { font-size: 15px; font-weight: 600; fill: #1f2328; }
  .link { font-size: 15px; font-weight: 600; fill: #0969da; text-decoration: underline; }
  .more { font-size: 11.5px; fill: #0969da; }
  .body { font-size: 13px; fill: #59636e; }
  .tag { font-size: 11px; font-weight: 700; letter-spacing: 0.08em; }
  .edge { stroke: #59636e; stroke-width: 1.6; }
  .arrowfill { fill: #59636e; }
  .chk { fill: #eaeef2; }
  .code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; fill: #1f2328; }
  .codenote { font-size: 11.5px; fill: #1a7f37; font-weight: 600; }
  .thumbframe { fill: none; stroke: #8c959f; }
  .pill { fill: #fff8c5; stroke: #d4a72c; }
  .pilltext { font-size: 12.5px; font-weight: 600; fill: #7d4e00; }
  .loop { fill: none; stroke: #d4a72c; stroke-width: 1.4; stroke-dasharray: 4 3; }
  .loopfill { fill: #d4a72c; }
  .looptext { font-size: 11.5px; font-style: italic; fill: #9a6700; }
  .passtext { font-size: 11.5px; font-weight: 600; fill: #1a7f37; }
  @media (prefers-color-scheme: dark) {
    .box { fill: #161b22; stroke: #30363d; }
    .title { fill: #e6edf3; }
    .link, .more { fill: #4493f8; }
    .body { fill: #9198a1; }
    .edge { stroke: #9198a1; }
    .arrowfill { fill: #9198a1; }
    .chk { fill: #21262d; }
    .code { fill: #e6edf3; }
    .codenote { fill: #3fb950; }
    .thumbframe { stroke: #484f58; }
    .pill { fill: #2e2a16; stroke: #bb8009; }
    .pilltext { fill: #e3b341; }
    .looptext { fill: #d29922; }
    .passtext { fill: #3fb950; }
  }
</style>
<defs>
  <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arrowfill"/></marker>
  <marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="loopfill"/></marker>
</defs>'''


class Seg:
    """One image: a stage box and (unless last) the review arrow below it."""

    def __init__(self):
        self.out = []

    def text(self, x, y, s, cls, anchor="start", fill=None):
        f = f' fill="{fill}"' if fill else ""
        self.out.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}"{f}>{escape(s)}</text>')

    def arrow(self, y0, y1):
        self.out.append(f'<line x1="{CX}" y1="{y0}" x2="{CX}" y2="{y1 - 2}" class="edge" marker-end="url(#a)"/>')

    def thumb(self, x, y, h, name):
        w = round(h / PAGE)
        data = base64.b64encode((THUMBS / name).read_bytes()).decode()
        self.out.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/jpeg;base64,{data}"/>')
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="thumbframe"/>')
        return w

    def node(self, y, accent, tag, title, lines, x=NX, w=NW, check=None, thumbs=(), link=True, min_h=0):
        ty = y + (44 if tag else 27)
        h = (ty - y) + 19 * len(lines) + (40 if check else 14) + (8 if lines else 0)
        h = max(h, min_h)
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="box"/>')
        self.out.append(f'<rect x="{x}" y="{y}" width="7" height="{h}" rx="3" fill="{accent}"/>')
        # thumbnails on the right, full box height minus padding
        tx = x + w - 14
        for name in reversed(thumbs):
            th = h - 24
            tx -= round(th / PAGE)
            self.thumb(tx, y + 12, th, name)
            tx -= 10
        right = tx if thumbs else x + w - 18
        if tag:
            self.text(x + 22, y + 22, tag, "tag", fill=accent)
        self.text(x + 22, ty, title, "link" if link else "title")
        if link:
            self.text(right - 4, y + 22, "click for the steps", "more", "end")
        for i, l in enumerate(lines):
            self.text(x + 22, ty + 22 + 19 * i, l, "body")
        if check:
            cy = ty + 22 + 19 * len(lines) + 6
            self.out.append(f'<rect x="{x + 18}" y="{cy - 15}" width="{right - x - 22}" height="23" rx="5" class="chk"/>')
            self.text(x + 28, cy + 1, "$ " + check[0], "code")
            self.text(right - 12, cy + 1, check[1], "codenote", "end")
        return h

    def review_edge(self, y0, node_mid):
        """Arrow down with the review pill on it, and a 'revise' loop back into the box."""
        y1 = y0 + 76
        self.arrow(y0, y1)
        pw, ph, py = 330, 30, y0 + 22
        px = CX - pw // 2
        self.out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="15" class="pill"/>')
        self.text(CX, py + 20, REVIEW, "pilltext", "middle")
        lx = NX - 48
        self.out.append(f'<path d="M {px} {py + ph // 2} H {lx + 12} Q {lx} {py + ph // 2} {lx} {py + ph // 2 - 12} '
                        f'V {node_mid + 12} Q {lx} {node_mid} {lx + 12} {node_mid} H {NX - 3}" '
                        f'class="loop" marker-end="url(#b)"/>')
        self.text(lx - 8, (py + node_mid) // 2 + 4, "revise", "looptext", "end")
        self.text(CX + 10, py + ph + 17, "pass", "passtext")
        return y1

    def save(self, name, h):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
               f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">\n'
               f'{STYLE}\n' + "\n".join(self.out) + "\n</svg>\n")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(svg)


# ---- 0. setup -----------------------------------------------------------------
s = Seg()
top, y = 6, 6 + 40
setup = [
    ("1  Join the org", ["Accept the invite to the lab's GitHub org"], None),
    ("2  Paste the quick-start prompt into your agent",
     ["From rss-project-template: makes rss27-<slug> and its -code repo"], None),
    ("3  Create the Overleaf project and share it",
     ["Blank project + git token; Share > rosario@cs.uw.edu > Can edit"], None),
    ("4  Check the paper builds", [], ("python3 tools/rsscheck.py", "0 FAIL for seedling")),
]
for i, (t, ls, chk) in enumerate(setup):
    y += s.node(y, "#8b949e", None, t, ls, x=NX + 20, w=NW - 40, check=chk, link=False)
    if i < len(setup) - 1:
        s.arrow(y, y + 22)
        y += 22
y += 16
s.out.insert(0, f'<rect x="{NX}" y="{top}" width="{NW}" height="{y - top}" rx="14" class="group"/>')
s.out.insert(1, f'<text x="{NX + 20}" y="{top + 26}" class="tag" fill="#8b949e">SETUP (ONCE, ABOUT 15 MIN)</text>')
s.out.insert(2, f'<text x="{NX + NW - 20}" y="{top + 26}" class="more" text-anchor="end">click for the steps</text>')
s.save("0-setup.svg", s.review_edge(y, top + 22))

# ---- stages -------------------------------------------------------------------
stages = [
    ("1-seedling.svg", "#2da44e", "SEEDLING", "Write the key ideas, by hand",
     ["One sharp claim per bullet, in every section's",
      "key-ideas box, plus the hypothesis.",
      "No agent writes these for you.",
      "On pass: the key ideas are LOCKED."],
     ("python3 tools/rsscheck.py", "0 FAIL"), ["1-seedling.jpg"]),
    ("2-sapling.svg", "#1f883d", "SAPLING", "Write the sections to fit the locked key ideas",
     ["Every paragraph serves a locked key idea. Plus:",
      "hero figure: the real robot doing the task",
      "system overview figure (top of page 2)",
      "the method: an algorithm or a flow chart",
      "15+ references, copied from the source"],
     ("python3 tools/rsscheck.py", "0 FAIL for sapling"), ["2-sapling-p1.jpg", "2-sapling-p2.jpg"]),
    ("3-self-review.svg", "#0969da", "SELF-REVIEW", "Review your paper like an RSS reviewer",
     ["Score Value of Hypothesis and Feasibility of",
      "Conclusion (1-4) and justify each score.",
      "Tick the checklists yourself, then switch",
      "to \\paperview{submission}."],
     ("python3 tools/rsscheck.py --submit", "0 FAIL: every RSS rule"), ["3-self-review.jpg"]),
    ("4-submit.svg", "#cf222e", "SUBMIT", "Extended abstract to RSS 2027 (Dec 4, AoE)",
     ["Upload the PDF that passed --submit.",
      "Tag the commit: git tag submitted-abstract.",
      "Switch back to \\paperview{draft}."],
     None, ["4-submission.jpg"]),
]
for i, (name, acc, tag, title, lines, chk, th) in enumerate(stages):
    s = Seg()
    h = s.node(6, acc, tag, title, lines, check=chk, thumbs=th, min_h=170)
    y = 6 + h
    if i < len(stages) - 1:
        y = s.review_edge(y, 6 + 22)
    else:
        y += 8
    s.save(name, y)
print("wrote", OUT)
