"""
Crea docentes y estudiantes SIN proyectos (lo usa crear_usuarios.bat).

Uso (desde backend/, con la base configurada en DATABASE_URL o en backend/.env):
    python scripts/crear_usuarios.py demo
        Carga las 16 cuentas demo (4 docentes y 12 estudiantes) con la clave de desarrollo
        «postgres». No crea proyectos ni historias. Las cuentas que ya existen no se tocan.
    python scripts/crear_usuarios.py docente
    python scripts/crear_usuarios.py estudiante
        Crea una cuenta: pide correo, nombre y contraseña por consola (la contraseña no se ve).

Las cuentas demo son solo para desarrollo: el script se niega a cargarlas con
ENVIRONMENT=production.
"""

from __future__ import annotations

import getpass
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.demo import DOCENTES_DEMO, ESTUDIANTES_DEMO  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.db.session import SessionLocal, init_db  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402

CLAVE_DEMO = "postgres"
CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def cargar_demo() -> None:
    if os.getenv("ENVIRONMENT", "").lower() == "production":
        sys.exit("Las cuentas demo no se cargan en producción.")
    creadas = existentes = 0
    with SessionLocal() as db:
        for cuenta in (*DOCENTES_DEMO, *ESTUDIANTES_DEMO):
            if db.query(User).filter(User.email == cuenta["email"]).first():
                existentes += 1
                continue
            db.add(
                User(
                    email=cuenta["email"],
                    full_name=cuenta["nombre"],
                    hashed_password=get_password_hash(CLAVE_DEMO),
                    role=cuenta["rol"],
                    is_active=True,
                )
            )
            creadas += 1
            print(f"  + {cuenta['rol'].value.lower():<10} {cuenta['email']}")
        db.commit()
    print(f"\nCuentas creadas: {creadas} · ya existían: {existentes} · proyectos creados: 0")
    if creadas:
        print(f"Contraseña de las cuentas demo: {CLAVE_DEMO} (solo para desarrollo local)")


def crear_una(rol: UserRole) -> None:
    nombre_rol = "docente" if rol == UserRole.DOCENTE else "estudiante"
    correo = input(f"Correo del {nombre_rol}: ").strip().lower()
    if not CORREO.match(correo):
        sys.exit("Correo no válido.")
    with SessionLocal() as db:
        if db.query(User).filter(User.email == correo).first():
            sys.exit(f"Ya existe una cuenta con el correo {correo}.")
        nombre = input("Nombre completo: ").strip()
        if len(nombre) < 3:
            sys.exit("El nombre debe tener al menos 3 caracteres.")
        clave = getpass.getpass("Contraseña (mínimo 8 caracteres, no se muestra): ")
        if len(clave) < 8 or clave != getpass.getpass("Repite la contraseña: "):
            sys.exit("Las contraseñas no coinciden o tienen menos de 8 caracteres.")
        db.add(
            User(
                email=correo,
                full_name=nombre,
                hashed_password=get_password_hash(clave),
                role=rol,
                is_active=True,
            )
        )
        db.commit()
    print(f"\nCuenta de {nombre_rol} creada: {correo} (sin proyectos)")


def main() -> None:
    orden = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    if orden not in ("demo", "docente", "estudiante"):
        print(__doc__)
        sys.exit(1)
    init_db()
    if orden == "demo":
        cargar_demo()
    else:
        crear_una(UserRole.DOCENTE if orden == "docente" else UserRole.ESTUDIANTE)


if __name__ == "__main__":
    main()
