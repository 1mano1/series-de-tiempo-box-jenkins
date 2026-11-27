"""Genera y ejecuta el notebook del caso práctico (series de tiempo)."""
import json, os
import nbformat as nbf
from nbclient import NotebookClient

celdas = []

celdas.append(r'''# 1. Librerías y configuración general
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.stats.diagnostic import acorr_ljungbox
from scipy import stats
import os
warnings.simplefilter("ignore")   # se colocan después de importar statsmodels
os.makedirs("figuras", exist_ok=True)

AZUL, NARANJA, VERDE, GRIS = "#257de0", "#f47230", "#00b894", "#5f6b7a"
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
                     "axes.edgecolor": "#9a9a9a", "axes.titleweight": "bold",
                     "axes.titlesize": 11, "lines.linewidth": 1.6})
print("statsmodels", sm.__version__, "| pandas", pd.__version__)''')

celdas.append(r'''# 2. Carga de datos: ventas minoristas en tiendas de cerveza, vino y licor (EE. UU.)
# Fuente: U.S. Census Bureau vía FRED, serie MRTSSM4453USN (millones de USD, sin ajuste estacional)
df = pd.read_csv("datos/ventas_licorerias_fred.csv", parse_dates=["observation_date"])
df = df.rename(columns={"observation_date": "fecha", "MRTSSM4453USN": "ventas"})
serie = df.set_index("fecha")["ventas"].asfreq("MS")
print("Observaciones:", len(serie))
print("Periodo:", serie.index.min().strftime("%Y-%m"), "a", serie.index.max().strftime("%Y-%m"))
print("Valores faltantes:", serie.isna().sum())
print(serie.describe().round(1).to_string())''')

celdas.append(r'''# 3. Gráfica de la serie original
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(serie, color=AZUL, lw=1.3)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-01"), color=NARANJA, alpha=0.12)
ax.text(pd.Timestamp("2020-04-01"), serie.max()*0.98, "Pandemia", color="#a5461a", fontsize=9)
ax.set_title("Ventas mensuales en tiendas de cerveza, vino y licor (EE. UU.)")
ax.set_ylabel("Millones de USD")
fig.tight_layout(); fig.savefig("figuras/fig01_serie.png"); plt.show()''')

celdas.append(r'''# 4. Patrón estacional: promedio de ventas por mes del año
tabla = serie.to_frame("ventas")
tabla["mes"] = tabla.index.month
tabla["anio"] = tabla.index.year
prom_mes = tabla.groupby("mes")["ventas"].mean()
indice_est = (prom_mes / prom_mes.mean() * 100).round(1)
meses = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
print(pd.DataFrame({"Mes": meses, "Promedio": prom_mes.round(0).values,
                    "Índice (%)": indice_est.values}).to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 3.4))
for anio, c in [(2000, "#b9c4d0"), (2010, "#8a9aad"), (2019, GRIS), (2024, AZUL)]:
    s = tabla[tabla.anio == anio].set_index("mes")["ventas"]
    ax.plot(s.index, s.values, marker="o", ms=4, color=c, label=str(anio))
ax.set_xticks(range(1, 13)); ax.set_xticklabels(meses)
ax.set_title("Perfil estacional por año"); ax.set_ylabel("Millones de USD")
ax.legend(ncol=4, frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig("figuras/fig02_estacional.png"); plt.show()''')

celdas.append(r'''# 5. Descomposición STL de la serie en logaritmos
log_serie = np.log(serie)
stl = STL(log_serie, period=12, robust=True).fit()
fig, axes = plt.subplots(4, 1, figsize=(9, 7), sharex=True)
for ax, datos, nombre, c in zip(axes, [log_serie, stl.trend, stl.seasonal, stl.resid],
                                ["Serie (log)", "Tendencia", "Estacionalidad", "Residuo"],
                                [AZUL, NARANJA, VERDE, GRIS]):
    ax.plot(datos, color=c, lw=1.1); ax.set_ylabel(nombre)
axes[0].set_title("Descomposición STL")
fig.tight_layout(); fig.savefig("figuras/fig03_stl.png"); plt.show()

var_r = stl.resid.var()
fuerza_t = max(0, 1 - var_r / (stl.trend + stl.resid).var())
fuerza_s = max(0, 1 - var_r / (stl.seasonal + stl.resid).var())
print(f"Fuerza de la tendencia:      {fuerza_t:.3f}")
print(f"Fuerza de la estacionalidad: {fuerza_s:.3f}")''')

celdas.append(r'''# 6. División en entrenamiento y prueba
y = np.log(serie)
train = y[:"2023-12"]
test = y["2024-01":]
print(f"Entrenamiento: {train.index[0]:%Y-%m} a {train.index[-1]:%Y-%m}  ({len(train)} meses)")
print(f"Prueba:        {test.index[0]:%Y-%m} a {test.index[-1]:%Y-%m}  ({len(test)} meses)")''')

celdas.append(r'''# 7. Pruebas de estacionariedad (ADF y KPSS) sobre distintas transformaciones
def pruebas(x, nombre):
    x = x.dropna()
    adf = adfuller(x, autolag="AIC")
    kp = kpss(x, regression="c", nlags="auto")
    return {"Serie": nombre, "ADF estad.": round(adf[0], 3), "ADF p": round(adf[1], 4),
            "KPSS estad.": round(kp[0], 3), "KPSS p": round(kp[1], 3)}

resultados = pd.DataFrame([
    pruebas(train, "log(y)"),
    pruebas(train.diff(), "Δ log(y)"),
    pruebas(train.diff(12), "Δ12 log(y)"),
    pruebas(train.diff(12).diff(), "Δ Δ12 log(y)"),
])
print(resultados.to_string(index=False))''')

celdas.append(r'''# 8. Serie diferenciada (regular + estacional)
z = train.diff(12).diff().dropna()
fig, ax = plt.subplots(figsize=(9, 3.0))
ax.plot(z, color=AZUL, lw=0.9); ax.axhline(0, color="#333", lw=0.7)
ax.set_title("Serie transformada: (1 − B)(1 − B¹²) log(y)")
fig.tight_layout(); fig.savefig("figuras/fig04_diferenciada.png"); plt.show()''')

celdas.append(r'''# 9. Funciones de autocorrelación (FAC) y autocorrelación parcial (FACP)
fig, axes = plt.subplots(2, 2, figsize=(9.5, 5.8))
plot_acf(train, lags=48, ax=axes[0, 0], color=AZUL, vlines_kwargs={"colors": AZUL})
axes[0, 0].set_title("FAC de log(y)")
plot_pacf(train, lags=48, ax=axes[0, 1], method="ywm", color=AZUL, vlines_kwargs={"colors": AZUL})
axes[0, 1].set_title("FACP de log(y)")
plot_acf(z, lags=48, ax=axes[1, 0], color=NARANJA, vlines_kwargs={"colors": NARANJA})
axes[1, 0].set_title("FAC de la serie diferenciada")
plot_pacf(z, lags=48, ax=axes[1, 1], method="ywm", color=NARANJA, vlines_kwargs={"colors": NARANJA})
axes[1, 1].set_title("FACP de la serie diferenciada")
for ax in axes.flat:
    ax.set_xlabel("Rezago (meses)")
fig.tight_layout(); fig.savefig("figuras/fig05_fac_facp.png"); plt.show()

r = sm.tsa.acf(z, nlags=24)
print("Autocorrelaciones de la serie diferenciada en rezagos clave:")
for k in [1, 2, 3, 11, 12, 13, 24]:
    print(f"  rezago {k:>2}: {r[k]: .3f}")
print(f"  banda aprox. de 95%: ±{1.96/np.sqrt(len(z)):.3f}")''')

celdas.append(r'''# 10. Identificación: búsqueda en rejilla de modelos SARIMA(p,1,q)(P,1,Q)12
import itertools
filas = []
for p, q, P, Q in itertools.product(range(3), range(3), range(2), range(2)):
    try:
        m = SARIMAX(train, order=(p, 1, q), seasonal_order=(P, 1, Q, 12)).fit(disp=False)
        filas.append({"Modelo": f"({p},1,{q})({P},1,{Q})12", "AIC": m.aic, "BIC": m.bic})
    except Exception:
        pass
rejilla = pd.DataFrame(filas).sort_values("AIC").reset_index(drop=True)
print("Modelos evaluados:", len(rejilla))
print(rejilla.head(8).round(2).to_string(index=False))''')

celdas.append(r'''# 11. Primer candidato: SARIMA(2,1,0)(1,1,1)12 (menor AIC) y revisión de sus residuos
cand1 = SARIMAX(train, order=(2, 1, 0), seasonal_order=(1, 1, 1, 12)).fit(disp=False)
lb1 = acorr_ljungbox(cand1.resid[13:], lags=[6, 12, 24], model_df=4, return_df=True)
print(f"AIC = {cand1.aic:.2f}")
print("Ljung-Box del primer candidato:")
print(lb1.round(4).to_string())
print("\nResiduos más grandes:")
print(cand1.resid[13:].abs().sort_values(ascending=False).head(4).round(4).to_string())''')

celdas.append(r'''# 12. Regresores: intervención por pandemia y efectos de calendario
def regresores(indice):
    X = pd.DataFrame(index=indice)
    X["pulso_mar2020"] = (indice == "2020-03-01").astype(float)   # compras de pánico
    X["escalon_2020"] = (indice >= "2020-03-01").astype(float)    # cambio de nivel
    dias = [pd.date_range(f, f + pd.offsets.MonthEnd(0)) for f in indice]
    cuenta = np.array([[(d.dayofweek == k).sum() for k in range(7)] for d in dias], float)
    for k, nombre in enumerate(["lun", "mar", "mie", "jue", "vie", "sab"]):
        X[nombre] = cuenta[:, k] - cuenta[:, 6]                   # contraste contra domingo
    X["dias_mes"] = cuenta.sum(axis=1) - cuenta.sum(axis=1).mean()
    return X

X_total = regresores(y.index)
X_train, X_test = X_total[:"2023-12"], X_total["2024-01":]
print("Regresores para el primer semestre de 2023:")
print(X_total["2023-01":"2023-06"].round(2).to_string())''')

celdas.append(r'''# 13. Re-identificación con regresores: AIC y Ljung-Box de varios candidatos
filas = []
for (p, d, q), (P, D, Q, s) in [((2,1,0),(1,1,1,12)), ((2,1,0),(0,1,1,12)), ((1,1,1),(0,1,1,12)),
                                ((0,1,1),(0,1,1,12)), ((1,1,1),(1,1,1,12)), ((0,1,1),(1,1,1,12))]:
    m = SARIMAX(train, exog=X_train, order=(p, d, q), seasonal_order=(P, D, Q, s)).fit(disp=False)
    lbp = acorr_ljungbox(m.resid[13:], lags=[12, 24], model_df=p + q + P + Q)["lb_pvalue"].values
    filas.append({"Modelo": f"({p},{d},{q})({P},{D},{Q})12", "Parámetros ARMA": p + q + P + Q,
                  "AIC": m.aic, "BIC": m.bic, "LB p (12)": lbp[0], "LB p (24)": lbp[1]})
candidatos_x = pd.DataFrame(filas).sort_values("BIC").reset_index(drop=True)
print(candidatos_x.round(3).to_string(index=False))''')

celdas.append(r'''# 14. Estimación del modelo elegido: SARIMA(0,1,1)(0,1,1)12 con regresores
orden, orden_est = (0, 1, 1), (0, 1, 1, 12)
ajuste = SARIMAX(train, exog=X_train, order=orden, seasonal_order=orden_est).fit(disp=False)
print(ajuste.summary().tables[0])
print(ajuste.summary().tables[1])''')

celdas.append(r'''# 15. Diagnóstico de residuos
res = ajuste.resid[13:]
lb = acorr_ljungbox(res, lags=[6, 12, 18, 24], model_df=2, return_df=True)
lb.index.name = "Rezago"
print("Prueba de Ljung-Box sobre los residuos:")
print(lb.round(4).to_string())
jb = stats.jarque_bera(res)
print(f"\nJarque-Bera: estadístico = {jb.statistic:.2f}, p = {jb.pvalue:.4f}")
print(f"Curtosis: {stats.kurtosis(res):.2f} | Asimetría: {stats.skew(res):.2f}")
print(f"Media de residuos: {res.mean():.5f} | Desv. estándar: {res.std():.5f}")
print("Residuos más grandes (en valor absoluto):")
print(res.abs().sort_values(ascending=False).head(4).round(4).to_string())

fig, axes = plt.subplots(2, 2, figsize=(9.5, 6))
axes[0, 0].plot(res, color=GRIS, lw=0.8); axes[0, 0].axhline(0, color="#333", lw=0.7)
axes[0, 0].set_title("Residuos en el tiempo")
axes[0, 1].hist(res, bins=35, color=AZUL, edgecolor="white", density=True)
xs = np.linspace(res.min(), res.max(), 200)
axes[0, 1].plot(xs, stats.norm.pdf(xs, res.mean(), res.std()), color=NARANJA)
axes[0, 1].set_title("Histograma y curva normal")
plot_acf(res, lags=36, ax=axes[1, 0], color=AZUL, vlines_kwargs={"colors": AZUL})
axes[1, 0].set_title("FAC de los residuos")
sm.qqplot(res, line="s", ax=axes[1, 1], markerfacecolor=AZUL, markeredgecolor=AZUL, ms=3)
axes[1, 1].set_title("Gráfica Q-Q")
fig.tight_layout(); fig.savefig("figuras/fig06_residuos.png"); plt.show()''')

celdas.append(r'''# 16. Pronóstico dentro de la muestra: estático (un paso) vs dinámico
inicio_din = "2019-01-01"
pred_est = ajuste.get_prediction(start="2015-01-01", dynamic=False)
pred_din = ajuste.get_prediction(start="2015-01-01", dynamic=inicio_din)
real = np.exp(train["2015-01":])
est = np.exp(pred_est.predicted_mean)
din = np.exp(pred_din.predicted_mean)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(real, color=GRIS, lw=1.8, label="Observado")
ax.plot(est, color=AZUL, lw=1.3, label="Estático (un paso adelante)")
ax.plot(din["2019":], color=NARANJA, lw=1.3, ls="--", label="Dinámico desde 2019-01")
ax.axvline(pd.Timestamp(inicio_din), color="#999", lw=0.8, ls=":")
ax.set_title("Pronósticos dentro de la muestra"); ax.set_ylabel("Millones de USD")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig("figuras/fig07_estatico_dinamico.png"); plt.show()

def metricas(r, p):
    e = r - p
    return {"MAE": np.mean(np.abs(e)), "RMSE": np.sqrt(np.mean(e**2)),
            "MAPE (%)": np.mean(np.abs(e / r)) * 100}
ventana = slice("2019-01", "2023-12")
comp = pd.DataFrame({"Estático": metricas(real[ventana], est[ventana]),
                     "Dinámico": metricas(real[ventana], din[ventana])}).T
print("Errores 2019-2023 (dentro de la muestra):")
print(comp.round(2).to_string())''')

celdas.append(r'''# 17. Pronóstico fuera de la muestra: dinámico (multipaso) y estático (un paso)
h = len(test)
real_test = np.exp(test)

# Dinámico: desde dic-2023 se pronostican los 33 meses sin ver datos nuevos
fc = ajuste.get_forecast(steps=h, exog=X_test)
dinamico = np.exp(fc.predicted_mean)
ic = np.exp(fc.conf_int(alpha=0.05))

# Estático: mismos parámetros, pero cada mes se pronostica con el dato real anterior
filtrado = ajuste.apply(y, exog=X_total, refit=False)
estatico = np.exp(filtrado.get_prediction(start=test.index[0]).predicted_mean)

# Modelos de referencia
hw = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12,
                          damped_trend=True).fit()
hw_fc = np.exp(hw.forecast(h))
naive = pd.Series(np.tile(np.exp(train[-12:]).values, h // 12 + 1)[:h], index=test.index)

fig, ax = plt.subplots(figsize=(9, 3.9))
ax.plot(np.exp(train["2021":]), color=GRIS, lw=1.5, label="Entrenamiento")
ax.plot(real_test, color="#1b1b1b", lw=1.8, label="Real (prueba)")
ax.fill_between(ic.index, ic.iloc[:, 0], ic.iloc[:, 1], color=AZUL, alpha=0.13, label="IC 95% dinámico")
ax.plot(dinamico, color=AZUL, lw=1.5, label="SARIMA dinámico")
ax.plot(estatico, color=NARANJA, lw=1.4, ls="--", label="SARIMA estático")
ax.plot(naive, color=VERDE, lw=1.2, ls=":", label="Ingenuo estacional")
ax.set_title("Pronóstico fuera de la muestra (prueba 2024-2026)"); ax.set_ylabel("Millones de USD")
ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=8.5)
fig.tight_layout(); fig.savefig("figuras/fig08_fuera_muestra.png"); plt.show()''')

celdas.append(r'''# 18. Evaluación fuera de la muestra: MAE, RMSE, MAPE, MASE y cobertura
# MASE: se escala con el error del método ingenuo estacional en entrenamiento
escala = np.mean(np.abs(np.exp(train).values[12:] - np.exp(train).values[:-12]))
def evaluar(r, p):
    e = r - p
    return {"MAE": np.mean(np.abs(e)), "RMSE": np.sqrt(np.mean(e**2)),
            "MAPE (%)": np.mean(np.abs(e / r)) * 100, "MASE": np.mean(np.abs(e)) / escala}

candidatos = {"SARIMA dinámico": dinamico, "SARIMA estático": estatico,
              "Holt-Winters amort.": hw_fc, "Ingenuo estacional": naive}
for etiqueta, corte in [("Horizonte de 12 meses (2024)", slice("2024-01", "2024-12")),
                        ("Horizonte completo (33 meses)", slice(None))]:
    t = pd.DataFrame({k: evaluar(real_test[corte], v[corte]) for k, v in candidatos.items()}).T
    print(etiqueta); print(t.round(3).to_string()); print()
dentro = ((real_test >= ic.iloc[:, 0]) & (real_test <= ic.iloc[:, 1])).mean() * 100
print(f"Cobertura del IC 95% del pronóstico dinámico: {dentro:.1f}% de los meses")
sesgo = (real_test - dinamico).mean()
print(f"Error medio (real - pronóstico) del SARIMA dinámico: {sesgo:.1f} millones de USD")''')

celdas.append(r'''# 19. Validación cruzada con origen móvil (12 pasos, re-estimando cada año)
origenes = pd.date_range("2015-12-01", "2023-12-01", freq="12MS")
errores = []
for o in origenes:
    tr = y[:o]
    va = y[o + pd.offsets.MonthBegin(1): o + pd.offsets.MonthBegin(12)]
    m = SARIMAX(tr, exog=X_total[:o], order=orden, seasonal_order=orden_est).fit(disp=False)
    p = np.exp(m.forecast(len(va), exog=X_total.loc[va.index])); r_ = np.exp(va)
    ing = np.exp(tr[-12:]).values[:len(va)]
    errores.append({"Origen": o.strftime("%Y-%m"), "Meses": len(va),
                    "MAPE SARIMA (%)": np.mean(np.abs((r_.values - p.values) / r_.values)) * 100,
                    "MAPE ingenuo (%)": np.mean(np.abs((r_.values - ing) / r_.values)) * 100})
cv = pd.DataFrame(errores)
print(cv.round(2).to_string(index=False))
print(f"\nMAPE promedio SARIMA:  {cv['MAPE SARIMA (%)'].mean():.2f}%")
print(f"MAPE promedio ingenuo: {cv['MAPE ingenuo (%)'].mean():.2f}%")''')

celdas.append(r'''# 20. Modelo final con toda la información y pronóstico a 15 meses
final = SARIMAX(y, exog=X_total, order=orden, seasonal_order=orden_est).fit(disp=False)
fechas_fut = pd.date_range("2026-10-01", periods=15, freq="MS")
fut = final.get_forecast(15, exog=regresores(fechas_fut))
fut_m = np.exp(fut.predicted_mean); fut_ic = np.exp(fut.conf_int())

fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(serie["2019":], color=GRIS, lw=1.5, label="Observado")
ax.fill_between(fut_ic.index, fut_ic.iloc[:, 0], fut_ic.iloc[:, 1], color=AZUL, alpha=0.15, label="IC 95%")
ax.plot(fut_m, color=AZUL, lw=1.6, label="Pronóstico")
ax.set_title("Pronóstico a 15 meses (oct-2026 a dic-2027)"); ax.set_ylabel("Millones de USD")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig("figuras/fig09_pronostico_final.png"); plt.show()

salida = pd.DataFrame({"Pronóstico": fut_m.round(0), "Lím. inf.": fut_ic.iloc[:, 0].round(0),
                       "Lím. sup.": fut_ic.iloc[:, 1].round(0)})
salida.index = salida.index.strftime("%Y-%m")
print(salida.to_string())''')

nb = nbf.v4.new_notebook()
nb.cells = [nbf.v4.new_markdown_cell("# Caso práctico: ventas de licorerías en EE. UU.\nAnálisis de series de tiempo con metodología Box-Jenkins.")]
nb.cells += [nbf.v4.new_code_cell(c) for c in celdas]
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
NotebookClient(nb, timeout=900, kernel_name="python3").execute()
nbf.write(nb, "caso_series_de_tiempo.ipynb")

salidas = []
for c in nb.cells[1:]:
    txt = "".join(o.get("text", "") for o in c.outputs if o.output_type == "stream")
    for o in c.outputs:
        if o.output_type == "error":
            txt += "\nERROR: " + o.ename + ": " + o.evalue
    salidas.append({"codigo": c.source, "salida": txt, "n": c.execution_count})
json.dump(salidas, open("salidas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
