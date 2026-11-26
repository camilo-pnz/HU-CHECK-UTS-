import React, { useState, useEffect, useCallback } from 'react'
import { mensajeDeError } from '../api/client'
import { createPortal } from 'react-dom'
import { authApi } from '../api'
import { useAppStore } from '../store'
import { useModoDemo } from '../hooks/useModoDemo'
import { UserRole } from '../types'
import { X, LogIn, UserPlus, Sparkles, Loader2, KeyRound, Mail, User } from 'lucide-react'

export const AuthModal: React.FC = () => {
  const {
    isAuthModalOpen,
    authModalMode,
    openAuthModal,
    closeAuthModal,
    login,
    addToast,
  } = useAppStore()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [role, setRole] = useState<UserRole>('ESTUDIANTE')
  const [codigoInvitacion, setCodigoInvitacion] = useState('')
  const modoDemo = useModoDemo()
  const [loading, setLoading] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  // Limpiar campos del formulario
  const resetForm = useCallback(() => {
    setEmail('')
    setPassword('')
    setFullName('')
    setRole('ESTUDIANTE')
    setCodigoInvitacion('')
    setErrorMessage(null)
  }, [])

  const handleClose = useCallback(() => {
    resetForm()
    closeAuthModal()
  }, [resetForm, closeAuthModal])

  const handleSwitchMode = (mode: 'login' | 'register') => {
    openAuthModal(mode)
    resetForm()
  }

  // Limpiar campos cuando el modal se abre o cierra
  useEffect(() => {
    if (!isAuthModalOpen) {
      resetForm()
    }
  }, [isAuthModalOpen, resetForm])

  // Cierre con Escape
  useEffect(() => {
    if (!isAuthModalOpen) return
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') handleClose()
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isAuthModalOpen, handleClose])

  // Bloquear scroll de fondo
  useEffect(() => {
    if (isAuthModalOpen) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => {
      document.body.style.overflow = ''
    }
  }, [isAuthModalOpen])

  if (!isAuthModalOpen) return null

  const isLogin = authModalMode === 'login'

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setErrorMessage(null)

    try {
      if (isLogin) {
        const res = await authApi.login(email, password)
        login(res.access_token, res.user)
        addToast('success', `¡Bienvenido de nuevo, ${res.user.full_name}!`)
      } else {
        const res = await authApi.register({
          email,
          password,
          full_name: fullName,
          role,
          codigo_invitacion: role === 'DOCENTE' ? codigoInvitacion : undefined,
        })
        login(res.access_token, res.user)
        addToast('success', `¡Cuenta creada exitosamente! Bienvenido, ${res.user.full_name}`)
      }
      handleClose()
    } catch (err) {
      const msg = mensajeDeError(
        err,
        isLogin
          ? 'Error al iniciar sesión. Verifica credenciales.'
          : 'Error al registrar usuario. Verifica los campos.'
      )
      setErrorMessage(msg)
      addToast('error', msg)
    } finally {
      setLoading(false)
    }
  }

  // Acceso rápido con las cuentas demo (solo si el backend tiene DEMO_MODE activo)
  const handleQuickDemo = async (demoEmail: string) => {
    setLoading(true)
    setErrorMessage(null)
    try {
      const res = await authApi.demoLogin(demoEmail)
      login(res.access_token, res.user)
      addToast('success', `Sesión iniciada como ${res.user.full_name}`)
      handleClose()
    } catch (err) {
      const msg = mensajeDeError(err, 'No se pudo activar el usuario demo.')
      setErrorMessage(msg)
      addToast('error', msg)
    } finally {
      setLoading(false)
    }
  }

  return createPortal(
    <div
      id="auth-modal-backdrop"
      className="legacy-dark dark fixed inset-0 z-50 flex items-center justify-center p-4 bg-velo backdrop-blur-md animate-fade-in"
      onClick={(e) => {
        if (e.target === e.currentTarget) handleClose()
      }}
    >
      <div
        className="relative w-full max-w-md bg-hoja border border-linea rounded-2xl shadow-[0_25px_60px_-15px_rgba(0,0,0,0.85)] overflow-hidden p-6 sm:p-7 animate-fade-in-up border-t-4 border-t-enlace"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Botón cerrar */}
        <button
          id="btn-close-auth-modal"
          onClick={handleClose}
          className="absolute top-4 right-4 p-1.5 rounded-lg text-tinta-suave hover:text-tinta hover:bg-hueco transition-colors"
          title="Cerrar (Esc)"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Selector de modo Login / Register */}
        <div className="flex p-1 bg-papel rounded-xl border border-linea mb-5">
          <button
            type="button"
            onClick={() => handleSwitchMode('login')}
            className={`flex-1 py-2 text-xs font-heading font-bold rounded-lg flex items-center justify-center gap-2 transition-all ${
              isLogin
                ? 'bg-hueco text-enlace border border-linea-fuerte shadow-sm'
                : 'text-tinta-suave hover:text-tinta'
            }`}
          >
            <LogIn className="w-3.5 h-3.5" />
            Iniciar Sesión
          </button>
          <button
            type="button"
            onClick={() => handleSwitchMode('register')}
            className={`flex-1 py-2 text-xs font-heading font-bold rounded-lg flex items-center justify-center gap-2 transition-all ${
              !isLogin
                ? 'bg-hueco text-enlace border border-linea-fuerte shadow-sm'
                : 'text-tinta-suave hover:text-tinta'
            }`}
          >
            <UserPlus className="w-3.5 h-3.5" />
            Crear Cuenta
          </button>
        </div>

        {/* Título */}
        <div className="mb-5 text-center">
          <h2 className="text-xl font-heading font-extrabold text-tinta">
            {isLogin ? 'Portal Institucional HU-CHECK' : 'Registro de Usuario UTS'}
          </h2>
          <p className="text-xs text-tinta-suave mt-1 font-sans">
            {isLogin
              ? 'Accede a tus proyectos e historias evaluadas con tu cuenta'
              : 'Gestiona historias de usuario con evaluación inteligente bajo estándares UTS'}
          </p>
        </div>

        {/* Acceso Rápido Demo (1-Click): solo con el modo demo del backend */}
        {modoDemo && (
        <div className="mb-5 p-3.5 rounded-xl bg-papel border border-linea">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[10px] uppercase font-bold tracking-wider text-enlace flex items-center gap-1.5 font-mono">
              <Sparkles className="w-3.5 h-3.5 text-enlace" /> Cuentas de prueba (modo demo)
            </span>
          </div>

          <div className="grid grid-cols-2 gap-2 mb-2.5">
            <button
              type="button"
              disabled={loading}
              onClick={() => handleQuickDemo('estudiante@correo.uts.edu.co')}
              className="text-xs font-heading font-bold py-2 px-2.5 rounded-xl bg-hueco hover:bg-linea text-enlace border border-linea hover:border-linea-fuerte transition-all text-center flex items-center justify-center gap-1.5 active:scale-95"
            >
              🎓 Estudiante Demo
            </button>
            <button
              type="button"
              disabled={loading}
              onClick={() => handleQuickDemo('docente@correo.uts.edu.co')}
              className="text-xs font-heading font-bold py-2 px-2.5 rounded-xl bg-hueco hover:bg-hueco text-enlace border border-linea-fuerte transition-all text-center flex items-center justify-center gap-1.5 active:scale-95 shadow-sm"
            >
              👨‍🏫 Docente Demo
            </button>
          </div>

          <div>
            <select
              onChange={(e) => {
                if (!e.target.value) return
                const [, selEmail] = e.target.value.split('|')
                handleQuickDemo(selEmail)
              }}
              defaultValue=""
              className="w-full text-xs py-1.5 px-2.5 rounded-lg bg-hoja text-tinta-suave border border-linea focus:outline-none focus:border-enlace font-sans cursor-pointer"
            >
              <option value="" disabled>-- O elige entre los 16 usuarios demo disponibles --</option>
              <optgroup label="👨‍🏫 Docentes Evaluadores (4)">
                <option value="DOCENTE|docente@correo.uts.edu.co|Prof. Carlos Mantilla">Prof. Carlos Mantilla (Principal)</option>
                <option value="DOCENTE|docente.alvarez@correo.uts.edu.co|Prof. Martha Álvarez">Prof. Martha Álvarez (Calidad Software)</option>
                <option value="DOCENTE|docente.rodriguez@correo.uts.edu.co|Prof. Javier Rodríguez">Prof. Javier Rodríguez (Metodologías Ágiles)</option>
                <option value="DOCENTE|docente.valencia@correo.uts.edu.co|Prof. Elena Valencia">Prof. Elena Valencia (Arquitectura Software)</option>
              </optgroup>
              <optgroup label="🎓 Estudiantes (12)">
                <option value="ESTUDIANTE|estudiante@correo.uts.edu.co|Estudiante Demo Principal">Estudiante Demo Principal</option>
                <option value="ESTUDIANTE|estudiante.andres@correo.uts.edu.co|Andrés Felipe Gómez">Andrés Felipe Gómez</option>
                <option value="ESTUDIANTE|estudiante.camila@correo.uts.edu.co|Camila Andrea Morales">Camila Andrea Morales</option>
                <option value="ESTUDIANTE|estudiante.diego@correo.uts.edu.co|Diego Fernando Castro">Diego Fernando Castro</option>
                <option value="ESTUDIANTE|estudiante.laura@correo.uts.edu.co|Laura Sofía Mendoza">Laura Sofía Mendoza</option>
                <option value="ESTUDIANTE|estudiante.mateo@correo.uts.edu.co|Mateo Alejandro Rueda">Mateo Alejandro Rueda</option>
                <option value="ESTUDIANTE|estudiante.valentina@correo.uts.edu.co|Valentina Ortiz Ríos">Valentina Ortiz Ríos</option>
                <option value="ESTUDIANTE|estudiante.sebastian@correo.uts.edu.co|Sebastián Camilo Silva">Sebastián Camilo Silva</option>
                <option value="ESTUDIANTE|estudiante.mariana@correo.uts.edu.co|Mariana Lucía Peña">Mariana Lucía Peña</option>
                <option value="ESTUDIANTE|estudiante.julian@correo.uts.edu.co|Julián David Duarte">Julián David Duarte</option>
                <option value="ESTUDIANTE|estudiante.gabriela@correo.uts.edu.co|Gabriela María Torres">Gabriela María Torres</option>
                <option value="ESTUDIANTE|estudiante.nicolas@correo.uts.edu.co|Nicolás Esteban Vargas">Nicolás Esteban Vargas</option>
              </optgroup>
            </select>
          </div>
        </div>
        )}

        {/* Error alert */}
        {errorMessage && (
          <div className="mb-4 p-3 rounded-xl bg-arcilla-fondo border border-arcilla text-arcilla text-xs flex items-center gap-2">
            <span>⚠️</span>
            <span>{errorMessage}</span>
          </div>
        )}

        {/* Formulario */}
        <form onSubmit={handleSubmit} className="space-y-3.5">
          {!isLogin && (
            <div>
              <label className="label text-tinta-suave">Nombre Completo</label>
              <div className="relative">
                <User className="w-4 h-4 text-tinta-suave absolute left-3.5 top-3" />
                <input
                  type="text"
                  required
                  placeholder="Ej. Camila Morales"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="input pl-10 bg-papel border-linea text-tinta focus:border-enlace"
                />
              </div>
            </div>
          )}

          <div>
            <label className="label text-tinta-suave">Correo Electrónico Institucional</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-tinta-suave absolute left-3.5 top-3" />
              <input
                type="email"
                required
                placeholder="correo@uts.edu.co"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                className="input pl-10 bg-papel border-linea text-tinta focus:border-enlace"
              />
            </div>
          </div>

          <div>
            <label className="label text-tinta-suave">Contraseña</label>
            <div className="relative">
              <KeyRound className="w-4 h-4 text-tinta-suave absolute left-3.5 top-3" />
              <input
                type="password"
                required
                placeholder="Mínimo 6 caracteres"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete={isLogin ? 'current-password' : 'new-password'}
                className="input pl-10 bg-papel border-linea text-tinta focus:border-enlace"
                minLength={6}
              />
            </div>
          </div>

          {!isLogin && (
            <div>
              <label htmlFor="rol-registro" className="label text-tinta-suave">
                Rol en el Proyecto
              </label>
              <select
                id="rol-registro"
                value={role}
                onChange={(e) => setRole(e.target.value as UserRole)}
                className="input bg-papel border-linea text-tinta focus:border-enlace"
              >
                <option value="ESTUDIANTE" className="bg-hoja text-tinta">Estudiante / Desarrollador</option>
                <option value="DOCENTE" className="bg-hoja text-tinta">Docente / Evaluador</option>
              </select>
            </div>
          )}

          {!isLogin && role === 'DOCENTE' && (
            <div>
              <label htmlFor="codigo-invitacion" className="label text-tinta-suave">
                Código de invitación docente
              </label>
              <div className="relative">
                <KeyRound className="w-4 h-4 text-tinta-suave absolute left-3.5 top-3" />
                <input
                  id="codigo-invitacion"
                  type="password"
                  required
                  placeholder="Lo entrega la coordinación del programa"
                  value={codigoInvitacion}
                  onChange={(e) => setCodigoInvitacion(e.target.value)}
                  autoComplete="off"
                  className="input pl-10 bg-papel border-linea text-tinta focus:border-enlace"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full btn-primary flex items-center justify-center gap-2 py-3 mt-2 shadow-[0_0_20px_rgba(195,215,48,0.35)]"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin text-sobre-accion" />
            ) : isLogin ? (
              <>
                <LogIn className="w-4 h-4 text-sobre-accion" /> Iniciar Sesión
              </>
            ) : (
              <>
                <UserPlus className="w-4 h-4 text-sobre-accion" /> Crear Cuenta
              </>
            )}
          </button>
        </form>
      </div>
    </div>,
    document.body
  )
}
