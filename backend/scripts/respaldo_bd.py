"""
Respaldo y restauración de la base PostgreSQL de HU-CHECK UTS (Sprint 10).

Uso (desde backend/, con las herramientas de PostgreSQL en el PATH o en PG_BIN):
    python scripts/respaldo_bd.py respaldar  [archivo.dump]
    python scripts/respaldo_bd.py restaurar  archivo.dump  postgresql://.../base_destino
    python scripts/respaldo_bd.py comparar   postgresql://.../origen  postgresql://.../destino

- respaldar: copia completa en formato personalizado de pg_dump (comprimida). Usa DATABASE_URL.
- restaurar: carga la copia en una base VACÍA (no sobrescribe datos existentes).
- comparar: cuenta las filas de cada tabla en las dos bases para confirmar la restauración.

Las cadenas de conexión no se imprimen: llevan la contraseña.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy import create_engine, inspect, text

TABLAS = [
    "users",
    "projects",
    "project_requirements",
    "project_criteria",
    "teams",
    "team_members",
    "user_stories",
    "acceptance_criteria",
    "evaluation_results",
    "expert_reviews",
    "similarity_decisions",
    "security_blocks",
    "rubric_settings",
    "rubric_changes",
]


def _herramienta(nombre: str) -> str:
    carpeta = os.getenv("PG_BIN")
    if carpeta:
        ruta = Path(carpeta) / (nombre + (".exe" if os.name == "nt" else ""))
        if ruta.exists():
            return str(ruta)
    encontrada = shutil.which(nombre)
    if not encontrada:
        sys.exit(f"No se encontró {nombre}. Instala el cliente de PostgreSQL o define PG_BIN.")
    return encontrada


def _url_libpq(url: str) -> str:
    """postgresql+psycopg2://... -> postgresql://... (lo que entienden pg_dump y pg_restore)."""
    partes = urlsplit(url)
    return urlunsplit(partes._replace(scheme="postgresql"))


def _url_activa() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        from dotenv import load_dotenv

        load_dotenv(Path(__file__).resolve().parents[1] / ".env")
        url = os.getenv("DATABASE_URL")
    if not url or not url.startswith("postgresql"):
        sys.exit("DATABASE_URL debe apuntar a PostgreSQL.")
    return url


def respaldar(destino: str | None) -> None:
    archivo = destino or f"hucheck_{datetime.now():%Y%m%d_%H%M}.dump"
    subprocess.run(
        [
            _herramienta("pg_dump"),
            "--format=custom",
            "--no-owner",
            "--no-privileges",
            "--file",
            archivo,
            "--dbname",
            _url_libpq(_url_activa()),
        ],
        check=True,
    )
    print(f"Respaldo creado: {archivo} ({Path(archivo).stat().st_size / 1024:.0f} KB)")


def restaurar(archivo: str, url_destino: str) -> None:
    motor = create_engine(url_destino)
    if inspect(motor).get_table_names():
        sys.exit("La base de destino no está vacía. Restaura en una base nueva.")
    subprocess.run(
        [
            _herramienta("pg_restore"),
            "--no-owner",
            "--no-privileges",
            "--exit-on-error",
            "--dbname",
            _url_libpq(url_destino),
            archivo,
        ],
        check=True,
    )
    print("Restauración terminada.")


def _conteos(url: str) -> dict[str, int]:
    motor = create_engine(url)
    existentes = set(inspect(motor).get_table_names())
    with motor.connect() as c:
        return {
            t: c.execute(text(f'SELECT COUNT(*) FROM "{t}"')).scalar_one()  # noqa: S608
            for t in TABLAS
            if t in existentes
        }


def comparar(url_a: str, url_b: str) -> None:
    a, b = _conteos(url_a), _conteos(url_b)
    iguales = True
    print(f"{'Tabla':<24}{'Origen':>10}{'Destino':>10}")
    for t in TABLAS:
        if t in a or t in b:
            marca = "" if a.get(t) == b.get(t) else "  <- distinto"
            iguales &= not marca
            print(f"{t:<24}{a.get(t, '-'):>10}{b.get(t, '-'):>10}{marca}")
    print("Resultado:", "las dos bases coinciden" if iguales else "HAY DIFERENCIAS")
    sys.exit(0 if iguales else 1)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("respaldar", "restaurar", "comparar"):
        print(__doc__)
        sys.exit(1)
    orden, args = sys.argv[1], sys.argv[2:]
    if orden == "respaldar":
        respaldar(args[0] if args else None)
    elif orden == "restaurar" and len(args) == 2:
        restaurar(*args)
    elif orden == "comparar" and len(args) == 2:
        comparar(*args)
    else:
        print(__doc__)
        sys.exit(1)
