"""Builds deep/*.html from content/*.html fragments wrapped in a shared shell.

Usage: python3 tools/build.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGES = [
    ("Firefox Desktop", [
        ("process-model", "Process model: Electrolysis & Fission"),
        ("xpcom", "XPCOM, threads & event queues"),
        ("browser-ui", "The browser UI (front-end)"),
        ("dom", "DOM & HTML parsing"),
        ("stylo", "Style: Stylo (CSS engine)"),
        ("layout", "Layout: frame tree & reflow"),
        ("webrender", "Graphics: WebRender & APZ"),
        ("spidermonkey", "SpiderMonkey JS engine"),
        ("necko", "Networking: Necko"),
    ]),
    ("Firefox Mobile", [
        ("android", "Android: Fenix, Android Components, GeckoView"),
        ("ios", "iOS: Firefox on WebKit"),
    ]),
    ("Event Loop", [
        ("event-loop", "The event loop in Gecko"),
    ]),
    ("Frameworks", [
        ("react", "React: Fiber, lanes & Scheduler"),
        ("vue", "Vue 3: reactivity & scheduler"),
        ("angular", "Angular: zones, signals & zoneless"),
        ("solid", "Solid 2.0: fine-grained reactivity"),
    ]),
    ("Resources", [
        ("further-reading", "Further reading"),
    ]),
]

SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Learn Browser</title>
<link rel="stylesheet" href="../styles.css?v=4">
</head>
<body>
<header class="top">
  <a class="brand" href="../index.html">Learn&nbsp;Browser</a>
  <nav><a href="../index.html">Home</a>{menu}<a href="../index.html#lessons">Design Lessons</a><a href="further-reading.html">Further Reading</a></nav>
  <button id="theme" aria-label="Toggle dark mode">◐</button>
</header>
<div class="layout-deep">
<aside class="sidebar">{sidebar}</aside>
<main class="deep">
<p class="crumb">{group}</p>
<h1>{title}</h1>
{body}
<div class="pager">{prev}{next}</div>
</main>
</div>
<script src="../app.js?v=4"></script>
</body>
</html>
"""


def menu(prefix):
    cols = "".join(
        "<div><h4>%s</h4>%s</div>" % (g, "".join(f'<a href="{prefix}{s}.html">{t}</a>' for s, t in items))
        for g, items in PAGES
    )
    return f'<details class="dd"><summary>Deep Dives ▾</summary><div class="dd-panel">{cols}</div></details>'


def main():
    flat = [(g, s, t) for g, items in PAGES for s, t in items]
    for i, (group, slug, title) in enumerate(flat):
        sidebar = ""
        for g, items in PAGES:
            current = ' class="current"'
            links = "".join(
                f'<li><a href="{s}.html"{current if s == slug else ""}>{t}</a></li>'
                for s, t in items
            )
            sidebar += f"<h4>{g}</h4><ul>{links}</ul>"
        prev = next_ = "<span></span>"
        if i > 0:
            prev = f'<a href="{flat[i-1][1]}.html">← {flat[i-1][2]}</a>'
        if i < len(flat) - 1:
            next_ = f'<a href="{flat[i+1][1]}.html">{flat[i+1][2]} →</a>'
        body = (ROOT / "content" / f"{slug}.html").read_text()
        (ROOT / "deep" / f"{slug}.html").write_text(
            SHELL.format(menu=menu(""), title=title, group=group, sidebar=sidebar, body=body, prev=prev, next=next_)
        )
    index = ROOT / "index.html"
    index.write_text(
        re.sub(r'<details class="dd">.*?</details>', lambda m: menu("deep/"), index.read_text(), count=1, flags=re.S)
    )
    print(f"Built {len(flat)} pages and refreshed the index menu")


if __name__ == "__main__":
    main()
