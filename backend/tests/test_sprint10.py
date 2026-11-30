"""
tests/test_sprint10.py — Sprint 10: cierre del alcance del F-DC-124.

Cubre:
  - Equipos: CRUD, permisos (administra el dueño o el docente) y acceso de los miembros.
  - Decisión humana sobre historias parecidas: registro, reemplazo, deshacer y permisos.
  - Administración de la rúbrica: solo ADMIN, cambio de versión, apagar reglas y bitácora.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash
from app.db.session import SessionLocal
from app.main import app
from app.models.project import Project, ProjectStatus
from app.models.user import User, UserRole
from app.nlp import evaluator
from app.nlp.evaluator import evaluate

client = TestClient(app)

HU_A = "Como estudiante quiero consultar mis calificaciones del semestre para conocer mi promedio."
HU_B = "Como estudiante quiero ver las calificaciones del semestre para saber mi promedio."


def _usuario(db: Session, email: str, nombre: str, rol: UserRole) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            hashed_password=get_password_hash("Pass123!"),
            full_name=nombre,
            role=rol,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture(scope="module")
def db() -> Iterator[Session]:
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture(scope="module")
def actores(db: Session) -> dict[str, User]:
    return {
        "docente": _usuario(db, "docente.s10@correo.uts.edu.co", "Docente S10", UserRole.DOCENTE),
        "dueno": _usuario(db, "dueno.s10@correo.uts.edu.co", "Dueña S10", UserRole.ESTUDIANTE),
        "miembro": _usuario(
            db, "miembro.s10@correo.uts.edu.co", "Miembro S10", UserRole.ESTUDIANTE
        ),
        "ajeno": _usuario(db, "ajeno.s10@correo.uts.edu.co", "Ajeno S10", UserRole.ESTUDIANTE),
        "admin": _usuario(db, "admin.s10@correo.uts.edu.co", "Admin S10", UserRole.ADMIN),
    }


@pytest.fixture()
def proyecto(db: Session, actores: dict[str, User]) -> Project:
    p = Project(
        name="Proyecto Sprint 10",
        status=ProjectStatus.ACTIVE,
        owner_id=actores["dueno"].id,
        estudiante_id=actores["dueno"].id,
        docente_id=actores["docente"].id,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@pytest.fixture()
def rubrica_de_fabrica() -> Iterator[None]:
    """Cada prueba de administración deja la rúbrica como la encontró."""
    antes = evaluator.configuracion_rubrica()
    yield
    evaluator.configurar_rubrica(*antes)


# ─── Equipos ────────────────────────────────────────────────────────────────


def _equipo(project_id: int, quien: User, nombre: str = "Equipo Alfa") -> dict:
    r = client.post(
        f"/api/v1/projects/{project_id}/teams", json={"name": nombre}, headers=_auth(quien)
    )
    assert r.status_code == 201, r.text
    return r.json()


def test_miembro_ve_y_trabaja_pero_no_administra(
    proyecto: Project, actores: dict[str, User]
) -> None:
    miembro = _auth(actores["miembro"])
    assert client.get(f"/api/v1/projects/{proyecto.id}", headers=miembro).status_code == 404

    equipo = _equipo(proyecto.id, actores["dueno"])
    r = client.post(
        f"/api/v1/teams/{equipo['id']}/members",
        json={"email": actores["miembro"].email.upper()},
        headers=_auth(actores["dueno"]),
    )
    assert r.status_code == 201
    assert [m["full_name"] for m in r.json()["members"]] == ["Miembro S10"]

    # Ahora lo ve, aparece en su lista y puede crear historias
    assert client.get(f"/api/v1/projects/{proyecto.id}", headers=miembro).status_code == 200
    ids = [p["id"] for p in client.get("/api/v1/projects", headers=miembro).json()]
    assert proyecto.id in ids
    hu = client.post(
        f"/api/v1/projects/{proyecto.id}/stories",
        json={"title": "Consultar notas", "text": HU_A},
        headers=miembro,
    )
    assert hu.status_code == 201

    # Pero no administra: ni edita el proyecto ni gestiona el equipo
    r = client.put(
        f"/api/v1/projects/{proyecto.id}", json={"name": "Proyecto renombrado"}, headers=miembro
    )
    assert r.status_code == 403
    r = client.post(f"/api/v1/projects/{proyecto.id}/teams", json={"name": "B"}, headers=miembro)
    assert r.status_code == 403

    # Al salir del equipo pierde el acceso
    r = client.delete(
        f"/api/v1/teams/{equipo['id']}/members/{actores['miembro'].id}",
        headers=_auth(actores["docente"]),
    )
    assert r.status_code == 200 and r.json()["members"] == []
    assert client.get(f"/api/v1/projects/{proyecto.id}", headers=miembro).status_code == 404


def test_reglas_de_miembros(proyecto: Project, actores: dict[str, User]) -> None:
    dueno = _auth(actores["dueno"])
    equipo = _equipo(proyecto.id, actores["docente"], "Equipo Beta")
    url = f"/api/v1/teams/{equipo['id']}/members"

    # Nombre repetido, correo inexistente, docente como miembro y miembro duplicado
    r = client.post(
        f"/api/v1/projects/{proyecto.id}/teams", json={"name": "equipo beta"}, headers=dueno
    )
    assert r.status_code == 409
    assert client.post(url, json={"email": "nadie@uts.edu.co"}, headers=dueno).status_code == 404
    r = client.post(url, json={"email": actores["docente"].email}, headers=dueno)
    assert r.status_code == 404
    assert (
        client.post(url, json={"email": actores["ajeno"].email}, headers=dueno).status_code == 201
    )
    assert (
        client.post(url, json={"email": actores["ajeno"].email}, headers=dueno).status_code == 409
    )

    # Un ajeno al proyecto no ve sus equipos (404, no se revela que existe)
    otro = _auth(actores["admin"])
    assert client.get(f"/api/v1/projects/{proyecto.id}/teams", headers=otro).status_code == 200
    r = client.get(f"/api/v1/projects/{proyecto.id}/teams", headers=_auth(actores["miembro"]))
    assert r.status_code == 404

    # Eliminar el equipo quita el acceso de sus miembros
    assert client.delete(f"/api/v1/teams/{equipo['id']}", headers=dueno).status_code == 204
    r = client.get(f"/api/v1/projects/{proyecto.id}", headers=_auth(actores["ajeno"]))
    assert r.status_code == 404


# ─── Decisión humana sobre historias parecidas ──────────────────────────────


def _historias(project_id: int, quien: User) -> tuple[int, int]:
    h = _auth(quien)
    a = client.post(
        f"/api/v1/projects/{project_id}/stories",
        json={"title": "Consultar notas", "text": HU_A},
        headers=h,
    )
    b = client.post(
        f"/api/v1/projects/{project_id}/stories",
        json={"title": "Ver calificaciones", "text": HU_B},
        headers=h,
    )
    assert a.status_code == b.status_code == 201, (a.text, b.text)
    return a.json()["id"], b.json()["id"]


def test_decision_de_similitud(proyecto: Project, actores: dict[str, User]) -> None:
    a, b = _historias(proyecto.id, actores["dueno"])
    url = f"/api/v1/semantic/projects/{proyecto.id}"
    dueno = _auth(actores["dueno"])

    matriz = client.get(f"{url}/matrix?threshold=0.5", headers=dueno).json()
    assert matriz["duplicate_pairs"], "las dos historias deberían parecerse"
    assert matriz["pares_pendientes"] == len(matriz["duplicate_pairs"])
    assert matriz["duplicate_pairs"][0]["decision"] is None

    # Se guarda en orden (id menor primero) aunque llegue al revés
    r = client.put(
        f"{url}/decisions",
        json={"story_a_id": b, "story_b_id": a, "decision": "NO_DUPLICADA", "score": 0.8},
        headers=dueno,
    )
    assert r.status_code == 200, r.text
    d = r.json()
    assert (d["story_a_id"], d["story_b_id"]) == (min(a, b), max(a, b))
    assert d["decidido_por"] == "Dueña S10"

    matriz = client.get(f"{url}/matrix?threshold=0.5", headers=dueno).json()
    assert matriz["pares_pendientes"] == 0
    assert matriz["duplicate_pairs"][0]["decision"]["decision"] == "NO_DUPLICADA"

    # El docente la reemplaza: queda una sola decisión, con el nuevo autor
    r = client.put(
        f"{url}/decisions",
        json={"story_a_id": a, "story_b_id": b, "decision": "DUPLICADA"},
        headers=_auth(actores["docente"]),
    )
    assert r.json()["id"] == d["id"] and r.json()["decidido_por"] == "Docente S10"

    # Deshacer la deja pendiente otra vez
    assert client.delete(f"{url}/decisions/{d['id']}", headers=dueno).status_code == 204
    matriz = client.get(f"{url}/matrix?threshold=0.5", headers=dueno).json()
    assert matriz["pares_pendientes"] == len(matriz["duplicate_pairs"])


def test_decision_validaciones_y_permisos(
    db: Session, proyecto: Project, actores: dict[str, User]
) -> None:
    a, b = _historias(proyecto.id, actores["dueno"])
    url = f"/api/v1/semantic/projects/{proyecto.id}/decisions"
    cuerpo = {"story_a_id": a, "story_b_id": b, "decision": "DUPLICADA"}

    assert client.put(url, json=cuerpo).status_code == 401
    assert client.put(url, json=cuerpo, headers=_auth(actores["ajeno"])).status_code == 404
    r = client.put(url, json={**cuerpo, "story_b_id": a}, headers=_auth(actores["dueno"]))
    assert r.status_code == 422
    r = client.put(url, json={**cuerpo, "decision": "QUIZAS"}, headers=_auth(actores["dueno"]))
    assert r.status_code == 422

    # Historia de otro proyecto
    otro = Project(name="Otro S10", status=ProjectStatus.ACTIVE, owner_id=actores["dueno"].id)
    db.add(otro)
    db.commit()
    c, _ = _historias(otro.id, actores["dueno"])
    r = client.put(url, json={**cuerpo, "story_b_id": c}, headers=_auth(actores["dueno"]))
    assert r.status_code == 422


# ─── Administración de la rúbrica ───────────────────────────────────────────


def test_rubrica_solo_admin(actores: dict[str, User]) -> None:
    assert client.get("/api/v1/admin/rubrica").status_code == 401
    r = client.get("/api/v1/admin/rubrica", headers=_auth(actores["docente"]))
    assert r.status_code == 403
    r = client.get("/api/v1/admin/rubrica", headers=_auth(actores["admin"]))
    assert r.status_code == 200
    datos = r.json()
    assert datos["archivo_activo"] == "rubrica_v3.yml"
    assert {v["archivo"] for v in datos["versiones"]} == set(evaluator.RUBRICAS_SELECCIONABLES)
    assert len(datos["dimensiones"]) == 5


def test_apagar_regla_cambia_la_evaluacion(
    actores: dict[str, User], rubrica_de_fabrica: None
) -> None:
    admin = _auth(actores["admin"])
    sin_beneficio = "Como estudiante quiero consultar mis calificaciones del semestre."
    antes = evaluate(sin_beneficio)
    assert "E003" in {h["id_regla"] for h in antes["hallazgos"]}

    r = client.put("/api/v1/admin/rubrica/reglas/E003", json={"activa": False}, headers=admin)
    assert r.status_code == 200
    assert "E003" in r.json()["reglas_desactivadas"]
    assert r.json()["version_activa"].endswith("+1d")

    despues = evaluate(sin_beneficio)
    assert "E003" not in {h["id_regla"] for h in despues["hallazgos"]}
    assert despues["score_global"] > antes["score_global"]
    assert despues["rubrica_version"].endswith("+1d")

    r = client.put("/api/v1/admin/rubrica/reglas/E003", json={"activa": True}, headers=admin)
    assert r.json()["reglas_desactivadas"] == []
    assert evaluate(sin_beneficio)["score_global"] == antes["score_global"]

    # La bitácora registra ambos cambios, con su autor
    cambios = r.json()["cambios"]
    assert [c["accion"] for c in cambios[:2]] == ["REGLA_ACTIVADA", "REGLA_DESACTIVADA"]
    assert cambios[0]["usuario"] == "Admin S10"


def test_reglas_protegidas_e_inexistentes(
    actores: dict[str, User], rubrica_de_fabrica: None
) -> None:
    admin = _auth(actores["admin"])
    r = client.put("/api/v1/admin/rubrica/reglas/SEC001", json={"activa": False}, headers=admin)
    assert r.status_code == 422
    r = client.put("/api/v1/admin/rubrica/reglas/GIB001", json={"activa": False}, headers=admin)
    assert r.status_code == 422
    r = client.put("/api/v1/admin/rubrica/reglas/Z999", json={"activa": False}, headers=admin)
    assert r.status_code == 404


def test_cambiar_version(actores: dict[str, User], rubrica_de_fabrica: None) -> None:
    admin = _auth(actores["admin"])
    r = client.put(
        "/api/v1/admin/rubrica/version", json={"archivo": "rubrica_v1.yml"}, headers=admin
    )
    assert r.status_code == 422
    r = client.put("/api/v1/admin/rubrica/version", json={"archivo": "../config.py"}, headers=admin)
    assert r.status_code == 422

    r = client.put(
        "/api/v1/admin/rubrica/version", json={"archivo": "rubrica_v4.yml"}, headers=admin
    )
    assert r.status_code == 200
    assert r.json()["archivo_activo"] == "rubrica_v4.yml"
    assert evaluate(HU_A)["rubrica_version"] == "2.1.1"
    # La rúbrica pública también informa la versión vigente
    assert client.get("/api/v1/rubrica").json()["version"] == "2.1.1"

    client.put("/api/v1/admin/rubrica/version", json={"archivo": "rubrica_v3.yml"}, headers=admin)
    assert evaluate(HU_A)["rubrica_version"] == "2.0.1"


def test_health_sprint10() -> None:
    data = client.get("/api/health").json()
    assert tuple(map(int, data["version"].split("."))) >= (0, 10, 0)
    assert data["sprint"] >= 10


# ─── Proyectos creados por el administrador ─────────────────────────────────


def test_admin_crea_proyecto_con_docente_elegido_o_automatico(actores: dict[str, User]) -> None:
    admin = _auth(actores["admin"])
    r = client.post(
        "/api/v1/projects",
        json={
            "name": "Proyecto del admin con docente",
            "docente_id": actores["docente"].id,
            "estudiante_id": actores["dueno"].id,
        },
        headers=admin,
    )
    assert r.status_code == 201, r.text
    assert r.json()["docente_id"] == actores["docente"].id
    assert r.json()["estudiante_id"] == actores["dueno"].id

    # Sin docente elegido: no se le asigna el propio admin (no es docente) sino uno por rotación
    r = client.post(
        "/api/v1/projects", json={"name": "Proyecto del admin sin docente"}, headers=admin
    )
    assert r.status_code == 201, r.text
    docente_id = r.json()["docente_id"]
    assert docente_id is not None and docente_id != actores["admin"].id

    # Un estudiante no sirve como docente
    r = client.post(
        "/api/v1/projects",
        json={"name": "Proyecto con docente inválido", "docente_id": actores["dueno"].id},
        headers=admin,
    )
    assert r.status_code == 422
