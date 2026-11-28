"""
Equipos de un proyecto (Sprint 10).

Un proyecto puede tener uno o varios equipos de estudiantes. Los miembros ven el proyecto y
trabajan en él (historias, reevaluaciones), pero no lo administran. Crear equipos y
agregar o quitar miembros es de quien administra el proyecto (ver app.api.permisos).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, get_db
from app.api.permisos import proyecto_para_administrar, proyecto_visible
from app.core.sanitizer import sanitize_text
from app.models.team import Team, TeamMember
from app.models.user import User, UserRole

router = APIRouter(tags=["equipos"])


class EquipoCrear(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class MiembroAgregar(BaseModel):
    email: EmailStr


class MiembroOut(BaseModel):
    user_id: int
    full_name: str
    email: str


class EquipoOut(BaseModel):
    id: int
    project_id: int
    name: str
    members: list[MiembroOut]


def _out(team: Team) -> EquipoOut:
    return EquipoOut(
        id=team.id,
        project_id=team.project_id,
        name=team.name,
        members=[
            MiembroOut(user_id=m.user.id, full_name=m.user.full_name, email=m.user.email)
            for m in sorted(team.members, key=lambda m: m.user.full_name.lower())
        ],
    )


def _equipo_para_administrar(db: Session, team_id: int, user: User) -> Team:
    team = db.get(Team, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Equipo no encontrado.")
    proyecto_para_administrar(db, team.project_id, user)
    return team


@router.get(
    "/projects/{project_id}/teams",
    response_model=list[EquipoOut],
    summary="Equipos del proyecto y sus miembros",
)
def listar_equipos(
    project_id: int, current_user: CurrentUser, db: Session = Depends(get_db)
) -> list[EquipoOut]:
    project = proyecto_visible(db, project_id, current_user)
    return [_out(t) for t in sorted(project.teams, key=lambda t: t.id)]


@router.post(
    "/projects/{project_id}/teams",
    response_model=EquipoOut,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un equipo en el proyecto",
)
def crear_equipo(
    project_id: int, body: EquipoCrear, current_user: CurrentUser, db: Session = Depends(get_db)
) -> EquipoOut:
    project = proyecto_para_administrar(db, project_id, current_user)
    nombre = sanitize_text(body.name).strip()
    if not nombre:
        raise HTTPException(status_code=422, detail="El equipo necesita un nombre.")
    if any(t.name.lower() == nombre.lower() for t in project.teams):
        raise HTTPException(status_code=409, detail="Ya existe un equipo con ese nombre.")
    team = Team(name=nombre, project_id=project.id)
    db.add(team)
    db.commit()
    db.refresh(team)
    return _out(team)


@router.delete(
    "/teams/{team_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un equipo (sus miembros pierden el acceso que les daba)",
)
def eliminar_equipo(
    team_id: int, current_user: CurrentUser, db: Session = Depends(get_db)
) -> Response:
    team = _equipo_para_administrar(db, team_id, current_user)
    db.delete(team)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/teams/{team_id}/members",
    response_model=EquipoOut,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar un estudiante al equipo por su correo",
)
def agregar_miembro(
    team_id: int, body: MiembroAgregar, current_user: CurrentUser, db: Session = Depends(get_db)
) -> EquipoOut:
    team = _equipo_para_administrar(db, team_id, current_user)
    usuario = db.query(User).filter(func.lower(User.email) == body.email.lower().strip()).first()
    if usuario is None or not usuario.is_active or usuario.role != UserRole.ESTUDIANTE:
        raise HTTPException(
            status_code=404,
            detail="No hay un estudiante activo registrado con ese correo.",
        )
    if any(m.user_id == usuario.id for m in team.members):
        raise HTTPException(status_code=409, detail="Ese estudiante ya está en el equipo.")
    db.add(TeamMember(team_id=team.id, user_id=usuario.id))
    db.commit()
    db.refresh(team)
    return _out(team)


@router.delete(
    "/teams/{team_id}/members/{user_id}",
    response_model=EquipoOut,
    summary="Quitar a un estudiante del equipo",
)
def quitar_miembro(
    team_id: int, user_id: int, current_user: CurrentUser, db: Session = Depends(get_db)
) -> EquipoOut:
    team = _equipo_para_administrar(db, team_id, current_user)
    miembro = next((m for m in team.members if m.user_id == user_id), None)
    if miembro is None:
        raise HTTPException(status_code=404, detail="Ese estudiante no está en el equipo.")
    db.delete(miembro)
    db.commit()
    db.refresh(team)
    return _out(team)
