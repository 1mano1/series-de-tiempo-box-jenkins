"""Figuras ilustrativas para el marco teórico."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from statsmodels.tsa.arima_process import ArmaProcess

AZUL, NARANJA, VERDE, GRIS, AMARILLO = "#257de0", "#f47230", "#00b894", "#5f6b7a", "#f2a600"
plt.rcParams.update({"savefig.dpi": 200, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6, "axes.edgecolor": "#9a9a9a",
                     "axes.titleweight": "bold", "axes.titlesize": 10.5})
rng = np.random.default_rng(7)
n = 200

# T1. Procesos simulados
ruido = rng.normal(size=n)
ar1 = ArmaProcess([1, -0.8], [1]).generate_sample(n, distrvs=rng.normal)
paseo = np.cumsum(rng.normal(size=n))
t = np.arange(n)
tend_est = 0.05 * t + 2 * np.sin(2 * np.pi * t / 12) + rng.normal(scale=0.6, size=n)
fig, axes = plt.subplots(2, 2, figsize=(9.5, 5.4))
for ax, s, tit, c in zip(axes.flat, [ruido, ar1, paseo, tend_est],
                         ["Ruido blanco (estacionario)", "AR(1) con φ = 0.8 (estacionario)",
                          "Paseo aleatorio (no estacionario)", "Tendencia + estacionalidad (no estacionario)"],
                         [AZUL, VERDE, NARANJA, GRIS]):
    ax.plot(s, color=c, lw=1.1); ax.set_title(tit)
fig.tight_layout(); fig.savefig("figuras/t01_procesos.png"); plt.close()

# T2. Componentes: aditivo vs multiplicativo
m = 144
tt = np.arange(m)
tendencia = 100 + 0.6 * tt
ciclo = 6 * np.sin(2 * np.pi * tt / 60)
estac = np.sin(2 * np.pi * tt / 12) + 0.5 * np.cos(4 * np.pi * tt / 12)
irr = rng.normal(scale=1.5, size=m)
aditiva = tendencia + ciclo + 8 * estac + irr
multip = (tendencia + ciclo) * (1 + 0.12 * estac) * (1 + irr / 100)
fig = plt.figure(figsize=(9.5, 6.2))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.25])
comps = [(tendencia, "Tendencia (T)", NARANJA), (ciclo, "Ciclo (C)", VERDE),
         (8 * estac, "Estacionalidad (S)", AZUL), (irr, "Irregular (I)", GRIS)]
for k, (s, tit, c) in enumerate(comps):
    ax = fig.add_subplot(gs[k // 2, k % 2]); ax.plot(s, color=c, lw=1.2); ax.set_title(tit)
ax = fig.add_subplot(gs[2, 0]); ax.plot(aditiva, color="#1b1b1b", lw=1.1)
ax.set_title("Y = T + C + S + I (aditivo)")
ax = fig.add_subplot(gs[2, 1]); ax.plot(multip, color="#1b1b1b", lw=1.1)
ax.set_title("Y = T × C × S × I (multiplicativo)")
fig.tight_layout(); fig.savefig("figuras/t02_componentes.png"); plt.close()

# T3. Esquema de validación
fig, axes = plt.subplots(2, 1, figsize=(9.5, 4.3), gridspec_kw={"height_ratios": [1, 2.3]})
ax = axes[0]
ax.add_patch(Rectangle((0, 0.2), 75, 0.6, color=AZUL, alpha=0.85))
ax.add_patch(Rectangle((75, 0.2), 25, 0.6, color=NARANJA, alpha=0.9))
ax.text(37.5, 0.5, "Entrenamiento: estimación y ajuste (dentro de la muestra)", ha="center", va="center", color="white", fontsize=9.5)
ax.text(87.5, 0.5, "Prueba (fuera de la muestra)", ha="center", va="center", color="white", fontsize=9)
ax.set_xlim(0, 100); ax.set_ylim(0, 1); ax.axis("off")
ax.set_title("Partición simple entrenamiento / prueba", loc="left")
ax = axes[1]
for i in range(5):
    fin = 45 + 10 * i
    ax.add_patch(Rectangle((0, 4 - i + 0.15), fin, 0.7, color=AZUL, alpha=0.85))
    ax.add_patch(Rectangle((fin, 4 - i + 0.15), 10, 0.7, color=NARANJA, alpha=0.9))
    ax.add_patch(Rectangle((fin + 10, 4 - i + 0.15), 100 - fin - 10, 0.7, color="#e3e7ec"))
    ax.text(-1.5, 4 - i + 0.5, f"Origen {i+1}", ha="right", va="center", fontsize=9)
ax.set_xlim(-12, 100); ax.set_ylim(0, 5); ax.axis("off")
ax.set_title("Validación con origen móvil (rolling origin)", loc="left")
ax.text(100, -0.15, "tiempo →", ha="right", fontsize=9, color=GRIS)
fig.tight_layout(); fig.savefig("figuras/t03_validacion.png"); plt.close()

# T4. FAC y FACP teóricas
procesos = [("AR(1), φ = 0.7", [1, -0.7], [1]), ("MA(1), θ = 0.7", [1], [1, 0.7]),
            ("ARMA(1,1), φ = 0.7, θ = 0.4", [1, -0.7], [1, 0.4])]
fig, axes = plt.subplots(3, 2, figsize=(9.5, 6.4))
lags = np.arange(1, 16)
for fila, (nom, ar, ma) in enumerate(procesos):
    p = ArmaProcess(ar, ma)
    acf = p.acf(16)[1:]; pacf = p.pacf(16)[1:]
    for col, (vals, tipo, c) in enumerate([(acf, "FAC", AZUL), (pacf, "FACP", NARANJA)]):
        ax = axes[fila, col]
        ax.vlines(lags, 0, vals, color=c, lw=2); ax.plot(lags, vals, "o", color=c, ms=4)
        ax.axhline(0, color="#333", lw=0.7); ax.set_ylim(-0.8, 1)
        ax.set_title(f"{tipo} teórica · {nom}")
        if fila == 2: ax.set_xlabel("Rezago k")
fig.tight_layout(); fig.savefig("figuras/t04_fac_teoricas.png"); plt.close()
print("ok")
