"""
Crea (o promueve) una cuenta ADMIN. El registro público nunca crea administradores.

Uso (desde backend/, con la base configurada en DATABASE_URL):
    python scripts/crear_admin.py correo@uts.edu.co "Nombre completo"

La contraseña se pide por consola y no queda en el historial. Si el correo ya existe, la
cuenta pasa a rol ADMIN sin cambiar su contraseña.
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import get_password_hash  # noqa: E402
from app.db.session import SessionLocal, init_db  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    correo, nombre = sys.argv[1].strip().lower(), sys.argv[2].strip()
    init_db()
    with SessionLocal() as db:
        usuario = db.query(User).filter(User.email == correo).first()
        if usuario:
            usuario.role = UserRole.ADMIN
            db.commit()
            print(f"La cuenta {correo} ahora es ADMIN.")
            return
        clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
        if len(clave) < 8 or clave != getpass.getpass("Repite la contraseña: "):
            print("Las contraseñas no coinciden o son muy cortas.")
            sys.exit(1)
        db.add(
            User(
                email=correo,
                full_name=nombre,
                hashed_password=get_password_hash(clave),
                role=UserRole.ADMIN,
            )
        )
        db.commit()
        print(f"Cuenta ADMIN creada: {correo}")


if __name__ == "__main__":
    main()
