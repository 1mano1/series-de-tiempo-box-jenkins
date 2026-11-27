# Series de tiempo: trabajo de investigación

Trabajo de investigación sobre series de tiempo, con un caso práctico en Python sobre las **ventas mensuales de las tiendas de cerveza, vino y licor en EE. UU.** (U.S. Census Bureau vía FRED, serie `MRTSSM4453USN`, 1992-2026).

📄 **Documento final:** [`Trabajo_de_investigacion_Series_de_tiempo.pdf`](Trabajo_de_investigacion_Series_de_tiempo.pdf)

## Contenido del documento

- Definición de serie de tiempo y estacionariedad
- Componentes de una serie de tiempo
- Pronósticos dentro y fuera de la muestra
- Pronósticos estáticos y dinámicos
- Metodología de Box-Jenkins
- Evaluación de modelos de series de tiempo
- Autocorrelación
- Aplicaciones
- Caso práctico en Python: SARIMAX(0,1,1)(0,1,1)12 con variables de intervención (pandemia) y efectos de calendario, validación fuera de la muestra y con origen móvil, y pronóstico a 15 meses

## Estructura

| Ruta | Descripción |
|---|---|
| `caso_series_de_tiempo.ipynb` | Notebook ejecutado con el análisis completo |
| `construir_notebook.py` | Genera y ejecuta el notebook |
| `figuras_teoria.py` | Figuras ilustrativas del marco teórico |
| `generar_capturas_html.py`, `herramientas/` | Capturas de ejecución y conversión HTML → PDF |
| `construir_pdf.py` | Arma el PDF (portada, índice con páginas y cuerpo) |
| `documento/` | Texto (`cuerpo.html`), portada y estilos |
| `datos/` | Serie descargada de FRED |
| `figuras/`, `capturas/` | Gráficas y capturas usadas en el documento |

## Cómo reproducirlo

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # en Linux/macOS: .venv/bin/pip
npm install                                     # puppeteer-core (usa el Chrome instalado)

python construir_notebook.py      # análisis + figuras del caso
python figuras_teoria.py          # figuras teóricas
python generar_capturas_html.py && node herramientas/capturar.js .
python construir_pdf.py           # PDF final
```

Los datos de la portada (alumno, docente, institución) se editan al inicio de `construir_pdf.py`.
