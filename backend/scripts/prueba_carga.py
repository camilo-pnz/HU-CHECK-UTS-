"""
Prueba de carga de HU-CHECK UTS (Sprint 10).

Simula un salón de clase: N usuarios concurrentes que, durante D segundos, evalúan historias
del corpus (POST /api/v1/evaluate, la operación más costosa: spaCy y reglas) y de vez en
cuando consultan la rúbrica y el estado del servicio. Cada usuario espera entre 1 y 3 s entre
acciones, como una persona que lee el resultado.

Uso (desde backend/, con el backend corriendo):
    python scripts/prueba_carga.py --url http://localhost:8020 --usuarios 30 --segundos 120

No apunte esta prueba al despliegue de Azure: consume crédito y activa el límite de
peticiones por IP. Úsela contra una copia local con la misma imagen o configuración.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import threading
import time
from collections import Counter
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[2]
CORPUS = RAIZ / "DataSet" / "dataset_completo_300_hu_v2.json"


def _historias() -> list[dict]:
    """Historias del Gold Standard v2 con sus criterios (un escenario Gherkin por criterio)."""
    salida = []
    for hu in json.loads(CORPUS.read_text(encoding="utf-8")):
        escenarios = re.split(r"\n(?=\s*Escenario)", hu.get("ca") or "")
        criterios = [e.strip() for e in escenarios if e.strip()]
        salida.append({"texto": hu["hu"], "criterios": criterios[:20]})
    return salida


def _percentil(valores: list[float], p: float) -> float:
    orden = sorted(valores)
    k = max(0, min(len(orden) - 1, round(p / 100 * (len(orden) - 1))))
    return orden[k]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--url", default="http://localhost:8020")
    ap.add_argument("--usuarios", type=int, default=30)
    ap.add_argument("--segundos", type=int, default=120)
    ap.add_argument("--espera-min", type=float, default=1.0)
    ap.add_argument("--espera-max", type=float, default=3.0)
    args = ap.parse_args()

    historias = _historias()
    medidas: dict[str, list[float]] = {"evaluar": [], "rubrica": [], "health": []}
    codigos: Counter[str] = Counter()
    candado = threading.Lock()
    fin = time.monotonic() + args.segundos

    def usuario(n: int) -> None:
        azar = random.Random(n)
        with httpx.Client(base_url=args.url, timeout=60) as cliente:
            while time.monotonic() < fin:
                tirada = azar.random()
                if tirada < 0.8:
                    tipo, hu = "evaluar", azar.choice(historias)
                    peticion = lambda: cliente.post("/api/v1/evaluate", json=hu)  # noqa: E731, B023
                elif tirada < 0.9:
                    tipo, peticion = "rubrica", lambda: cliente.get("/api/v1/rubrica")  # noqa: E731
                else:
                    tipo, peticion = "health", lambda: cliente.get("/api/health")  # noqa: E731
                inicio = time.perf_counter()
                try:
                    codigo = str(peticion().status_code)
                except httpx.HTTPError as exc:
                    codigo = type(exc).__name__
                duracion = time.perf_counter() - inicio
                with candado:
                    codigos[f"{tipo} {codigo}"] += 1
                    if codigo == "200":
                        medidas[tipo].append(duracion)
                time.sleep(azar.uniform(args.espera_min, args.espera_max))

    print(f"Carga: {args.usuarios} usuarios durante {args.segundos} s contra {args.url}")
    hilos = [threading.Thread(target=usuario, args=(i,)) for i in range(args.usuarios)]
    t0 = time.monotonic()
    for h in hilos:
        h.start()
        time.sleep(0.05)  # arranque escalonado
    for h in hilos:
        h.join()
    total = time.monotonic() - t0

    exitos = sum(len(v) for v in medidas.values())
    peticiones = sum(codigos.values())
    print(f"\nPeticiones: {peticiones} en {total:.0f} s ({peticiones / total:.1f} por segundo)")
    print(f"Exitosas: {exitos} ({100 * exitos / max(peticiones, 1):.1f} %)")
    print(
        f"\n{'Operación':<10}{'n':>6}{'media':>9}{'p50':>9}{'p95':>9}{'p99':>9}{'máx':>9}  (segundos)"
    )
    for tipo, v in medidas.items():
        if v:
            print(
                f"{tipo:<10}{len(v):>6}{statistics.mean(v):>9.3f}{_percentil(v, 50):>9.3f}"
                f"{_percentil(v, 95):>9.3f}{_percentil(v, 99):>9.3f}{max(v):>9.3f}"
            )
    print("\nCódigos de respuesta:")
    for clave, n in sorted(codigos.items()):
        print(f"  {clave}: {n}")


if __name__ == "__main__":
    main()
