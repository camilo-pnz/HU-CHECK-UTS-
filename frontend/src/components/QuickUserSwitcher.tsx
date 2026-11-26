import React, { useState, useRef, useEffect } from 'react'
import { mensajeDeError } from '../api/client'
import { useQueryClient } from '@tanstack/react-query'
import { authApi } from '../api'
import { useAppStore } from '../store'
import { UserRole } from '../types'
import {
  Users,
  GraduationCap,
  User as UserIcon,
  ChevronDown,
  Check,
  Loader2,
  X,
  Sparkles,
} from 'lucide-react'

interface DemoUserItem {
  email: string
  name: string
  role: UserRole
  tag?: string
}

const DEMO_USERS: DemoUserItem[] = [
  // ── 4 Docentes ──
  { email: 'docente@correo.uts.edu.co', name: 'Prof. Carlos Mantilla', role: 'DOCENTE', tag: 'Principal' },
  { email: 'docente.alvarez@correo.uts.edu.co', name: 'Prof. Martha Álvarez', role: 'DOCENTE', tag: 'Calidad' },
  { email: 'docente.rodriguez@correo.uts.edu.co', name: 'Prof. Javier Rodríguez', role: 'DOCENTE', tag: 'Ágiles' },
  { email: 'docente.valencia@correo.uts.edu.co', name: 'Prof. Elena Valencia', role: 'DOCENTE', tag: 'Arquitectura' },

  // ── 12 Estudiantes ──
  { email: 'estudiante@correo.uts.edu.co', name: 'Estudiante Demo Principal', role: 'ESTUDIANTE', tag: 'Principal' },
  { email: 'estudiante.andres@correo.uts.edu.co', name: 'Andrés Felipe Gómez', role: 'ESTUDIANTE' },
  { email: 'estudiante.camila@correo.uts.edu.co', name: 'Camila Andrea Morales', role: 'ESTUDIANTE' },
  { email: 'estudiante.diego@correo.uts.edu.co', name: 'Diego Fernando Castro', role: 'ESTUDIANTE' },
  { email: 'estudiante.laura@correo.uts.edu.co', name: 'Laura Sofía Mendoza', role: 'ESTUDIANTE' },
  { email: 'estudiante.mateo@correo.uts.edu.co', name: 'Mateo Alejandro Rueda', role: 'ESTUDIANTE' },
  { email: 'estudiante.valentina@correo.uts.edu.co', name: 'Valentina Ortiz Ríos', role: 'ESTUDIANTE' },
  { email: 'estudiante.sebastian@correo.uts.edu.co', name: 'Sebastián Camilo Silva', role: 'ESTUDIANTE' },
  { email: 'estudiante.mariana@correo.uts.edu.co', name: 'Mariana Lucía Peña', role: 'ESTUDIANTE' },
  { email: 'estudiante.julian@correo.uts.edu.co', name: 'Julián David Duarte', role: 'ESTUDIANTE' },
  { email: 'estudiante.gabriela@correo.uts.edu.co', name: 'Gabriela María Torres', role: 'ESTUDIANTE' },
  { email: 'estudiante.nicolas@correo.uts.edu.co', name: 'Nicolás Esteban Vargas', role: 'ESTUDIANTE' },
]

export const QuickUserSwitcher: React.FC = () => {
  const { user, login, addToast } = useAppStore()
  const queryClient = useQueryClient()
  const [isOpen, setIsOpen] = useState(false)
  const [loadingEmail, setLoadingEmail] = useState<string | null>(null)
  const menuRef = useRef<HTMLDivElement>(null)

  // Cerrar al hacer clic fuera
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setIsOpen(false)
      }
    }
    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside)
    }
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [isOpen])

  // Cerrar con Escape
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) setIsOpen(false)
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen])

  const handleSelectUser = async (targetUser: DemoUserItem) => {
    setLoadingEmail(targetUser.email)
    try {
      // El backend crea la cuenta demo si aún no existe; no se usa ninguna contraseña
      const res = await authApi.demoLogin(targetUser.email)
      login(res.access_token, res.user)
      queryClient.invalidateQueries()
      addToast('success', `Sesión cambiada a: ${res.user.full_name} (${res.user.role})`)
      setIsOpen(false)
    } catch (err) {
      addToast('error', mensajeDeError(err, 'Error al cambiar usuario'))
    } finally {
      setLoadingEmail(null)
    }
  }

  // Cambiar al siguiente usuario de la lista con un clic
  const handleNextUser = () => {
    const currentIndex = DEMO_USERS.findIndex((u) => u.email === user?.email)
    const nextIndex = (currentIndex + 1) % DEMO_USERS.length
    handleSelectUser(DEMO_USERS[nextIndex])
  }

  const docentes = DEMO_USERS.filter((u) => u.role === 'DOCENTE')
  const estudiantes = DEMO_USERS.filter((u) => u.role === 'ESTUDIANTE')

  return (
    <div className="relative inline-block" ref={menuRef}>
      {/* Botón Rojo Llamativo para Pruebas */}
      <button
        id="btn-quick-user-switcher"
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        title="Botón temporal para alternar entre los 16 usuarios demo (4 Docentes y 12 Estudiantes)"
        className="px-3 py-1.5 rounded-xl text-xs font-heading font-extrabold bg-red-600 hover:bg-red-700 active:bg-red-800 text-white border-2 border-red-400 shadow-[0_0_15px_rgba(239,68,68,0.5)] flex items-center gap-1.5 transition-all duration-200 active:scale-95 animate-pulse-subtle shrink-0"
      >
        <Users className="w-3.5 h-3.5" />
        <span className="hidden sm:inline">Cambiar Usuario</span>
        <span className="sm:hidden">Usuario</span>
        <ChevronDown className={`w-3.5 h-3.5 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {/* Menú Flotante con los 16 usuarios */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-hoja border-2 border-red-500 rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.85)] z-50 p-4 animate-fade-in-up font-sans">
          {/* Cabecera del selector */}
          <div className="flex items-center justify-between pb-3 border-b border-linea mb-3">
            <div>
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-red-600 text-white font-mono text-[10px] font-bold uppercase">
                  Herramienta de Prueba
                </span>
                <span className="text-[11px] text-tinta-suave">16 Usuarios Demo</span>
              </div>
              <h4 className="text-sm font-bold text-tinta font-heading mt-1">
                Alternar Usuario de Sesión
              </h4>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="p-1 rounded-lg text-tinta-suave hover:text-tinta hover:bg-hueco"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Usuario actual y botón rápido "Siguiente" */}
          <div className="p-2.5 rounded-xl bg-papel border border-linea mb-3 flex items-center justify-between gap-2">
            <div className="truncate">
              <span className="text-[10px] uppercase font-bold text-tinta-suave block">Sesión actual:</span>
              <span className="text-xs font-bold text-tinta truncate block">
                {user ? user.full_name : 'No autenticado'}
              </span>
              <span className="text-[10px] text-enlace font-mono">
                {user ? `${user.role} · ${user.email}` : 'Selecciona una cuenta para ingresar'}
              </span>
            </div>
            <button
              onClick={handleNextUser}
              disabled={!!loadingEmail}
              className="px-2.5 py-1.5 rounded-lg bg-red-600 hover:bg-red-700 text-white font-bold text-[11px] whitespace-nowrap shrink-0 shadow-sm transition-colors"
              title="Saltar rápidamente al siguiente usuario demo de la lista"
            >
              Siguiente →
            </button>
          </div>

          {/* Listado con scroll */}
          <div className="max-h-80 overflow-y-auto space-y-3 custom-scrollbar pr-1">
            {/* ── Sección Docentes (4) ── */}
            <div>
              <span className="text-[11px] font-bold text-amber-400 font-heading flex items-center gap-1 mb-1.5">
                <GraduationCap className="w-3.5 h-3.5" /> Docentes Evaluadores (4)
              </span>
              <div className="space-y-1">
                {docentes.map((doc) => {
                  const isActive = user?.email === doc.email
                  const isLoading = loadingEmail === doc.email
                  return (
                    <button
                      key={doc.email}
                      type="button"
                      disabled={!!loadingEmail}
                      onClick={() => handleSelectUser(doc)}
                      className={`w-full text-left p-2 rounded-xl border text-xs flex items-center justify-between transition-all ${
                        isActive
                          ? 'bg-amber-500/15 border-amber-500/50 text-white font-bold ring-1 ring-amber-500/30'
                          : 'bg-hueco hover:bg-linea text-slate-300 border-linea'
                      }`}
                    >
                      <div className="truncate mr-2">
                        <div className="flex items-center gap-1.5">
                          <span className="font-medium text-tinta truncate">{doc.name}</span>
                          {doc.tag && (
                            <span className="text-[9px] px-1 py-0.2 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30 font-mono">
                              {doc.tag}
                            </span>
                          )}
                        </div>
                        <span className="text-[10px] text-tinta-suave block truncate font-mono">
                          {doc.email}
                        </span>
                      </div>
                      {isLoading ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin text-red-400 shrink-0" />
                      ) : isActive ? (
                        <Check className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                      ) : null}
                    </button>
                  )
                })}
              </div>
            </div>

            {/* ── Sección Estudiantes (12) ── */}
            <div>
              <span className="text-[11px] font-bold text-enlace font-heading flex items-center gap-1 mb-1.5">
                <UserIcon className="w-3.5 h-3.5" /> Estudiantes Desarrolladores (12)
              </span>
              <div className="space-y-1">
                {estudiantes.map((est) => {
                  const isActive = user?.email === est.email
                  const isLoading = loadingEmail === est.email
                  return (
                    <button
                      key={est.email}
                      type="button"
                      disabled={!!loadingEmail}
                      onClick={() => handleSelectUser(est)}
                      className={`w-full text-left p-2 rounded-xl border text-xs flex items-center justify-between transition-all ${
                        isActive
                          ? 'bg-hueco border-linea-fuerte text-tinta font-bold ring-1 ring-00DC82/30'
                          : 'bg-hueco hover:bg-linea text-slate-300 border-linea'
                      }`}
                    >
                      <div className="truncate mr-2">
                        <div className="flex items-center gap-1.5">
                          <span className="font-medium text-tinta truncate">{est.name}</span>
                          {est.tag && (
                            <span className="text-[9px] px-1 py-0.2 rounded bg-hueco text-enlace border border-linea-fuerte font-mono">
                              {est.tag}
                            </span>
                          )}
                        </div>
                        <span className="text-[10px] text-tinta-suave block truncate font-mono">
                          {est.email}
                        </span>
                      </div>
                      {isLoading ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin text-red-400 shrink-0" />
                      ) : isActive ? (
                        <Check className="w-3.5 h-3.5 text-enlace shrink-0" />
                      ) : null}
                    </button>
                  )
                })}
              </div>
            </div>
          </div>

          <div className="mt-3 pt-2.5 border-t border-linea text-center text-[10px] text-tinta-suave flex items-center justify-center gap-1">
            <Sparkles className="w-3 h-3 text-red-400" />
            <span>Modo demo: el cambio de cuenta no usa contraseña y se desactiva en producción.</span>
          </div>
        </div>
      )}
    </div>
  )
}

