"""
Calcula el acuerdo entre el evaluador automático y los docentes expertos (OE4).

Entrada: clave_privada.xlsx y las planillas diligenciadas, nombradas D1.xlsx, D2.xlsx, …
Salida: un reporte en pantalla y en acuerdo_resultados.txt con, para cada docente y para el
promedio de los docentes:
  - kappa ponderado cuadrático de las bandas (motor frente a docente),
  - coeficiente de correlación intraclase de acuerdo absoluto, CCI(2,1), de los puntajes,
  - error absoluto medio (MAE) en puntos,
y el CCI entre docentes. Muestra además el mayor desacuerdo para comentarlo en el capítulo 5.

Uso: python calcular_acuerdo.py D1.xlsx D2.xlsx [D3.xlsx]
"""

from __future__ import annotations

import statistics as st
import sys
from pathlib import Path

from openpyxl import load_workbook

AQUI = Path(__file__).resolve().parent
BANDAS = ("Rechazada", "Requiere revisión", "Aprobada")  # orden ordinal


def leer_clave() -> dict[str, dict]:
    ws = load_workbook(AQUI / "clave_privada.xlsx").active
    filas = list(ws.iter_rows(min_row=2, values_only=True))
    return {
        f[0]: {
            "id": f[1],
            "titulo": f[2],
            "ref": float(f[3]),
            "motor": float(f[5]),
            "banda_motor": f[6],
        }
        for f in filas
    }


def leer_docente(ruta: Path) -> dict[str, dict]:
    ws = load_workbook(ruta)["Valoración"]
    out = {}
    for cod, _hu, _ca, puntaje, banda, debil, coment in ws.iter_rows(
        min_row=2, values_only=True
    ):
        if cod and puntaje is not None and banda in BANDAS:
            out[cod] = {
                "puntaje": float(puntaje),
                "banda": banda,
                "debil": debil,
                "coment": coment,
            }
    return out


def kappa_ponderado(a: list[str], b: list[str]) -> float:
    k = len(BANDAS)
    idx = {c: i for i, c in enumerate(BANDAS)}
    n = len(a)
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[idx[x]][idx[y]] += 1
    fa = [sum(obs[i]) for i in range(k)]
    fb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[((i - j) ** 2) / ((k - 1) ** 2) for j in range(k)] for i in range(k)]
    num = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    den = sum(w[i][j] * fa[i] * fb[j] / n for i in range(k) for j in range(k))
    return 1 - num / den if den else float("nan")


def cci_2_1(matriz: list[list[float]]) -> float:
    """CCI(2,1) de acuerdo absoluto (Shrout y Fleiss): sujetos en filas, evaluadores en columnas."""
    n, k = len(matriz), len(matriz[0])
    gm = st.mean(v for fila in matriz for v in fila)
    medias_f = [st.mean(f) for f in matriz]
    medias_c = [st.mean(matriz[i][j] for i in range(n)) for j in range(k)]
    ssr = k * sum((m - gm) ** 2 for m in medias_f)
    ssc = n * sum((m - gm) ** 2 for m in medias_c)
    sst = sum((v - gm) ** 2 for fila in matriz for v in fila)
    sse = sst - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def banda(p: float) -> str:
    return "Aprobada" if p >= 80 else ("Requiere revisión" if p >= 60 else "Rechazada")


def main() -> None:
    rutas = [Path(p) for p in sys.argv[1:]]
    if not rutas:
        sys.exit(__doc__)
    clave = leer_clave()
    docentes = {r.stem: leer_docente(r) for r in rutas}
    comunes = sorted(set(clave).intersection(*[set(d) for d in docentes.values()]))
    lineas = [
        f"Historias valoradas por todos los docentes: {len(comunes)} de {len(clave)}",
        "",
    ]

    def bloque(nombre: str, puntajes: list[float], bandas: list[str]) -> None:
        motor = [clave[c]["motor"] for c in comunes]
        lineas.append(
            f"{nombre:<18} kappa ponderado={kappa_ponderado([banda(m) for m in motor], bandas):.3f}  "
            f"CCI(2,1)={cci_2_1([[m, p] for m, p in zip(motor, puntajes)]):.3f}  "
            f"MAE={st.mean(abs(m - p) for m, p in zip(motor, puntajes)):.2f} puntos  "
            f"bandas iguales={sum(banda(m) == b for m, b in zip(motor, bandas))}/{len(comunes)}"
        )

    for nombre, d in docentes.items():
        bloque(
            f"Motor vs {nombre}",
            [d[c]["puntaje"] for c in comunes],
            [d[c]["banda"] for c in comunes],
        )
    prom = [st.mean(d[c]["puntaje"] for d in docentes.values()) for c in comunes]
    bloque("Motor vs promedio", prom, [banda(p) for p in prom])
    if len(docentes) > 1:
        m = [[d[c]["puntaje"] for d in docentes.values()] for c in comunes]
        lineas.append(f"\nCCI(2,1) entre docentes: {cci_2_1(m):.3f}")
    ref = [clave[c]["ref"] for c in comunes]
    lineas.append(
        f"Referencia del corpus vs promedio docente: MAE={st.mean(abs(r - p) for r, p in zip(ref, prom)):.2f} puntos"
    )

    peor = max(comunes, key=lambda c: abs(clave[c]["motor"] - prom[comunes.index(c)]))
    i = comunes.index(peor)
    lineas += [
        "",
        f"Mayor desacuerdo: {peor} ({clave[peor]['id']}, {clave[peor]['titulo']})",
        f"  motor {clave[peor]['motor']:.1f} ({clave[peor]['banda_motor']}), "
        f"promedio docente {prom[i]:.1f} ({banda(prom[i])})",
    ]
    for nombre, d in docentes.items():
        lineas.append(
            f"  {nombre}: {d[peor]['puntaje']:.0f}, más débil: {d[peor]['debil']}, «{d[peor]['coment'] or ''}»"
        )
    texto = "\n".join(lineas)
    print(texto)
    (AQUI / "acuerdo_resultados.txt").write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
