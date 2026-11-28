"""
Administración de la rúbrica (Sprint 10): solo el rol ADMIN.

Permite ver la rúbrica activa, cambiar entre las versiones calibradas y apagar o encender
reglas. Los topes y los pesos no se editan: provienen de la calibración.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_role
from app.models.rubric_config import RubricChange
from app.models.user import User, UserRole
from app.nlp import evaluator
from app.services import rubrica_config

router = APIRouter(prefix="/admin/rubrica", tags=["administración de la rúbrica"])
SoloAdmin = Annotated[User, require_role(UserRole.ADMIN)]


class CambioVersion(BaseModel):
    archivo: str = Field(..., max_length=64)


class CambioRegla(BaseModel):
    activa: bool


def _estado(db: Session) -> dict:
    archivo, _ = evaluator.configuracion_rubrica()
    activa = evaluator.get_rubrica()
    versiones = []
    for nombre in evaluator.RUBRICAS_SELECCIONABLES:
        r = evaluator.cargar_rubrica(nombre)
        versiones.append(
            {
                "archivo": nombre,
                "version": str(r.get("version", "")),
                "agregacion": r.get("agregacion", "descuentos"),
                "activa": nombre == archivo,
            }
        )
    cambios = (
        db.query(RubricChange).order_by(RubricChange.created_at.desc(), RubricChange.id.desc())
    ).limit(30)
    return {
        "archivo_activo": archivo,
        "version_activa": activa["version"],
        "reglas_desactivadas": activa["reglas_desactivadas"],
        "versiones": versiones,
        "dimensiones": [
            {
                "dimension": nombre,
                "descripcion": info.get("descripcion", ""),
                "peso": info["peso"],
                "reglas": [
                    {
                        "id": r["id"],
                        "nombre": r["nombre"],
                        "descripcion": r.get("descripcion", ""),
                        "severidad": r["severidad"],
                        "activa": not r.get("desactivada", False),
                        "protegida": evaluator.regla_protegida(r["id"]),
                    }
                    for r in info["reglas"]
                ],
            }
            for nombre, info in activa["dimensiones"].items()
        ],
        "cambios": [
            {
                "fecha": c.created_at.isoformat(),
                "accion": c.accion,
                "detalle": c.detalle,
                "usuario": c.user.full_name if c.user else None,
            }
            for c in cambios
        ],
    }


@router.get("", summary="Rúbrica activa, versiones disponibles y bitácora de cambios")
def ver_rubrica(_: SoloAdmin, db: Session = Depends(get_db)) -> dict:
    return _estado(db)


@router.put("/version", summary="Activar otra versión calibrada de la rúbrica")
def cambiar_version(body: CambioVersion, admin: SoloAdmin, db: Session = Depends(get_db)) -> dict:
    if body.archivo not in evaluator.RUBRICAS_SELECCIONABLES:
        raise HTTPException(
            status_code=422,
            detail=f"Versión no disponible. Opciones: {', '.join(evaluator.RUBRICAS_SELECCIONABLES)}",
        )
    rubrica_config.activar_version(db, admin, body.archivo)
    return _estado(db)


@router.put("/reglas/{regla_id}", summary="Encender o apagar una regla de la rúbrica activa")
def cambiar_regla(
    regla_id: str, body: CambioRegla, admin: SoloAdmin, db: Session = Depends(get_db)
) -> dict:
    try:
        rubrica_config.cambiar_regla(db, admin, regla_id.upper(), body.activa)
    except KeyError:
        raise HTTPException(
            status_code=404, detail="La regla no existe en la rúbrica activa."
        ) from None
    except PermissionError:
        raise HTTPException(
            status_code=422,
            detail="Las reglas de seguridad y de texto sin sentido no se pueden apagar.",
        ) from None
    return _estado(db)
