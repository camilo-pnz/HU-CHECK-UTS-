"""
Administración de la rúbrica activa (Sprint 10, opción A).

El administrador puede elegir qué versión calibrada de la rúbrica está activa y apagar o
encender reglas. No puede editar topes ni pesos: esos valores vienen de la calibración con
el Gold Standard (ver docs/DOCUMENTACION_TECNICA.md). Cada cambio queda en la bitácora rubric_changes.
"""

from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.models.rubric_config import RubricChange, RubricSetting
from app.models.user import User
from app.nlp import evaluator

log = logging.getLogger(__name__)
_FILA = 1


def cargar_desde_bd(db: Session) -> None:
    """Aplica al proceso la configuración guardada (al arrancar). Sin fila: la de fábrica."""
    fila = db.get(RubricSetting, _FILA)
    if fila is None:
        return
    try:
        evaluator.configurar_rubrica(fila.archivo, set(fila.reglas_desactivadas or []))
    except ValueError:
        log.warning("Rúbrica guardada no válida (%s); se mantiene la de fábrica.", fila.archivo)


def _guardar(db: Session, usuario: User, accion: str, detalle: str) -> None:
    archivo, desactivadas = evaluator.configuracion_rubrica()
    fila = db.get(RubricSetting, _FILA)
    if fila is None:
        fila = RubricSetting(id=_FILA, archivo=archivo, reglas_desactivadas=[])
        db.add(fila)
    fila.archivo = archivo
    fila.reglas_desactivadas = sorted(desactivadas)
    fila.updated_by_id = usuario.id
    db.add(RubricChange(accion=accion, detalle=detalle, user_id=usuario.id))
    db.commit()


def ids_de_reglas(archivo: str) -> set[str]:
    rubrica = evaluator.cargar_rubrica(archivo)
    return {r["id"] for info in rubrica["dimensiones"].values() for r in info["reglas"]}


def activar_version(db: Session, usuario: User, archivo: str) -> None:
    """Cambia la rúbrica activa; las reglas apagadas que no existan en la nueva se descartan."""
    anterior, desactivadas = evaluator.configuracion_rubrica()
    if archivo == anterior:
        return
    vigentes = desactivadas & ids_de_reglas(archivo)
    evaluator.configurar_rubrica(archivo, vigentes)
    version = evaluator.cargar_rubrica(archivo).get("version", "")
    _guardar(db, usuario, "VERSION", f"Rúbrica activa: {anterior} → {archivo} (v{version})")


def cambiar_regla(db: Session, usuario: User, regla_id: str, activa: bool) -> None:
    archivo, desactivadas = evaluator.configuracion_rubrica()
    if regla_id not in ids_de_reglas(archivo):
        raise KeyError(regla_id)
    if evaluator.regla_protegida(regla_id):
        raise PermissionError(regla_id)
    if activa == (regla_id not in desactivadas):
        return
    nuevas = set(desactivadas) - {regla_id} if activa else set(desactivadas) | {regla_id}
    evaluator.configurar_rubrica(archivo, nuevas)
    _guardar(
        db,
        usuario,
        "REGLA_ACTIVADA" if activa else "REGLA_DESACTIVADA",
        f"Regla {regla_id} {'encendida' if activa else 'apagada'} en {archivo}",
    )
