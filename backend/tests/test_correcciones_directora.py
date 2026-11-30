"""
Correcciones pedidas por la directora tras probar la versión publicada (30/11/2026):
coherencia entre la historia y sus criterios (CA018/CA019), sugerencias que pasan el
propio motor y mínimo de contraseña igual en el formulario y en el servidor.
"""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.nlp.evaluator import evaluate

client = TestClient(app)

HU_EXCEL = (
    "Como docente quiero descargar en Excel las notas del primer corte "
    "para registrarlas en el sistema académico."
)
CA_EXPORTA = (
    "Dado que el curso ISW-301 tiene notas registradas del primer corte\n"
    "Cuando el docente descarga el reporte\n"
    "Entonces recibe un archivo .xlsx con la nota del primer corte de los 32 estudiantes"
)
CA_BLOQUEO = (
    "Dado que el usuario falló tres intentos de inicio de sesión\n"
    "Cuando intenta ingresar por cuarta vez\n"
    "Entonces la cuenta queda bloqueada durante 15 minutos"
)


def _reglas(resultado: dict) -> set[str]:
    return {h["id_regla"] for h in resultado["hallazgos"]}


def test_criterio_de_otra_funcionalidad_no_aprueba() -> None:
    """El caso de la directora: exportar notas con un criterio de bloqueo obtenía 100/100."""
    r = evaluate(HU_EXCEL, [CA_BLOQUEO])
    assert "CA018" in _reglas(r)
    assert r["score_global"] < 80
    assert r["banda"] != "Aprobada"


def test_criterio_que_comprueba_la_exportacion_no_alerta() -> None:
    r = evaluate(HU_EXCEL, [CA_EXPORTA])
    assert not _reglas(r) & {"CA018", "CA019"}
    assert r["score_global"] == 100


def test_un_criterio_ajeno_entre_varios_se_senala() -> None:
    r = evaluate(HU_EXCEL, [CA_EXPORTA, CA_BLOQUEO])
    assert "CA019" in _reglas(r)
    assert "CA018" not in _reglas(r)


def test_tolera_kiero_y_siglas() -> None:
    """Historias del corpus que no deben marcarse: «kiero» y siglas como MP o DP."""
    hu = "Como jefe de beneficio quiero programar el MP de la DP cada 300 h de uso"
    ca = (
        "Dado que la DP 2 lleva 290 h de uso desde el ultimo MP\n"
        "Cuando registro 12 h mas de uso de la DP 2\n"
        "Entonces el sistema crea la orden de MP de la DP 2 con fecha de hoy"
    )
    assert not _reglas(evaluate(hu, [ca])) & {"CA018", "CA019"}
    hu2 = "Como cirujano general kiero consultar en que va cada muestra que mande a patologia"
    ca2 = (
        "Dado que la muestra B-2026-1190 está en lectura\n"
        "Cuando el cirujano consulta sus muestras enviadas\n"
        'Entonces ve la muestra B-2026-1190 con estado "En proceso"'
    )
    assert not _reglas(evaluate(hu2, [ca2])) & {"CA018", "CA019"}


def test_sugerencias_pasan_el_propio_motor() -> None:
    """Ninguna sugerencia de criterio dispara CA009 ni deja corchetes de plantilla."""
    historias = [
        ("Como estudiante quiero descargar rápido mis notas y consultar mi horario", None),
        ("quiero ver las notas del semestre", None),
        (HU_EXCEL, ["El sistema debe exportar las notas"]),
        (HU_EXCEL, None),
    ]
    for hu, cas in historias:
        r = evaluate(hu, cas)
        for sug in r["sugerencias_plantilla"]:
            assert "[" not in sug["texto_sugerido"], sug
            if sug["accion"] in ("AGREGAR_CRITERIO", "REEMPLAZAR_CRITERIO"):
                assert "CA009" not in _reglas(evaluate(hu, [sug["texto_sugerido"]])), sug
            if sug["accion"] == "REEMPLAZAR_HISTORIA":
                assert evaluate(sug["texto_sugerido"], cas)["score_global"] > r["score_global"]


def test_titulo_de_plantilla_claro() -> None:
    r = evaluate("Como estudiante para conocer mi promedio quiero ver mis notas", None)
    titulos = [s["titulo"] for s in r["sugerencias_plantilla"]]
    assert not any("Concur" in t or "Canónica" in t for t in titulos)


def test_contrasena_minima_de_8_en_el_servidor() -> None:
    datos = {
        "email": f"min8-{uuid.uuid4().hex[:8]}@correo.com",
        "full_name": "Prueba Mínimo",
        "password": "abc1234",  # 7 caracteres
    }
    assert client.post("/api/v1/auth/register", json=datos).status_code == 422
    datos["password"] = "abc12345"
    assert client.post("/api/v1/auth/register", json=datos).status_code in (200, 201)
