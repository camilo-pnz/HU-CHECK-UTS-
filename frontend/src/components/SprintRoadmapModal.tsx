import React, { useEffect } from 'react'
import { createPortal } from 'react-dom'
import {
  X,
  CheckCircle2,
  Clock,
  Milestone,
} from 'lucide-react'

export interface SprintInfo {
  number: number
  title: string
  duration: string
  deliverable: string
  tech: string
  status: 'COMPLETADO' | 'EN_CURSO' | 'PENDIENTE'
}

const SPRINTS_ROADMAP: SprintInfo[] = [
  {
    number: 0,
    title: 'Descubrimiento, Rúbrica & Repositorio',
    duration: '1 semana',
    deliverable: 'Alcance, rúbrica base, arquitectura y repositorio Git',
    tech: 'Git/GitHub · Rúbrica inicial',
    status: 'COMPLETADO',
  },
  {
    number: 1,
    title: 'Motor NLP & Corpus Piloto',
    duration: '2 semanas',
    deliverable: 'Rúbrica versionada, reglas spaCy iniciales y evaluador en consola',
    tech: 'spaCy (es_core_news_md) · Python',
    status: 'COMPLETADO',
  },
  {
    number: 2,
    title: 'Persistencia, Autenticación & Proyectos',
    duration: '2 semanas',
    deliverable: 'PostgreSQL, SQLAlchemy, Alembic, JWT, CRUD colaborativo y frontend interactivo',
    tech: 'FastAPI · PostgreSQL · Alembic · React/Vite',
    status: 'COMPLETADO',
  },
  {
    number: 3,
    title: 'Motor de Estructura, Ambigüedad & Puntuación Explicable',
    duration: '2 semanas',
    deliverable: 'Reglas E004/C003/A001/EST002, catálogo de términos vagos v1.0.0, fórmula matemática explicada',
    tech: 'spaCy Matcher/PhraseMatcher · Rúbrica v1.1.0',
    status: 'COMPLETADO',
  },
  {
    number: 4,
    title: 'Análisis de Criterios de Aceptación (Gherkin BDD)',
    duration: '2 semanas',
    deliverable: 'Patrones Dado/Cuando/Entonces BDD, sugerencias por plantilla e historial de versiones',
    tech: 'Gherkin Parser · BDD · Templates · Comparación',
    status: 'COMPLETADO',
  },
  {
    number: 5,
    title: 'Similitud Semántica & Detección de Duplicados',
    duration: '2 semanas',
    deliverable: 'Sentence Transformers multilingüe, calibración de umbrales y asistencia al docente',
    tech: 'Sentence Transformers · Embeddings',
    status: 'COMPLETADO',
  },
  {
    number: 6,
    title: 'Panel Docente, Métricas & Exportación',
    duration: '2 semanas',
    deliverable: 'Gráficas de rendimiento académico, valoración experta, exportación CSV/XLSX',
    tech: 'React Charts · Exportación documental · openpyxl',
    status: 'COMPLETADO',
  },
  {
    number: 7,
    title: 'IA Generativa Opcional, Seguridad & Accesibilidad',
    duration: '2 semanas',
    deliverable: 'Asistente LLM desacoplado (Gemini / Heurísticas UTS), checklist OWASP Top 10, alto contraste y atajos WCAG AA',
    tech: 'Gemini Flash-Lite · Heurísticas UTS · OWASP Top 10 · WCAG AA',
    status: 'COMPLETADO',
  },
  {
    number: 8,
    title: 'Validación Piloto UTS, Manuales & Sustentación',
    duration: '1 semana',
    deliverable: 'Pruebas de regresión completas, validación con 60-100 HUs piloto y memoria de grado',
    tech: 'pytest · Vitest · Documentación final',
    status: 'PENDIENTE',
  },
]

interface Props {
  isOpen: boolean
  onClose: () => void
}

export const SprintRoadmapModal: React.FC<Props> = ({ isOpen, onClose }) => {
  // Cierre con la tecla Escape
  useEffect(() => {
    if (!isOpen) return
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen, onClose])

  // Bloquear scroll de fondo mientras el modal esté abierto
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => {
      document.body.style.overflow = ''
    }
  }, [isOpen])

  if (!isOpen) return null

  const completedCount = SPRINTS_ROADMAP.filter((s) => s.status === 'COMPLETADO').length
  const progressPct = Math.round((completedCount / SPRINTS_ROADMAP.length) * 100)

  // Usamos createPortal para garantizar que el modal viva directamente en <body>,
  // evitando cualquier interferencia de stacking contexts, backdrop-filter o sticky en el Header.
  return createPortal(
    <div
      id="sprint-roadmap-backdrop"
      className="legacy-dark dark fixed inset-0 z-[100] bg-velo backdrop-blur-md overflow-y-auto animate-fade-in flex items-start justify-center p-3 sm:p-6"
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose()
        }
      }}
    >
      <div
        className="relative w-full max-w-3xl bg-hoja border border-linea text-tinta rounded-2xl sm:rounded-3xl shadow-[0_25px_60px_-15px_rgba(0,0,0,0.85)] p-5 sm:p-8 my-6 sm:my-8 animate-fade-in-up space-y-6 border-t-4 border-t-enlace"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Encabezado fijo superior con botón cerrar */}
        <div className="flex items-start justify-between gap-4 border-b border-linea pb-4">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-hueco text-slate-200 border border-linea text-xs font-mono font-medium">
                <Milestone className="w-3.5 h-3.5 text-enlace" /> Hoja de Ruta Scrum · 16 Semanas
              </span>
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-hueco text-enlace border border-linea-fuerte text-xs font-mono font-bold">
                {progressPct}% Completado ({completedCount} de {SPRINTS_ROADMAP.length} Sprints)
              </span>
            </div>
            <h2 className="text-xl sm:text-2xl font-heading font-extrabold text-tinta tracking-tight">
              Progreso de Sprints — HU-CHECK UTS
            </h2>
            <p className="text-xs sm:text-sm text-tinta-suave mt-1">
              Cronograma oficial del Trabajo de Grado 2026-2. Cada sprint actualiza el motor NLP backend y la interfaz web.
            </p>
          </div>

          <button
            id="btn-close-roadmap"
            onClick={onClose}
            aria-label="Cerrar modal"
            className="p-2 rounded-xl text-tinta-suave hover:text-tinta hover:bg-hueco border border-linea transition-all shrink-0"
            title="Cerrar (Esc)"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Barra de progreso global */}
        <div>
          <div className="flex items-center justify-between text-xs text-tinta-suave mb-1.5 font-mono font-bold">
            <span className="uppercase tracking-wider text-[11px]">Progreso Total del Proyecto</span>
            <span className="text-enlace font-bold">{progressPct}%</span>
          </div>
          <div className="h-3 w-full bg-papel border border-linea rounded-full overflow-hidden p-0.5">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#C3D730] to-[#10B981] shadow-[0_0_12px_rgba(195,215,48,0.6)] transition-all duration-500"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {/* Lista completa de Sprints */}
        <div className="space-y-3">
          {SPRINTS_ROADMAP.map((sprint) => {
            const isDone = sprint.status === 'COMPLETADO'
            const isCurrent = sprint.number === 7

            return (
              <div
                key={sprint.number}
                id={`sprint-card-${sprint.number}`}
                className={`p-4 rounded-xl border transition-all ${
                  isCurrent
                    ? 'bg-hueco border-l-4 border-l-enlace border-linea-fuerte shadow-[0_0_25px_rgba(195,215,48,0.15)] ring-1 ring-[var(--foco)]'
                    : isDone
                    ? 'bg-papel border-linea hover:border-[#2E445A]'
                    : 'bg-papel border-linea opacity-60'
                }`}
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-3">
                    <span
                      className={`w-8 h-8 rounded-lg flex items-center justify-center font-mono font-bold text-xs shrink-0 shadow-sm ${
                        isCurrent
                          ? 'bg-accion text-sobre-accion font-black shadow-[0_0_12px_rgba(195,215,48,0.5)]'
                          : isDone
                          ? 'bg-hueco text-enlace border border-linea-fuerte'
                          : 'bg-hueco text-tinta-suave border border-linea'
                      }`}
                    >
                      {sprint.number}
                    </span>
                    <div>
                      <h4 className="text-sm font-heading font-bold text-tinta flex flex-wrap items-center gap-2">
                        <span>
                          Sprint {sprint.number}: {sprint.title}
                        </span>
                        {isCurrent && (
                          <span className="px-2 py-0.5 rounded-md bg-hueco text-enlace border border-linea-fuerte text-[10px] font-mono font-bold">
                            Sprint Actual (Sprint 7)
                          </span>
                        )}
                        {isDone && sprint.number < 7 && (
                          <span className="px-2 py-0.5 rounded-md bg-hueco text-enlace border border-linea-fuerte text-[10px] font-mono font-medium">
                            Completado
                          </span>
                        )}
                      </h4>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-[11px] text-tinta-suave font-mono bg-hueco px-2.5 py-0.5 rounded-lg border border-linea">
                      {sprint.duration}
                    </span>
                    <span
                      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-lg text-[11px] font-mono ${
                        isDone
                          ? 'bg-hueco text-enlace border border-linea-fuerte'
                          : 'bg-hueco text-tinta-suave border border-linea'
                      }`}
                    >
                      {isDone ? (
                        <>
                          <CheckCircle2 className="w-3.5 h-3.5 text-enlace" /> Completado
                        </>
                      ) : (
                        <>
                          <Clock className="w-3.5 h-3.5 text-tinta-suave" /> Pendiente
                        </>
                      )}
                    </span>
                  </div>
                </div>

                <p className="text-xs text-tinta-suave leading-relaxed mb-2.5 sm:pl-11">
                  {sprint.deliverable}
                </p>

                <div className="flex items-center gap-2 sm:pl-11 text-[11px] text-tinta-suave">
                  <span className="text-[10px] uppercase font-bold tracking-wider font-mono text-tinta-suave">Stack:</span>
                  <code className="text-enlace font-mono text-[10px] bg-hueco border border-linea px-2 py-0.5 rounded font-semibold">
                    {sprint.tech}
                  </code>
                </div>
              </div>
            )
          })}
        </div>

        {/* Pie de modal con botón de cierre */}
        <div className="flex items-center justify-between pt-4 border-t border-linea">
          <span className="text-xs text-tinta-suave">
            Puedes cerrar haciendo clic afuera o presionando <kbd className="px-1.5 py-0.5 rounded bg-hueco text-enlace font-mono text-[10px] border border-linea">Esc</kbd>
          </span>
          <button
            id="btn-close-roadmap-footer"
            onClick={onClose}
            className="btn-secondary text-xs px-5 py-2 bg-hueco hover:bg-linea text-tinta border border-linea transition-colors"
          >
            Cerrar Hoja de Ruta
          </button>
        </div>
      </div>
    </div>,
    document.body
  )
}
