import { useQuery } from '@tanstack/react-query'

interface HealthResponse {
  status: string
  version: string
}

async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch('/api/health')
  if (!res.ok) throw new Error('Backend no disponible')
  return res.json()
}

export default function App() {
  const { data: health, isLoading, isError } = useQuery({
    queryKey: ['health'],
    queryFn: fetchHealth,
    retry: false,
  })

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8 relative overflow-hidden">

      {/* Fondo con gradiente y burbujas de color */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-blue-600/20 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-indigo-600/20 rounded-full blur-3xl" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-violet-600/10 rounded-full blur-2xl" />
      </div>

      {/* Tarjeta principal */}
      <div className="glass-card max-w-2xl w-full text-center animate-fade-in-up">

        {/* Logo / ícono */}
        <div className="flex justify-center mb-6">
          <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-500 to-indigo-600
                          flex items-center justify-center text-4xl shadow-2xl animate-pulse-glow">
            ✅
          </div>
        </div>

        {/* Título */}
        <h1 className="text-4xl font-extrabold tracking-tight mb-2
                       bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
          HU-CHECK UTS
        </h1>
        <p className="text-surface-border text-lg mb-1 text-slate-300">
          Evaluación inteligente de calidad de historias de usuario
        </p>
        <p className="text-sm text-slate-500 mb-8">
          Universidad de Trabajo Social · Trabajo de Grado 2026-2
        </p>

        {/* Estado del backend */}
        <div className="flex justify-center mb-8">
          {isLoading && (
            <span className="badge bg-yellow-500/20 text-yellow-300 border border-yellow-500/30">
              <span className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse" />
              Conectando con el backend…
            </span>
          )}
          {isError && (
            <span className="badge bg-red-500/20 text-red-300 border border-red-500/30">
              <span className="w-2 h-2 rounded-full bg-red-400" />
              Backend no disponible (modo desarrollo)
            </span>
          )}
          {health && (
            <span className="badge bg-green-500/20 text-green-300 border border-green-500/30">
              <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
              API conectada · v{health.version}
            </span>
          )}
        </div>

        {/* Sprint info */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          {[
            { label: 'Sprint Actual', value: '0', sub: 'Bases del proyecto' },
            { label: 'Total Sprints', value: '8', sub: '~16 semanas' },
            { label: 'Estado', value: 'En curso', sub: '2026-2' },
          ].map((item) => (
            <div key={item.label} className="rounded-xl bg-white/5 border border-white/10 p-4">
              <p className="text-2xl font-bold text-blue-400">{item.value}</p>
              <p className="text-xs font-medium text-slate-300">{item.label}</p>
              <p className="text-xs text-slate-500">{item.sub}</p>
            </div>
          ))}
        </div>

        {/* CTA */}
        <button
          id="btn-start"
          className="btn-primary"
          onClick={() => alert('¡El proyecto está en construcción! Sprint 1 próximamente.')}
        >
          Comenzar evaluación →
        </button>
      </div>

      {/* Footer */}
      <p className="mt-8 text-xs text-slate-600 animate-fade-in-up" style={{ animationDelay: '0.3s' }}>
        Sprint 0 · Bases del proyecto · HU-CHECK UTS © 2026
      </p>
    </div>
  )
}
