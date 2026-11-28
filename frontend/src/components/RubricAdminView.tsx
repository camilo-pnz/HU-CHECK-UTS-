import React from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { History, Loader2, Lock } from 'lucide-react'
import { rubricaAdminApi } from '../api'
import { mensajeDeError } from '../api/client'
import { useAppStore } from '../store'
import type { RubricAdminState } from '../types'

const NOMBRE_DIMENSION: Record<string, string> = {
  estructura: 'Estructura',
  claridad: 'Claridad',
  atomicidad: 'Atomicidad',
  estimabilidad: 'Estimabilidad',
  criterios_ac: 'Criterios de aceptación',
}

const ACCION: Record<string, string> = {
  VERSION: 'Cambio de versión',
  REGLA_DESACTIVADA: 'Regla apagada',
  REGLA_ACTIVADA: 'Regla encendida',
}

/**
 * Administración de la rúbrica (Sprint 10, solo ADMIN). Permite elegir la versión calibrada
 * activa y apagar o encender reglas; los topes y los pesos no se editan porque provienen de
 * la calibración con el Gold Standard. Cada cambio queda en la bitácora.
 */
export const RubricAdminView: React.FC = () => {
  const { addToast } = useAppStore()
  const queryClient = useQueryClient()

  const { data, isLoading, isError } = useQuery({
    queryKey: ['rubrica-admin'],
    queryFn: rubricaAdminApi.get,
  })

  const actualizar = (estado: RubricAdminState) => {
    queryClient.setQueryData(['rubrica-admin'], estado)
    queryClient.invalidateQueries({ queryKey: ['rubrica'] })
  }

  const version = useMutation({
    mutationFn: rubricaAdminApi.setVersion,
    onSuccess: (estado) => {
      actualizar(estado)
      addToast('success', `Rúbrica activa: versión ${estado.version_activa}.`)
    },
    onError: (err: unknown) => addToast('error', mensajeDeError(err, 'No se pudo cambiar la versión.')),
  })

  const regla = useMutation({
    mutationFn: ({ id, activa }: { id: string; activa: boolean }) => rubricaAdminApi.setRule(id, activa),
    onSuccess: (estado, { id, activa }) => {
      actualizar(estado)
      addToast('success', `Regla ${id} ${activa ? 'encendida' : 'apagada'}.`)
    },
    onError: (err: unknown) => addToast('error', mensajeDeError(err, 'No se pudo cambiar la regla.')),
  })

  return (
    <div className="mx-auto w-full max-w-[1280px] space-y-6 px-4 pb-16 pt-10 sm:px-6 lg:px-8">
      <header>
        <h1 className="text-[clamp(2.1rem,4.2vw,3rem)] font-extrabold leading-[1.08] tracking-[-0.02em]">
          Rúbrica
        </h1>
        <span aria-hidden="true" className="mt-3.5 block h-[5px] w-14 rounded-[3px] bg-limon" />
        <p className="mt-4 max-w-[70ch] text-[1.1875rem] leading-relaxed text-tinta-suave">
          Elige la versión calibrada con la que se evalúan las historias y apaga las reglas que no
          quieras aplicar. Los topes y los pesos no se editan aquí: vienen de la calibración con
          el Gold Standard. Cada cambio queda registrado.
        </p>
      </header>

      {isLoading && <Loader2 aria-label="Cargando la rúbrica" className="h-6 w-6 animate-spin text-tinta-suave" />}
      {isError && (
        <p className="tarjeta p-6 text-tinta">No se pudo cargar la rúbrica. Esta sección es solo para administradores.</p>
      )}

      {data && (
        <>
          <section id="rubrica-versiones" aria-labelledby="titulo-versiones" className="tarjeta space-y-4 p-6 sm:p-7">
            <h2 id="titulo-versiones" className="text-[1.4rem] font-extrabold tracking-[-0.01em]">
              Versión activa: {data.version_activa}
            </h2>
            <div role="radiogroup" aria-label="Versión de la rúbrica" className="grid gap-3 sm:grid-cols-3">
              {data.versiones.map((v) => (
                <button
                  key={v.archivo}
                  type="button"
                  role="radio"
                  aria-checked={v.activa}
                  disabled={v.activa || version.isPending}
                  onClick={() => {
                    if (window.confirm(`¿Activar la rúbrica ${v.version}? Las evaluaciones nuevas usarán esta versión.`)) {
                      version.mutate(v.archivo)
                    }
                  }}
                  className={`rounded-xl border p-4 text-left transition-colors ${
                    v.activa ? 'border-uts-verde-escudo bg-oliva-fondo' : 'border-uts-arena hover:border-uts-verde-escudo'
                  }`}
                >
                  <span className="block font-heading text-lg font-bold text-tinta">v{v.version}</span>
                  <span className="block text-sm text-tinta-suave">{v.archivo}</span>
                  <span className="block text-sm text-tinta-suave">
                    {v.agregacion === 'topes' ? 'Puntúa por topes' : 'Puntúa por descuentos'}
                    {v.activa ? ' · activa' : ''}
                  </span>
                </button>
              ))}
            </div>
            {data.reglas_desactivadas.length > 0 && (
              <p className="text-[0.9375rem] text-tinta">
                Reglas apagadas: <strong>{data.reglas_desactivadas.join(', ')}</strong>. Las evaluaciones
                registran la versión como «{data.version_activa}».
              </p>
            )}
          </section>

          {data.dimensiones.map((d) => (
            <section key={d.dimension} aria-labelledby={`dim-${d.dimension}`} className="tarjeta space-y-3 p-6 sm:p-7">
              <h2 id={`dim-${d.dimension}`} className="text-[1.25rem] font-extrabold">
                {NOMBRE_DIMENSION[d.dimension] ?? d.dimension}{' '}
                <span className="text-base font-semibold text-tinta-suave">· peso {Math.round(d.peso * 100)} %</span>
              </h2>
              <ul className="divide-y divide-linea">
                {d.reglas.map((r) => (
                  <li key={r.id} className="flex flex-wrap items-start justify-between gap-x-6 gap-y-2 py-2.5">
                    <div className={`min-w-0 max-w-[80ch] ${r.activa ? '' : 'opacity-60'}`}>
                      <p className="flex flex-wrap items-center gap-x-2">
                        <span className="font-mono text-sm font-bold text-enlace">{r.id}</span>
                        <span className="font-heading font-bold text-tinta">{r.nombre}</span>
                        <span className="text-sm text-tinta-suave">· {r.severidad.toLowerCase()}</span>
                      </p>
                      <p className="mt-0.5 text-sm leading-relaxed text-tinta-suave">{r.descripcion}</p>
                    </div>
                    {r.protegida ? (
                      <span className="flex items-center gap-1.5 text-sm text-tinta-suave" title="Las reglas de seguridad no se pueden apagar">
                        <Lock aria-hidden="true" className="h-4 w-4" /> Siempre activa
                      </span>
                    ) : (
                      <label className="flex cursor-pointer items-center gap-2 text-sm font-semibold text-tinta">
                        <input
                          type="checkbox"
                          checked={r.activa}
                          disabled={regla.isPending}
                          onChange={(e) => regla.mutate({ id: r.id, activa: e.target.checked })}
                          className="h-4 w-4 accent-[#7ab800]"
                        />
                        {r.activa ? 'Activa' : 'Apagada'}
                      </label>
                    )}
                  </li>
                ))}
              </ul>
            </section>
          ))}

          <section id="rubrica-bitacora" aria-labelledby="titulo-bitacora" className="tarjeta space-y-3 p-6 sm:p-7">
            <h2 id="titulo-bitacora" className="flex items-center gap-2 text-[1.25rem] font-extrabold">
              <History aria-hidden="true" className="h-5 w-5" /> Bitácora de cambios
            </h2>
            {data.cambios.length === 0 ? (
              <p className="text-tinta-suave">Todavía no hay cambios: se usa la rúbrica de fábrica.</p>
            ) : (
              <ul className="divide-y divide-linea">
                {data.cambios.map((c, i) => (
                  <li key={i} className="flex flex-wrap justify-between gap-x-6 gap-y-1 py-2 text-[0.9375rem]">
                    <span className="text-tinta">
                      <strong>{ACCION[c.accion] ?? c.accion}:</strong> {c.detalle}
                    </span>
                    <span className="text-sm text-tinta-suave">
                      {c.usuario ?? 'Sistema'} · {new Date(c.fecha).toLocaleString('es-CO')}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
    </div>
  )
}
