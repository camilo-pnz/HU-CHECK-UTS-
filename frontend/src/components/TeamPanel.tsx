import React, { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Loader2, Plus, Trash2, UserMinus, UserPlus, Users } from 'lucide-react'
import { teamsApi } from '../api'
import { mensajeDeError } from '../api/client'
import { useAppStore } from '../store'
import type { Project } from '../types'

const TITULO = 'text-[1.4rem] font-extrabold tracking-[-0.01em]'
const CAMPO =
  'min-w-0 flex-1 rounded-lg border border-uts-arena bg-uts-papel px-3 py-2 text-sm text-tinta placeholder-uts-gris focus:border-uts-verde-escudo focus:outline-none'

interface Props {
  project: Project
}

/**
 * Equipos del proyecto (Sprint 10). Los miembros ven el proyecto y escriben historias;
 * crear equipos y agregar o quitar miembros es de quien administra el proyecto.
 */
export const TeamPanel: React.FC<Props> = ({ project }) => {
  const { user, addToast } = useAppStore()
  const queryClient = useQueryClient()
  const [nombre, setNombre] = useState('')
  const [correos, setCorreos] = useState<Record<number, string>>({})

  const puedeAdministrar =
    user?.role === 'ADMIN' ||
    project.owner_id === user?.id ||
    (user?.role === 'DOCENTE' && project.docente_id === user.id)

  const { data: equipos = [], isLoading } = useQuery({
    queryKey: ['teams', project.id],
    queryFn: () => teamsApi.list(project.id),
  })

  const refrescar = () => queryClient.invalidateQueries({ queryKey: ['teams', project.id] })
  const alError = (porDefecto: string) => (err: unknown) =>
    addToast('error', mensajeDeError(err, porDefecto))

  const crear = useMutation({
    mutationFn: () => teamsApi.create(project.id, nombre.trim()),
    onSuccess: (t) => {
      setNombre('')
      refrescar()
      addToast('success', `Equipo «${t.name}» creado.`)
    },
    onError: alError('No se pudo crear el equipo.'),
  })

  const eliminar = useMutation({
    mutationFn: (teamId: number) => teamsApi.delete(teamId),
    onSuccess: () => {
      refrescar()
      addToast('success', 'Equipo eliminado.')
    },
    onError: alError('No se pudo eliminar el equipo.'),
  })

  const agregar = useMutation({
    mutationFn: ({ teamId, email }: { teamId: number; email: string }) =>
      teamsApi.addMember(teamId, email),
    onSuccess: (t) => {
      setCorreos((c) => ({ ...c, [t.id]: '' }))
      refrescar()
      addToast('success', 'Estudiante agregado al equipo.')
    },
    onError: alError('No se pudo agregar al estudiante.'),
  })

  const quitar = useMutation({
    mutationFn: ({ teamId, userId }: { teamId: number; userId: number }) =>
      teamsApi.removeMember(teamId, userId),
    onSuccess: () => {
      refrescar()
      addToast('success', 'Estudiante retirado del equipo.')
    },
    onError: alError('No se pudo retirar al estudiante.'),
  })

  if (!puedeAdministrar && !isLoading && equipos.length === 0) return null

  return (
    <section id="seccion-equipos" aria-labelledby="titulo-equipos" className="tarjeta space-y-4 p-6 sm:p-7">
      <div>
        <h2 id="titulo-equipos" className={TITULO}>
          Equipo del proyecto ({equipos.reduce((n, t) => n + t.members.length, 0)})
        </h2>
        <p className="mt-1 max-w-[65ch] text-[0.9375rem] text-tinta-suave">
          {puedeAdministrar
            ? 'Agrega a los estudiantes que trabajan contigo. Los miembros ven el proyecto y escriben historias, pero no pueden editarlo ni eliminarlo.'
            : 'Estudiantes que trabajan en este proyecto.'}
        </p>
      </div>

      {isLoading ? (
        <Loader2 aria-label="Cargando equipos" className="h-5 w-5 animate-spin text-tinta-suave" />
      ) : (
        <ul className="space-y-4">
          {equipos.map((t) => (
            <li key={t.id} className="rounded-xl border border-linea p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="flex items-center gap-2 font-heading font-bold text-tinta">
                  <Users aria-hidden="true" className="h-4 w-4 text-enlace" />
                  {t.name}
                </p>
                {puedeAdministrar && (
                  <button
                    type="button"
                    onClick={() => {
                      if (window.confirm(`¿Eliminar el equipo «${t.name}»? Sus miembros perderán el acceso al proyecto.`)) {
                        eliminar.mutate(t.id)
                      }
                    }}
                    className="boton-quieto -mx-3 px-3 text-arcilla hover:text-arcilla"
                  >
                    <Trash2 aria-hidden="true" className="h-4 w-4" />
                    Eliminar equipo
                  </button>
                )}
              </div>

              {t.members.length === 0 ? (
                <p className="mt-2 text-sm text-tinta-suave">Todavía no hay estudiantes en este equipo.</p>
              ) : (
                <ul className="mt-2 divide-y divide-linea">
                  {t.members.map((m) => (
                    <li key={m.user_id} className="flex flex-wrap items-center justify-between gap-2 py-2">
                      <span className="text-[0.9375rem] text-tinta">
                        {m.full_name} <span className="text-sm text-tinta-suave">· {m.email}</span>
                      </span>
                      {puedeAdministrar && (
                        <button
                          type="button"
                          aria-label={`Quitar a ${m.full_name} del equipo`}
                          onClick={() => quitar.mutate({ teamId: t.id, userId: m.user_id })}
                          className="boton-quieto -mx-3 px-3 text-sm"
                        >
                          <UserMinus aria-hidden="true" className="h-4 w-4" />
                          Quitar
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              )}

              {puedeAdministrar && (
                <form
                  className="mt-3 flex flex-wrap gap-2"
                  onSubmit={(e) => {
                    e.preventDefault()
                    const email = (correos[t.id] ?? '').trim()
                    if (email) agregar.mutate({ teamId: t.id, email })
                  }}
                >
                  <label htmlFor={`correo-equipo-${t.id}`} className="sr-only">
                    Correo del estudiante
                  </label>
                  <input
                    id={`correo-equipo-${t.id}`}
                    type="email"
                    value={correos[t.id] ?? ''}
                    onChange={(e) => setCorreos((c) => ({ ...c, [t.id]: e.target.value }))}
                    placeholder="correo del estudiante registrado"
                    className={CAMPO}
                  />
                  <button type="submit" disabled={agregar.isPending} className="boton-secundario">
                    <UserPlus aria-hidden="true" className="h-4 w-4" />
                    Agregar
                  </button>
                </form>
              )}
            </li>
          ))}
        </ul>
      )}

      {puedeAdministrar && (
        <form
          className="flex flex-wrap gap-2"
          onSubmit={(e) => {
            e.preventDefault()
            if (nombre.trim()) crear.mutate()
          }}
        >
          <label htmlFor="nombre-equipo" className="sr-only">
            Nombre del equipo
          </label>
          <input
            id="nombre-equipo"
            value={nombre}
            onChange={(e) => setNombre(e.target.value)}
            maxLength={255}
            placeholder={equipos.length === 0 ? 'Nombre del equipo, ej. Equipo 1' : 'Nombre de otro equipo'}
            className={CAMPO}
          />
          <button type="submit" disabled={crear.isPending || !nombre.trim()} className="boton-secundario">
            <Plus aria-hidden="true" className="h-4 w-4" />
            Crear equipo
          </button>
        </form>
      )}
    </section>
  )
}
