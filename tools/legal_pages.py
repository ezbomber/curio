"""terms.html and privacy.html from ~/solara/wiki/05-legal (the source), in the site's dark look.  python3 tools/legal_pages.py"""
import html, re
from pathlib import Path

SRC = Path.home() / "solara" / "wiki" / "05-legal"; OUT = Path(__file__).resolve().parent.parent

def inline(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)

def render(md: str) -> str:
    out, lst, tbl = [], None, []
    def close():
        nonlocal lst
        if lst: out.append(f"</{lst}>"); lst = None
    def flush():
        if tbl:
            rows = [r for r in tbl if not re.match(r"^\|[\s\-|]+\|$", r)]
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells[0]) + "</tr>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:]) + "</table>")
            tbl.clear()
    for line in md.splitlines():
        if line.startswith("|"): close(); tbl.append(line); continue
        flush()
        m = re.match(r"^(#{1,3}) (.*)", line); b = re.match(r"^- (.*)", line); n = re.match(r"^\d+\. (.*)", line)
        if m: close(); out.append(f"<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>")
        elif b or n:
            k = "ul" if b else "ol"
            if lst != k: close(); out.append(f"<{k}>"); lst = k
            out.append(f"<li>{inline((b or n)[1])}</li>")
        elif line.strip(): close(); out.append(f"<p>{inline(line)}</p>")
        else: close()
    close(); flush()
    return "\n".join(out)

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Curio Studios</title><link rel="icon" href="brand/icon64.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Pirata+One&family=Inter+Tight:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
:root{{--ink:#f2f2f0;--dim:#8a8a87;--line:rgba(255,255,255,.08)}}
html{{background:#000}}body{{margin:0;color:var(--ink);font:400 15.5px/1.7 "Inter Tight",system-ui,sans-serif;
background:radial-gradient(ellipse 70% 40% at 70% 0%,#151515,#000 70%) fixed}}
main{{max-width:760px;margin:0 auto;padding:64px 24px 120px}}
a{{color:var(--ink)}}.back{{font:400 12px "JetBrains Mono",monospace;letter-spacing:.2em;text-transform:uppercase;color:var(--dim);text-decoration:none}}
h1{{font:400 clamp(44px,8vw,76px)/1 "Pirata One",serif;margin:28px 0 8px;background:linear-gradient(180deg,#fff,#8d8d8a);-webkit-background-clip:text;background-clip:text;color:transparent}}
h2{{font:600 13px "JetBrains Mono",monospace;letter-spacing:.18em;text-transform:uppercase;color:var(--dim);margin:44px 0 10px;padding-top:22px;border-top:1px solid var(--line)}}
p i:only-child{{color:var(--dim)}}li{{margin:4px 0}}code{{font:13px "JetBrains Mono",monospace;background:#111;padding:2px 6px;border-radius:4px}}
table{{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}}th{{color:var(--dim);font-weight:500}}
footer{{margin-top:60px;color:var(--dim);font-size:12px}}
</style></head><body><main><a class="back" href="./">← curio studios</a>
{body}
<footer>Curio Studios Interactive · <a href="terms.html">Terms</a> · <a href="privacy.html">Privacy</a></footer></main></body></html>"""

for src, dst in (("terms-of-service.md", "terms.html"), ("privacy-policy.md", "privacy.html")):
    md = (SRC / src).read_text(); title = md.splitlines()[0][2:]
    (OUT / dst).write_text(PAGE.format(title=html.escape(title), body=render(md))); print(dst)
