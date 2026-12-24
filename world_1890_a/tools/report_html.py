"""Build report/index.html from report/REPORT.md (images stay as files in report/img). Run from world_1890_a/: python3 tools/report_html.py"""
import markdown, re
src = open("report/REPORT.md", encoding="utf-8").read()
body = markdown.markdown(src, extensions=["tables"])
body = re.sub(r"<p><img alt=\"([^\"]*)\" src=\"([^\"]*)\" /></p>", r'<figure><img alt="\1" src="\2" loading="lazy">', body)
body = re.sub(r"(<figure><img[^>]*>)\s*<p><em>(.*?)</em></p>", lambda m: m.group(1)+"<figcaption>"+m.group(2)+"</figcaption></figure>", body, flags=re.S)
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>World_1890-A lathe cell and transfer arm: report</title>
<meta name="claude:search" content="A technical report on a designed automated lathe cell and its transfer arm for a 1890s self-replicating workshop, with labelled views, cutaways of the chuck, headstock, carriage and arm, an animation sequence, and charts of the design's information content in bits.">
<style>
:root{--ink:#222;--muted:#666;--bg:#fff;--line:#ddd;--accent:#2a6f97}
@media (prefers-color-scheme:dark){:root{--ink:#e8e8e8;--muted:#a0a0a0;--bg:#16181b;--line:#333;--accent:#6fb3d9}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Georgia,'Times New Roman',serif}
main{max-width:860px;margin:0 auto;padding:32px 20px 80px}
h1{font:700 30px/1.2 system-ui,sans-serif;margin:0 0 8px}h2{font:700 22px/1.3 system-ui,sans-serif;margin:2.2em 0 .4em;border-top:1px solid var(--line);padding-top:1em}
p,li{max-width:70ch}code{font:14px ui-monospace,monospace;background:rgba(127,127,127,.15);padding:1px 4px;border-radius:3px}
figure{margin:1.6em 0}figure img{width:100%;height:auto;border:1px solid var(--line);border-radius:4px;background:#fff}
figcaption{font:14px/1.4 system-ui,sans-serif;color:var(--muted);margin-top:6px}
table{border-collapse:collapse;margin:1em 0;font:15px system-ui,sans-serif}th,td{border-bottom:1px solid var(--line);padding:5px 12px;text-align:left}td:nth-child(n+2),th:nth-child(n+2){text-align:right}
a{color:var(--accent)}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body><main>
""" + body + "\n</main></body></html>\n"
open("report/index.html", "w", encoding="utf-8").write(page)
print(len(page), "bytes;", page.count("<figure>"), "figures;", page.count("<figcaption>"), "captions")
