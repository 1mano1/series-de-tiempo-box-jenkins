"""Arma el PDF final: portada + índice con páginas + cuerpo del trabajo.

Edita los datos de la portada aquí abajo y ejecuta:  python construir_pdf.py
Requiere Node.js con puppeteer-core (npm install) y Google Chrome instalado.
"""
import re, subprocess, os
import numpy as np
import pandas as pd
from pypdf import PdfReader, PdfWriter

# ---------- Datos de la portada (edítalos) ----------
PORTADA = {
    "ALUMNO": "Nombre del alumno",
    "DOCENTE": "Nombre del docente",
    "PROGRAMA": "Ciencia de Datos",
    "MATERIA": "Análisis y pronóstico de series de tiempo",
    "INSTITUCION": "Nombre de la institución",
    "FECHA": "26 de noviembre de 2026",
}
# ----------------------------------------------------

DOC = "documento"
NODE = ["node", os.path.join("herramientas", "html_a_pdf.js")]
CABECERA = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Series de tiempo</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<link rel="stylesheet" href="estilos.css">
<script>
window.__listo = false;
document.addEventListener("DOMContentLoaded", function () {
  renderMathInElement(document.body, {delimiters: [
    {left: "$$", right: "$$", display: true}, {left: "\\\\(", right: "\\\\)", display: false}],
    throwOnError: false});
  window.__listo = true;
});
</script></head><body>
"""


def svg_portada():
    s = pd.read_csv("datos/ventas_licorerias_fred.csv").iloc[:, 1].values.astype(float)
    W, H = 1000, 300
    x = np.linspace(0, W, len(s))
    y = H - 20 - (s - s.min()) / (s.max() - s.min()) * (H - 50)
    puntos = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y))
    area = f"0,{H} " + puntos + f" {W},{H}"
    return f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#4f9cf0" stop-opacity="0.45"/><stop offset="1" stop-color="#4f9cf0" stop-opacity="0"/></linearGradient></defs>
<polygon points="{area}" fill="url(#g)"/>
<polyline points="{puntos}" fill="none" stroke="#8cc0ff" stroke-width="1.6" vector-effect="non-scaling-stroke"/>
</svg>'''


def entradas_indice(cuerpo):
    entradas = [("intro", "Introducción", 1), ("desarrollo", "Desarrollo", 1)]
    for m in re.finditer(r'<h([23]) id="(s[\d-]+)">(.*?)</h\1>', cuerpo):
        nivel = 2 if m.group(1) == "2" else 3
        texto = re.sub(r"<.*?>", "", m.group(3))
        entradas.append((m.group(2), texto, nivel))
    entradas += [("conclusiones", "Conclusiones", 1), ("referencias", "Referencias", 1)]
    return entradas


def html_indice(entradas, paginas):
    filas = []
    for ident, texto, nivel in entradas:
        p = paginas.get(ident, "")
        filas.append(f'<li class="n{nivel}"><span class="t">{texto}</span><span class="dots"></span><span class="p">{p}</span></li>')
    return '<ul class="toc">' + "".join(filas) + "</ul>"


def normalizar(t):
    return re.sub(r"\s+", " ", t).strip().lower()


def buscar_paginas(pdf, entradas):
    textos = [normalizar(pg.extract_text() or "") for pg in PdfReader(pdf).pages]
    paginas, desde = {}, 1  # la página 1 del cuerpo es el índice
    for ident, texto, _ in entradas:
        objetivo = normalizar(texto)
        for i in range(desde, len(textos)):
            if objetivo in textos[i]:
                paginas[ident] = i + 1
                desde = i
                break
    return paginas


def render(nombre_html, contenido, pdf, pie):
    ruta = os.path.join(DOC, nombre_html)
    open(ruta, "w", encoding="utf-8").write(contenido)
    subprocess.run(NODE + [ruta, pdf] + (["--pie"] if pie else []), check=True)


# Portada
portada = open(os.path.join(DOC, "portada.html"), encoding="utf-8").read()
for k, v in PORTADA.items():
    portada = portada.replace("{{" + k + "}}", v)
portada = portada.replace("{{SVG}}", svg_portada())
render("_portada_final.html", portada, os.path.join(DOC, "_portada.pdf"), pie=False)

# Cuerpo, dos pasadas para numerar el índice
cuerpo = open(os.path.join(DOC, "cuerpo.html"), encoding="utf-8").read()
entradas = entradas_indice(cuerpo)
tmp_pdf = os.path.join(DOC, "_cuerpo.pdf")
html1 = CABECERA + cuerpo.replace("{{TOC}}", html_indice(entradas, {})) + "</body></html>"
render("_cuerpo_final.html", html1, tmp_pdf, pie=True)
paginas = buscar_paginas(tmp_pdf, entradas)
if "s1" in paginas:
    paginas["desarrollo"] = paginas["s1"]  # el título de la parte comparte página con la sección 1
faltan = [e[1] for e in entradas if e[0] not in paginas]
if faltan:
    print("Aviso: no se encontró la página de:", faltan)
html2 = CABECERA + cuerpo.replace("{{TOC}}", html_indice(entradas, paginas)) + "</body></html>"
render("_cuerpo_final.html", html2, tmp_pdf, pie=True)

# Unir
w = PdfWriter()
for f in [os.path.join(DOC, "_portada.pdf"), tmp_pdf]:
    for pg in PdfReader(f).pages:
        w.add_page(pg)
w.add_metadata({"/Title": "Series de tiempo - Trabajo de investigación", "/Author": PORTADA["ALUMNO"]})
salida = "Trabajo_de_investigacion_Series_de_tiempo.pdf"
with open(salida, "wb") as fh:
    w.write(fh)
print("PDF generado:", salida, "| páginas:", len(PdfReader(salida).pages))
print("Páginas del índice:", paginas)
