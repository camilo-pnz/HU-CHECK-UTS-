"""
Prepara la valoración experta del OE4 (comentario 148 de la directora).

Toma 50 de las 60 historias de prueba del corpus v2 (las que no se usaron para ajustar la
rúbrica), estratificadas por la banda de referencia, y genera:

  planilla_docente.xlsx  Una copia por docente. Solo trae la historia y sus criterios: el
                         docente valora sin ver la salida del motor ni la etiqueta.
  clave_privada.xlsx     Para los autores: código, id del corpus, puntaje y banda del motor
                         (versión instalada) y etiqueta de referencia. No se entrega a los docentes.

Uso (desde backend/, con el entorno activado):
    python ../docs/validacion_expertos/crear_planillas.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "backend" / "scripts"))
sys.path.insert(0, str(AQUI.parents[1] / "backend"))

import calibrar_rubrica as cal  # noqa: E402

N_MUESTRA = 50
SEMILLA = 2026
BANDAS = ("Aprobada", "Requiere revisión", "Rechazada")


def banda(p: float) -> str:
    return BANDAS[0] if p >= 80 else (BANDAS[1] if p >= 60 else BANDAS[2])


def muestra(filas: list[dict]) -> list[dict]:
    """50 historias estratificadas por la banda de referencia (proporcional, mínimo 5 por banda)."""
    por_banda = {b: [f for f in filas if banda(f["gt"]) == b] for b in BANDAS}
    rnd = random.Random(SEMILLA)
    cuota = {
        b: max(5, round(N_MUESTRA * len(v) / len(filas))) for b, v in por_banda.items()
    }
    while sum(cuota.values()) > N_MUESTRA:
        mayor = max(cuota, key=lambda b: cuota[b])
        cuota[mayor] -= 1
    elegidas = []
    for b, v in por_banda.items():
        elegidas += rnd.sample(v, min(cuota[b], len(v)))
    rnd.shuffle(elegidas)
    return elegidas


def planilla_docente(elegidas: list[dict], items: dict) -> None:
    wb = Workbook()
    ins = wb.active
    ins.title = "Instrucciones"
    texto = [
        "Valoración experta de historias de usuario. HU-CHECK UTS (trabajo de grado UTS)",
        "",
        "Gracias por participar. Su valoración es voluntaria y servirá para comparar el evaluador",
        "automático con el criterio de docentes. No registre su nombre en esta hoja; los autores",
        "le asignarán un código (D1, D2, D3).",
        "",
        "Cómo valorar:",
        "1. Lea cada historia y sus criterios de aceptación en la hoja «Valoración».",
        "2. Asigne un puntaje de 0 a 100 según la calidad de la historia para desarrollarla y probarla.",
        "3. Elija la banda: Aprobada (80 a 100), Requiere revisión (60 a 79) o Rechazada (menos de 60).",
        "4. Indique la dimensión más débil y, si quiere, un comentario breve.",
        "5. No use HU-CHECK UTS ni otra herramienta mientras valora: lo que se busca es su criterio.",
        "",
        "Dimensiones (alineadas con INVEST):",
        "  Estructura: rol, acción y beneficio presentes y en orden.",
        "  Claridad: términos precisos, sin vaguedad ni ambigüedad.",
        "  Atomicidad: una sola funcionalidad por historia.",
        "  Estimabilidad: alcance acotado, sin dependencias ocultas.",
        "  Criterios de aceptación: escenarios observables, con datos y relacionados con la historia.",
        "",
        "Las 50 historias son sintéticas (no contienen datos de personas reales).",
    ]
    for i, t in enumerate(texto, start=1):
        ins.cell(row=i, column=1, value=t)
    ins["A1"].font = Font(bold=True, size=12)
    ins.column_dimensions["A"].width = 100

    ws = wb.create_sheet("Valoración")
    enc = [
        "Código",
        "Historia de usuario",
        "Criterios de aceptación",
        "Puntaje (0 a 100)",
        "Banda",
        "Dimensión más débil",
        "Comentario",
    ]
    ws.append(enc)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E3D")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for k, f in enumerate(elegidas, start=1):
        it = items[f["id"]]
        ws.append(
            [
                f"H{k:02d}",
                it["hu"],
                (it.get("ca") or "").strip() or "(sin criterios)",
                None,
                None,
                None,
                None,
            ]
        )
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for col, w in zip("ABCDEFG", (8, 60, 60, 12, 18, 22, 30)):
        ws.column_dimensions[col].width = w
    ultima = len(elegidas) + 1
    dv_p = DataValidation(
        type="whole",
        operator="between",
        formula1="0",
        formula2="100",
        showErrorMessage=True,
        error="Escriba un número entero de 0 a 100.",
    )
    dv_b = DataValidation(type="list", formula1='"' + ",".join(BANDAS) + '"')
    dv_d = DataValidation(
        type="list",
        formula1='"Estructura,Claridad,Atomicidad,Estimabilidad,Criterios de aceptación,Ninguna"',
    )
    for dv, col in ((dv_p, "D"), (dv_b, "E"), (dv_d, "F")):
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{ultima}")
    ws.freeze_panes = "B2"
    wb.save(AQUI / "planilla_docente.xlsx")


def clave(elegidas: list[dict], filas_motor: dict) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Clave"
    ws.append(
        [
            "Código",
            "Id corpus",
            "Título",
            "Referencia (0-100)",
            "Banda referencia",
            "Motor (0-100)",
            "Banda motor",
            "Reglas del motor",
        ]
    )
    for k, f in enumerate(elegidas, start=1):
        m = filas_motor[f["id"]]
        ws.append(
            [
                f"H{k:02d}",
                f["id"],
                f["titulo"],
                f["gt"],
                banda(f["gt"]),
                m["pred"],
                banda(m["pred"]),
                ", ".join(m["reglas"]),
            ]
        )
    wb.save(AQUI / "clave_privada.xlsx")


def main() -> None:
    prueba = cal.conjuntos()["test_v2"]
    items = {it["_id"]: it for it in prueba}
    filas = cal.evaluar_dataset(prueba, "rubrica_v3.yml")
    elegidas = muestra(filas)
    planilla_docente(elegidas, items)
    clave(elegidas, {f["id"]: f for f in filas})
    from collections import Counter

    print(len(elegidas), "historias:", dict(Counter(banda(f["gt"]) for f in elegidas)))
    print("Generados planilla_docente.xlsx y clave_privada.xlsx en", AQUI)


if __name__ == "__main__":
    main()
