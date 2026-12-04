"""Diagramas de actividades (UML, con carriles) de los casos de uso de HU-CHECK UTS 0.11.
Uso: python actividades.py <carpeta_salida>"""
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

OUT = sys.argv[1]
plt.rcParams["font.family"] = "DejaVu Sans"
NEGRO = "#1f2933"
GRIS = "#52606d"
FONDO = "#f1f5f9"
ROW = 1.55


class Diagrama:
    def __init__(self, titulo, carriles):
        self.titulo = titulo
        self.carriles = carriles  # [(nombre, ancho)]
        x = 0
        self.cx = []
        for _, w in carriles:
            self.cx.append(x + w / 2)
            x += w
        self.ancho = x
        self.n = {}
        self.e = []

    def nodo(self, id_, tipo, carril, fila, texto="", dx=0.0, w=None):
        x = self.cx[carril] + dx
        y = -fila * ROW
        if w is None:
            w = self.carriles[carril][1] - 0.9
        if tipo == "dec":
            w = min(w, 3.4)
            lineas = textwrap.wrap(texto, int(w * 4.4))
            h = max(0.95, len(lineas) * 0.5 + 0.35)
        else:
            lineas = textwrap.wrap(texto, int(w * 6.8))
            h = max(0.72, len(lineas) * 0.31 + 0.34)
        self.n[id_] = dict(t=tipo, x=x, y=y, w=w, h=h, txt="\n".join(lineas))

    def flecha(self, a, b, etiqueta="", de="b", a_="t", pts=None, lpos=None):
        self.e.append((a, b, etiqueta, de, a_, pts or [], lpos))

    # ── anclajes ──
    def _medidas(self, n):
        if n["t"] in ("ini", "fin"):
            return 0.2, 0.2
        return n["w"] / 2, n["h"] / 2

    def ancla(self, id_, lado):
        n = self.n[id_]
        hw, hh = self._medidas(n)
        lado, off = lado[0], float(lado[1:] or 0)
        return {"t": (n["x"] + off, n["y"] + hh), "b": (n["x"] + off, n["y"] - hh),
                "l": (n["x"] - hw, n["y"] + off), "r": (n["x"] + hw, n["y"] + off)}[lado]

    def ruta(self, a, b, de, a_, pts):
        p0, p1 = self.ancla(a, de), self.ancla(b, a_)
        if pts:
            return [p0, *pts, p1]
        v0, v1 = de[0] in "bt", a_[0] in "bt"
        if v0 and v1:
            if abs(p0[0] - p1[0]) < 1e-6:
                return [p0, p1]
            ym = (p0[1] + p1[1]) / 2
            return [p0, (p0[0], ym), (p1[0], ym), p1]
        if not v0 and v1:
            return [p0, (p1[0], p0[1]), p1]
        if v0 and not v1:
            return [p0, (p0[0], p1[1]), p1]
        xm = (p0[0] + p1[0]) / 2
        return [p0, (xm, p0[1]), (xm, p1[1]), p1]

    def dibujar(self, archivo):
        filas = max(-n["y"] for n in self.n.values()) / ROW
        alto = (filas + 2.2) * ROW
        fig, ax = plt.subplots(figsize=(self.ancho * 0.62, alto * 0.62 + 0.4))
        top = 1.25
        ax.set_xlim(-0.1, self.ancho + 0.1)
        ax.set_ylim(-(filas + 0.9) * ROW, top + 0.75)
        ax.axis("off")
        ax.text(self.ancho / 2, top + 0.45, self.titulo, ha="center", va="center",
                fontsize=12.5, weight="bold", color=NEGRO)
        x = 0
        for nombre, w in self.carriles:
            ax.add_patch(Rectangle((x, -(filas + 0.85) * ROW), w, top + (filas + 0.85) * ROW,
                                   fill=False, ec=NEGRO, lw=1.3))
            ax.add_patch(Rectangle((x, top - 0.6), w, 0.6, fc="#e2e8f0", ec=NEGRO, lw=1.3))
            ax.text(x + w / 2, top - 0.3, nombre, ha="center", va="center", fontsize=10.5,
                    weight="bold", color=NEGRO)
            x += w
        for a, b, et, de, a_, pts, lpos in self.e:
            r = self.ruta(a, b, de, a_, pts)
            xs, ys = zip(*r)
            ax.plot(xs[:-1] + (xs[-1],), ys, color=GRIS, lw=1.2, solid_capstyle="round")
            ax.annotate("", xy=r[-1], xytext=r[-2],
                        arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.2, mutation_scale=13))
            if et:
                if lpos is None:
                    (x0, y0), (x1, y1) = r[0], r[1]
                    lx, ly = x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.5
                    if abs(x1 - x0) < 1e-6:
                        lx += 0.12
                        ha = "left"
                    else:
                        ly += 0.17
                        ha = "center"
                else:
                    lx, ly = lpos
                    ha = "center"
                ax.text(lx, ly, et, ha=ha, va="center", fontsize=8.6, color=NEGRO, style="italic",
                        bbox=dict(fc="white", ec="none", pad=0.6))
        for n in self.n.values():
            x, y, w = n["x"], n["y"], n["w"]
            if n["t"] == "ini":
                ax.add_patch(plt.Circle((x, y), 0.2, color=NEGRO, zorder=3))
            elif n["t"] == "fin":
                ax.add_patch(plt.Circle((x, y), 0.22, fc="white", ec=NEGRO, lw=1.6, zorder=3))
                ax.add_patch(plt.Circle((x, y), 0.13, color=NEGRO, zorder=4))
            elif n["t"] == "dec":
                hh = n["h"] / 2
                ax.add_patch(Polygon([(x, y + hh), (x + w / 2, y), (x, y - hh), (x - w / 2, y)],
                                     closed=True, fc="#fff7e6", ec=NEGRO, lw=1.3, zorder=3))
                ax.text(x, y, n["txt"], ha="center",
                        va="center", fontsize=8.2, color=NEGRO, zorder=4)
            else:
                hb = n["h"]
                ax.add_patch(FancyBboxPatch((x - w / 2, y - hb / 2), w, hb,
                                            boxstyle="round,pad=0.02,rounding_size=0.22",
                                            fc=FONDO, ec=NEGRO, lw=1.3, zorder=3))
                ax.text(x, y, n["txt"], ha="center",
                        va="center", fontsize=8.6, color=NEGRO, zorder=4)
        fig.savefig(f"{OUT}/{archivo}.png", dpi=200, bbox_inches="tight", facecolor="white")
        plt.close(fig)


# ── AD-01 Registrarse e iniciar sesión ──────────────────────────────────────
d = Diagrama("Registrarse e iniciar sesión", [("Usuario", 8.0), ("Sistema", 8.6)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir HU-CHECK UTS")
d.nodo("d1", "dec", 0, 2, "¿Tiene cuenta?")
d.nodo("a2", "act", 0, 3, "Diligenciar nombre, correo, contraseña y rol (y el código de invitación si es docente)", dx=-2.0, w=3.6)
d.nodo("a3", "act", 0, 3, "Ingresar correo y contraseña", dx=2.0, w=3.2)
d.nodo("d3", "dec", 1, 4, "¿Credenciales correctas y sin bloqueo?", dx=2.3, w=3.2)
d.nodo("v1", "act", 1, 5, "Validar correo único, contraseña de 8 o más caracteres y código docente", dx=-2.1, w=3.8)
d.nodo("d2", "dec", 1, 6, "¿Datos válidos?", dx=-2.1)
d.nodo("c1", "act", 1, 7, "Crear el usuario con la contraseña cifrada (bcrypt)", dx=-2.1, w=3.8)
d.nodo("j", "act", 1, 8, "Emitir el token de sesión (JWT)", w=5.6)
d.nodo("a4", "act", 1, 9, "Mostrar la vista que corresponde al rol", w=5.6)
d.nodo("f", "fin", 1, 10)
d.flecha("s", "a1"); d.flecha("a1", "d1")
d.flecha("d1", "a2", "no", de="l", a_="t")
d.flecha("d1", "a3", "sí", de="r", a_="t")
d.flecha("a2", "v1", de="b+0.8", a_="l", pts=[(d.n["a2"]["x"] + 0.8, d.n["v1"]["y"])])
d.flecha("v1", "d2")
d.flecha("d2", "a2", "no: muestra el error", de="l", a_="b-0.8", pts=[(d.n["a2"]["x"] - 0.8, d.n["d2"]["y"])],
         lpos=(5.4, d.n["d2"]["y"] + 0.25))
d.flecha("d2", "c1", "sí")
d.flecha("c1", "j", de="b", a_="t-2.1")
d.flecha("a3", "d3", de="r", a_="t", pts=[(d.n["d3"]["x"], d.n["a3"]["y"])])
d.flecha("d3", "a3", "no: error o espera (429)", de="l", a_="b", pts=[(d.n["a3"]["x"], d.n["d3"]["y"])],
         lpos=(10.4, d.n["d3"]["y"] + 0.25))
d.flecha("d3", "j", "sí", de="b", a_="t+2.3")
d.flecha("j", "a4"); d.flecha("a4", "f")
d.dibujar("AD-01_registrarse_iniciar_sesion")

# ── AD-02 Redactar y evaluar una historia ───────────────────────────────────
d = Diagrama("Redactar y evaluar una historia (Constructor)", [("Estudiante", 6.6), ("Sistema", 8.6)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Escribir la historia (rol, acción y beneficio) y sus criterios de aceptación")
d.nodo("a2", "act", 0, 2, "Pedir la evaluación")
d.nodo("d1", "dec", 1, 3, "¿Texto vacío?")
d.nodo("b1", "act", 1, 4, "Revisar la entrada con el blindaje (texto aleatorio, sin sentido o inyección de instrucciones)")
d.nodo("d2", "dec", 1, 5, "¿Entrada permitida?")
d.nodo("r1", "act", 0, 6, "Ver el aviso ENTRADA_NO_PERMITIDA (422); si cree que es un error, reclamar")
d.nodo("e1", "act", 1, 6, "Analizar el texto con spaCy y aplicar las reglas de la rúbrica activa")
d.nodo("e2", "act", 1, 7, "Fijar el nivel de cada criterio INVEST por topes y promediar cada dimensión")
d.nodo("e3", "act", 1, 8, "Calcular el puntaje global (0 a 100) con los pesos y ubicar la banda")
d.nodo("e4", "act", 1, 9, "Mostrar puntaje, banda, hallazgos y «Qué mejorar primero»")
d.nodo("a3", "act", 0, 10, "Leer el resultado")
d.nodo("f", "fin", 0, 11)
d.nodo("f2", "fin", 0, 7)
d.flecha("s", "a1"); d.flecha("a1", "a2")
d.flecha("a2", "d1", de="r", a_="t")
d.flecha("d1", "a1", "sí: pide escribirla", de="r", a_="r",
         pts=[(14.8, d.n["d1"]["y"]), (14.8, d.n["a1"]["y"])], lpos=(13.0, d.n["d1"]["y"] + 0.3))
d.flecha("d1", "b1", "no")
d.flecha("b1", "d2")
d.flecha("d2", "r1", "no", de="l", a_="t", pts=[(d.n["r1"]["x"], d.n["d2"]["y"])])
d.flecha("r1", "f2")
d.flecha("d2", "e1", "sí")
d.flecha("e1", "e2"); d.flecha("e2", "e3"); d.flecha("e3", "e4")
d.flecha("e4", "a3", de="b", a_="r", pts=[(d.n["e4"]["x"], d.n["a3"]["y"])])
d.flecha("a3", "f")
d.dibujar("AD-02_redactar_evaluar_historia")

# ── AD-03 Revisar hallazgos y sugerencias ───────────────────────────────────
d = Diagrama("Revisar hallazgos y sugerencias", [("Estudiante", 7.6), ("Sistema", 7.6)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir los hallazgos de la evaluación")
d.nodo("b1", "act", 1, 2, "Mostrar cada hallazgo con su dimensión, regla, fragmento de texto y sugerencia")
d.nodo("a2", "act", 0, 3, "Pedir una propuesta de reescritura")
d.nodo("b2", "act", 1, 4, "Generar la propuesta (plantilla de reglas o asistente de IA opcional)")
d.nodo("b3", "act", 1, 5, "Evaluar la propuesta con la propia rúbrica y comprobar que conserva la acción, el beneficio y los datos")
d.nodo("d1", "dec", 1, 6, "¿La propuesta es mejor?")
d.nodo("b4", "act", 1, 7, "Mostrar la propuesta", dx=-1.6, w=3.4)
d.nodo("b5", "act", 1, 7, "Descartarla sin mostrarla", dx=1.9, w=3.0)
d.nodo("d2", "dec", 0, 8, "¿La adopta?")
d.nodo("a3", "act", 0, 9, "Aplicar la propuesta", dx=-1.9, w=3.2)
d.nodo("a4", "act", 0, 9, "Corregir la historia por su cuenta", dx=1.9, w=3.2)
d.nodo("b6", "act", 1, 10, "Guardar una nueva versión y evaluarla de nuevo")
d.nodo("f", "fin", 1, 11)
d.flecha("s", "a1")
d.flecha("a1", "b1", de="r", a_="t")
d.flecha("b1", "a2", de="b", a_="r", pts=[(d.n["b1"]["x"], d.n["a2"]["y"])])
d.flecha("a2", "b2", de="b", a_="l", pts=[(d.n["a2"]["x"], d.n["b2"]["y"])])
d.flecha("b2", "b3"); d.flecha("b3", "d1")
d.flecha("d1", "b4", "sí", de="l", a_="t")
d.flecha("d1", "b5", "no", de="r", a_="t")
d.flecha("b4", "d2", de="b", a_="t", pts=[(d.n["b4"]["x"], d.n["d2"]["y"] + d.n["d2"]["h"] / 2 + 0.4), (d.n["d2"]["x"], d.n["d2"]["y"] + d.n["d2"]["h"] / 2 + 0.4)])
d.flecha("b5", "a4", de="b", a_="r", pts=[(d.n["b5"]["x"], d.n["a4"]["y"] + 0.0)])
d.flecha("d2", "a3", "sí", de="l", a_="t")
d.flecha("d2", "a4", "no", de="r", a_="t")
d.flecha("a3", "b6", de="b", a_="l", pts=[(d.n["a3"]["x"], d.n["b6"]["y"])])
d.flecha("a4", "b6", de="b", a_="l", pts=[(d.n["a4"]["x"], d.n["b6"]["y"])])
d.flecha("b6", "f")
d.dibujar("AD-03_hallazgos_sugerencias")

# ── AD-04 Gestionar historias y versiones en el backlog ─────────────────────
d = Diagrama("Gestionar historias y versiones en el Product Backlog", [("Estudiante", 7.0), ("Sistema", 8.0)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir el Product Backlog del proyecto")
d.nodo("d1", "dec", 1, 2, "¿Tiene acceso al proyecto?")
d.nodo("n1", "act", 1, 3, "Responder 404 sin revelar que el proyecto existe", dx=1.9, w=3.4)
d.nodo("f2", "fin", 1, 4, dx=1.9)
d.nodo("b1", "act", 1, 3, "Listar las historias con su banda, versión y requerimiento", dx=-1.8, w=3.6)
d.nodo("a2", "act", 0, 4, "Crear o editar una historia y asociarla a un requerimiento")
d.nodo("b2", "act", 1, 5, "Guardar una nueva versión, evaluarla y registrarla en el historial")
d.nodo("d2", "dec", 0, 6, "¿Comparar versiones?")
d.nodo("b3", "act", 1, 7, "Mostrar ambos textos, sus puntajes y los hallazgos que desaparecieron")
d.nodo("a3", "act", 0, 8, "Revisar la evolución de la historia", w=5.0)
d.nodo("f", "fin", 0, 9)
d.flecha("s", "a1")
d.flecha("a1", "d1", de="r", a_="t", pts=[(d.n["d1"]["x"], d.n["a1"]["y"])])
d.flecha("d1", "n1", "no", de="r", a_="t")
d.flecha("n1", "f2")
d.flecha("d1", "b1", "sí", de="l", a_="t")
d.flecha("b1", "a2", de="b", a_="r", pts=[(d.n["b1"]["x"], d.n["a2"]["y"])])
d.flecha("a2", "b2", de="b", a_="l", pts=[(d.n["a2"]["x"], d.n["b2"]["y"])])
d.flecha("b2", "d2", de="b", a_="r", pts=[(d.n["b2"]["x"], d.n["d2"]["y"])])
d.flecha("d2", "b3", "sí", de="b", a_="l", pts=[(d.n["d2"]["x"], d.n["b3"]["y"])])
d.flecha("d2", "f", "no", de="l", a_="l", pts=[(0.25, d.n["d2"]["y"]), (0.25, d.n["f"]["y"])], lpos=(0.7, d.n["d2"]["y"] + 0.3))
d.flecha("b3", "a3", de="b", a_="r", pts=[(d.n["b3"]["x"], d.n["a3"]["y"])])
d.flecha("a3", "f")
d.dibujar("AD-04_backlog_versiones")

# ── AD-05 Revisar historias parecidas ───────────────────────────────────────
d = Diagrama("Revisar historias parecidas y decidir si son duplicadas",
             [("Estudiante o docente", 7.4), ("Sistema", 8.2)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir las historias parecidas de una historia del proyecto")
d.nodo("b1", "act", 1, 2, "Calcular los embeddings (Sentence Transformers) y la similitud del coseno con las demás historias")
d.nodo("b2", "act", 1, 3, "Clasificar cada par: duplicado probable (0,88 o más), alta redundancia (0,75 a 0,88) o similitud moderada (0,55 a 0,75)")
d.nodo("a2", "act", 0, 4, "Comparar el significado de las dos historias")
d.nodo("d1", "dec", 0, 5, "¿Piden lo mismo?")
d.nodo("a3", "act", 0, 6, "Marcar «duplicada»", dx=-1.8, w=3.2)
d.nodo("a4", "act", 0, 6, "Marcar «no duplicada»", dx=1.8, w=3.2)
d.nodo("b3", "act", 1, 7, "Guardar la decisión con su autor y fecha y contar los pares sin decidir")
d.nodo("d2", "dec", 0, 8, "¿Deshacer la decisión?")
d.nodo("b4", "act", 1, 9, "Dejar el par de nuevo como pendiente")
d.nodo("f", "fin", 0, 10)
d.flecha("s", "a1")
d.flecha("a1", "b1", de="r", a_="t", pts=[(d.n["b1"]["x"], d.n["a1"]["y"])])
d.flecha("b1", "b2")
d.flecha("b2", "a2", de="b", a_="t")
d.flecha("a2", "d1")
d.flecha("d1", "a3", "sí", de="l", a_="t")
d.flecha("d1", "a4", "no", de="r", a_="t")
d.flecha("a3", "b3", de="b", a_="l-0.2", pts=[(d.n["a3"]["x"], d.n["b3"]["y"] - 0.2)])
d.flecha("a4", "b3", de="b", a_="l+0.2", pts=[(d.n["a4"]["x"], d.n["b3"]["y"] + 0.2)])
d.flecha("b3", "d2", de="b", a_="r", pts=[(d.n["b3"]["x"], d.n["d2"]["y"])])
d.flecha("d2", "b4", "sí", de="b", a_="l", pts=[(d.n["d2"]["x"], d.n["b4"]["y"])])
d.flecha("b4", "a2", "vuelve a revisar el par", de="r", a_="r",
         pts=[(15.2, d.n["b4"]["y"]), (15.2, d.n["a2"]["y"] + 0.0)], lpos=(13.4, d.n["b4"]["y"] + 0.62))
d.flecha("d2", "f", "no", de="l", a_="l", pts=[(0.25, d.n["d2"]["y"]), (0.25, d.n["f"]["y"])], lpos=(0.7, d.n["d2"]["y"] + 0.3))
d.dibujar("AD-05_similitud_duplicados")

# ── AD-06 Crear proyecto y gestionar su equipo ──────────────────────────────
d = Diagrama("Crear un proyecto y gestionar su equipo", [("Estudiante o docente", 7.0), ("Sistema", 8.6)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Crear el proyecto con nombre y descripción")
d.nodo("d1", "dec", 1, 2, "¿Quién lo crea?")
d.nodo("b1", "act", 1, 3, "Estudiante: queda como responsable y se asigna un docente por rotación", dx=-2.05, w=3.9)
d.nodo("b2", "act", 1, 3, "Docente: queda como evaluador del estudiante que elige", dx=2.1, w=3.6)
d.nodo("b3", "act", 1, 4, "Registrar el proyecto")
d.nodo("a2", "act", 0, 5, "Crear un equipo con un nombre")
d.nodo("d2", "dec", 1, 6, "¿Nombre válido y no repetido?")
d.nodo("a3", "act", 0, 7, "Agregar un estudiante por su correo")
d.nodo("d3", "dec", 1, 8, "¿Estudiante activo y fuera del equipo?", w=3.2)
d.nodo("b4", "act", 1, 9, "Dar al estudiante acceso al proyecto")
d.nodo("f", "fin", 1, 10)
d.flecha("s", "a1")
d.flecha("a1", "d1", de="r", a_="t", pts=[(d.n["d1"]["x"], d.n["a1"]["y"])])
d.flecha("d1", "b1", "estudiante", de="l", a_="t")
d.flecha("d1", "b2", "docente", de="r", a_="t")
d.flecha("b1", "b3", de="b", a_="t-2.05")
d.flecha("b2", "b3", de="b", a_="t+2.1")
d.flecha("b3", "a2", de="b", a_="r", pts=[(d.n["b3"]["x"], d.n["a2"]["y"])])
d.flecha("a2", "d2", de="b", a_="t")
d.flecha("d2", "a2", "no: 422 o 409", de="l", a_="l",
         pts=[(0.25, d.n["d2"]["y"]), (0.25, d.n["a2"]["y"])], lpos=(5.2, d.n["d2"]["y"] + 0.25))
d.flecha("d2", "a3", "sí", de="b", a_="r", pts=[(d.n["d2"]["x"], d.n["a3"]["y"])])
d.flecha("a3", "d3", de="b", a_="t")
d.flecha("d3", "a3", "no: 404 o 409", de="l", a_="l",
         pts=[(0.25, d.n["d3"]["y"]), (0.25, d.n["a3"]["y"])], lpos=(5.2, d.n["d3"]["y"] + 0.25))
d.flecha("d3", "b4", "sí"); d.flecha("b4", "f")
d.dibujar("AD-06_proyecto_equipo")

# ── AD-07 Registrar requerimientos ──────────────────────────────────────────
d = Diagrama("Registrar requerimientos del proyecto", [("Docente", 6.4), ("Sistema", 7.0), ("Estudiante", 6.4)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir el proyecto asignado")
d.nodo("a2", "act", 0, 2, "Registrar un requerimiento funcional (RF) o no funcional (RNF)")
d.nodo("d1", "dec", 1, 3, "¿Es docente del proyecto?")
d.nodo("n1", "act", 1, 4, "Rechazar (403)", dx=1.7, w=2.7)
d.nodo("f2", "fin", 1, 5, dx=1.7)
d.nodo("b1", "act", 1, 5, "Guardar el requerimiento", dx=-1.3, w=3.4)
d.nodo("c1", "act", 2, 6, "Desglosar el requerimiento en historias de usuario")
d.nodo("b2", "act", 1, 7, "Asociar cada historia a su requerimiento y evaluarla")
d.nodo("b3", "act", 1, 8, "Calcular la cobertura de requerimientos")
d.nodo("a3", "act", 0, 9, "Revisar la cobertura en el panel docente")
d.nodo("f", "fin", 0, 10)
d.flecha("s", "a1"); d.flecha("a1", "a2")
d.flecha("a2", "d1", de="b", a_="l", pts=[(d.n["a2"]["x"], d.n["d1"]["y"])])
d.flecha("d1", "n1", "no", de="r", a_="t", pts=[(d.n["n1"]["x"], d.n["d1"]["y"])])
d.flecha("n1", "f2")
d.flecha("d1", "b1", "sí", de="b", a_="t")
d.flecha("b1", "c1", de="b", a_="t")
d.flecha("c1", "b2", de="b", a_="r", pts=[(d.n["c1"]["x"], d.n["b2"]["y"])])
d.flecha("b2", "b3")
d.flecha("b3", "a3", de="b", a_="r", pts=[(d.n["b3"]["x"], d.n["a3"]["y"])])
d.flecha("a3", "f")
d.dibujar("AD-07_requerimientos")

# ── AD-08 Valorar historias en el panel docente ─────────────────────────────
d = Diagrama("Valorar historias en el panel docente", [("Docente", 7.2), ("Sistema", 8.4)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir el panel docente del proyecto")
d.nodo("b1", "act", 1, 2, "Mostrar resumen, historias por banda, promedio por dimensión, reglas más incumplidas y cobertura de requerimientos")
d.nodo("a2", "act", 0, 3, "Elegir una historia y revisar su versión, puntaje y hallazgos")
d.nodo("a3", "act", 0, 4, "Registrar la banda que asigna y un comentario")
d.nodo("b2", "act", 1, 5, "Guardar la valoración con su autor y fecha")
d.nodo("b3", "act", 1, 6, "Mostrar la valoración por encima del puntaje automático y calcular la coincidencia entre ambos")
d.nodo("d1", "dec", 0, 7, "¿Valorar otra historia?")
d.nodo("f", "fin", 0, 8)
d.flecha("s", "a1")
d.flecha("a1", "b1", de="r", a_="t", pts=[(d.n["b1"]["x"], d.n["a1"]["y"])])
d.flecha("b1", "a2", de="b", a_="r", pts=[(d.n["b1"]["x"], d.n["a2"]["y"])])
d.flecha("a2", "a3")
d.flecha("a3", "b2", de="b", a_="l", pts=[(d.n["a3"]["x"], d.n["b2"]["y"])])
d.flecha("b2", "b3")
d.flecha("b3", "d1", de="b", a_="r", pts=[(d.n["b3"]["x"], d.n["d1"]["y"])])
d.flecha("d1", "a2", "sí", de="l", a_="l", pts=[(0.25, d.n["d1"]["y"]), (0.25, d.n["a2"]["y"])], lpos=(0.7, d.n["d1"]["y"] + 0.3))
d.flecha("d1", "f", "no")
d.dibujar("AD-08_valorar_panel_docente")

# ── AD-09 Exportar reportes ─────────────────────────────────────────────────
d = Diagrama("Exportar reportes", [("Docente", 6.8), ("Sistema", 8.2)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Elegir el proyecto y el formato: CSV, Excel o JSON")
d.nodo("d1", "dec", 1, 2, "¿Tiene acceso al proyecto?")
d.nodo("n1", "act", 1, 3, "Responder 404", dx=2.0, w=2.8)
d.nodo("f2", "fin", 1, 4, dx=2.0)
d.nodo("b1", "act", 1, 4, "Reunir historias, versiones, evaluaciones, valoraciones y requerimientos", dx=-1.4, w=4.6)
d.nodo("b2", "act", 1, 5, "Generar el archivo (CSV con BOM UTF-8, Excel o JSON)", dx=-1.4, w=4.6)
d.nodo("a2", "act", 0, 6, "Descargar el archivo")
d.nodo("f", "fin", 0, 7)
d.flecha("s", "a1")
d.flecha("a1", "d1", de="r", a_="t", pts=[(d.n["d1"]["x"], d.n["a1"]["y"])])
d.flecha("d1", "n1", "no", de="r", a_="t", pts=[(d.n["n1"]["x"], d.n["d1"]["y"])])
d.flecha("n1", "f2")
d.flecha("d1", "b1", "sí", de="b", a_="t")
d.flecha("b1", "b2")
d.flecha("b2", "a2", de="b", a_="t")
d.flecha("a2", "f")
d.dibujar("AD-09_exportar_reportes")

# ── AD-10 Revisar bloqueos y reclamos ───────────────────────────────────────
d = Diagrama("Revisar bloqueos y reclamos de seguridad",
             [("Estudiante o visitante", 6.4), ("Sistema", 7.6), ("Docente o administrador", 6.4)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Enviar un texto para evaluar")
d.nodo("b1", "act", 1, 2, "Detectar texto aleatorio, sin sentido o inyección de instrucciones")
d.nodo("b2", "act", 1, 3, "Rechazar la evaluación (422) y registrar el bloqueo")
d.nodo("d1", "dec", 1, 4, "¿5 bloqueos anónimos en 15 min?", w=3.3)
d.nodo("b3", "act", 1, 5, "Pausar la evaluación anónima de esa IP", dx=1.6, w=3.4)
d.nodo("d2", "dec", 0, 6, "¿Cree que es un error?")
d.nodo("f2", "fin", 0, 6, dx=2.5)
d.nodo("a2", "act", 0, 7, "Reclamar con «Creo que es un error» y un motivo", w=4.4)
d.nodo("b4", "act", 1, 8, "Marcar el bloqueo como reclamado")
d.nodo("c1", "act", 2, 9, "Revisar las entradas bloqueadas y los reclamos")
d.nodo("d3", "dec", 2, 10, "¿Es un falso positivo?")
d.nodo("c2", "act", 2, 11, "Resolver como falso positivo", dx=-1.5, w=2.7)
d.nodo("c3", "act", 2, 11, "Resolver como bloqueo correcto", dx=1.5, w=2.7)
d.nodo("b5", "act", 1, 12, "Guardar la resolución con quién la tomó y cuándo")
d.nodo("f", "fin", 1, 13)
d.flecha("s", "a1")
d.flecha("a1", "b1", de="r", a_="t", pts=[(d.n["b1"]["x"], d.n["a1"]["y"])])
d.flecha("b1", "b2"); d.flecha("b2", "d1")
d.flecha("d1", "b3", "sí", de="r", a_="t", pts=[(d.n["b3"]["x"], d.n["d1"]["y"])])
d.flecha("d1", "d2", "no", de="l", a_="t", pts=[(d.n["d2"]["x"], d.n["d1"]["y"])])
d.flecha("b3", "d2", de="b", a_="t", pts=[(d.n["b3"]["x"], d.n["d2"]["y"] + d.n["d2"]["h"] / 2 + 0.35), (d.n["d2"]["x"], d.n["d2"]["y"] + d.n["d2"]["h"] / 2 + 0.35)])
d.flecha("d2", "f2", "no", de="r", a_="t", pts=[(d.n["f2"]["x"], d.n["d2"]["y"])])
d.flecha("d2", "a2", "sí", de="b", a_="t")
d.flecha("a2", "b4", de="b", a_="l", pts=[(d.n["a2"]["x"], d.n["b4"]["y"])])
d.flecha("b4", "c1", de="r", a_="t", pts=[(d.n["c1"]["x"], d.n["b4"]["y"])])
d.flecha("c1", "d3")
d.flecha("d3", "c2", "sí", de="l", a_="t")
d.flecha("d3", "c3", "no", de="r", a_="t")
d.flecha("c2", "b5", de="b", a_="r+0.15", pts=[(d.n["c2"]["x"], d.n["b5"]["y"] + 0.15)])
d.flecha("c3", "b5", de="b", a_="r-0.15", pts=[(d.n["c3"]["x"], d.n["b5"]["y"] - 0.15)])
d.flecha("b5", "f")
d.dibujar("AD-10_bloqueos_reclamos")

# ── AD-11 Administrar la rúbrica ────────────────────────────────────────────
d = Diagrama("Administrar la rúbrica", [("Administrador", 7.4), ("Sistema", 8.2)])
d.nodo("s", "ini", 0, 0)
d.nodo("a1", "act", 0, 1, "Abrir la configuración de la rúbrica")
d.nodo("b1", "act", 1, 2, "Mostrar la rúbrica activa, las versiones calibradas y la bitácora de cambios")
d.nodo("d1", "dec", 0, 3, "¿Qué desea cambiar?")
d.nodo("a2", "act", 0, 4, "Activar otra versión calibrada (v2, v3 o v4)", dx=-1.85, w=3.4)
d.nodo("a3", "act", 0, 4, "Encender o apagar una regla de la rúbrica activa", dx=1.85, w=3.4)
d.nodo("b2", "act", 1, 5, "Registrar el cambio en la bitácora con su autor y fecha")
d.nodo("b3", "act", 1, 6, "Actualizar la versión efectiva (con sufijo, como «2.0.1+1d», si hay reglas apagadas)")
d.nodo("b4", "act", 1, 7, "Evaluar las historias siguientes con la nueva configuración")
d.nodo("f", "fin", 1, 8)
d.flecha("s", "a1")
d.flecha("a1", "b1", de="r", a_="t", pts=[(d.n["b1"]["x"], d.n["a1"]["y"])])
d.flecha("b1", "d1", de="b", a_="t", pts=[(d.n["b1"]["x"], d.n["d1"]["y"] + d.n["d1"]["h"] / 2 + 0.4), (d.n["d1"]["x"], d.n["d1"]["y"] + d.n["d1"]["h"] / 2 + 0.4)])
d.flecha("d1", "a2", "versión", de="l", a_="t")
d.flecha("d1", "a3", "regla", de="r", a_="t")
d.flecha("a2", "b2", de="b", a_="l-0.15", pts=[(d.n["a2"]["x"], d.n["b2"]["y"] - 0.15)])
d.flecha("a3", "b2", de="b", a_="l+0.15", pts=[(d.n["a3"]["x"], d.n["b2"]["y"] + 0.15)])
d.flecha("b2", "b3"); d.flecha("b3", "b4"); d.flecha("b4", "f")
d.dibujar("AD-11_administrar_rubrica")
print("ok")
