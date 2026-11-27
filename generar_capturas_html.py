"""Construye una página estilo Jupyter con cada celda ejecutada, para capturarla en imagen."""
import json, html
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

celdas = json.load(open("salidas.json", encoding="utf-8"))
fmt = HtmlFormatter(style="friendly", nowrap=True)
css = fmt.get_style_defs(".code")

bloques = []
for i, c in enumerate(celdas, start=1):
    codigo = highlight(c["codigo"], PythonLexer(), fmt)
    salida = c["salida"].rstrip()
    out = (f'<div class="out"><div class="prompt"></div><pre>{html.escape(salida)}</pre></div>'
           if salida else "")
    bloques.append(f'''
<div class="cell" id="c{i:02d}">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span>
    <span class="file">caso_series_de_tiempo.ipynb</span><span class="kernel">Python 3 (.venv) &#9679;</span></div>
  <div class="inp"><div class="prompt">[{c["n"]}]:</div><pre class="code">{codigo}</pre></div>
  {out}
</div>''')

pagina = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
body {{ background:#ffffff; margin:0; padding:14px; font-family:'JetBrains Mono', Consolas, monospace; }}
.cell {{ width: 900px; border:1px solid #d5dae1; border-radius:8px; margin-bottom:22px; overflow:hidden;
         background:#fff; box-shadow:0 1px 3px rgba(0,0,0,.08); }}
.bar {{ background:#eef1f5; border-bottom:1px solid #d5dae1; padding:6px 10px; font-size:11px; color:#5f6b7a;
        display:flex; align-items:center; gap:6px; font-family:Segoe UI, sans-serif; }}
.dot {{ width:9px; height:9px; border-radius:50%; background:#c9ced6; display:inline-block; }}
.file {{ margin-left:8px; }} .kernel {{ margin-left:auto; color:#2e9d5b; }}
.inp, .out {{ display:flex; }}
.prompt {{ width:52px; flex:none; text-align:right; padding:10px 8px 0 0; color:#3058a8; font-size:12px; }}
.inp pre {{ background:#f7f8fa; border-left:3px solid #257de0; margin:8px 10px 8px 0; padding:9px 12px; flex:1;
            font-size:12.2px; line-height:1.45; white-space:pre-wrap; }}
.out pre {{ margin:0 10px 10px 0; padding:6px 12px; flex:1; font-size:11.6px; line-height:1.4; color:#1f2328;
            white-space:pre; overflow:hidden; }}
pre {{ font-family:'JetBrains Mono', Consolas, monospace; }}
{css}
</style></head><body>{"".join(bloques)}</body></html>'''
open("documento/_capturas.html", "w", encoding="utf-8").write(pagina)
print(len(celdas), "celdas")
