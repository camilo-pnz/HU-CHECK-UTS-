import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { TeamPanel } from '../components/TeamPanel'
import { RubricAdminView } from '../components/RubricAdminView'
import { useAppStore } from '../store'
import type { Project, RubricAdminState, Team, User } from '../types'

const datos = vi.hoisted(() => ({ equipos: [] as Team[] }))

const RUBRICA: RubricAdminState = {
  archivo_activo: 'rubrica_v3.yml',
  version_activa: '2.0.0+1d',
  reglas_desactivadas: ['C001'],
  versiones: [
    { archivo: 'rubrica_v2.yml', version: '1.3.0', agregacion: 'descuentos', activa: false },
    { archivo: 'rubrica_v3.yml', version: '2.0.0', agregacion: 'topes', activa: true },
  ],
  dimensiones: [
    {
      dimension: 'claridad',
      descripcion: '',
      peso: 0.32,
      reglas: [
        { id: 'C001', nombre: 'Término vago', descripcion: '', severidad: 'MAYOR', activa: false, protegida: false },
        { id: 'SEC001', nombre: 'Inyección', descripcion: '', severidad: 'CRÍTICO', activa: true, protegida: true },
      ],
    },
  ],
  cambios: [
    { fecha: '2026-11-28T10:00:00Z', accion: 'REGLA_DESACTIVADA', detalle: 'Regla C001 apagada', usuario: 'Admin' },
  ],
}

vi.mock('../api', async (original) => ({
  ...(await original<typeof import('../api')>()),
  teamsApi: { list: vi.fn(async () => datos.equipos) },
  rubricaAdminApi: { get: vi.fn(async () => RUBRICA) },
}))

const PROYECTO: Project = {
  id: 1,
  name: 'Proyecto',
  description: null,
  status: 'ACTIVO',
  owner_id: 10,
  docente_id: 20,
  estudiante_id: 10,
  created_at: '',
  updated_at: '',
}

function usuario(id: number, role: User['role']): User {
  return { id, email: `u${id}@uts.edu.co`, full_name: `Usuario ${id}`, role, is_active: true } as User
}

function montar(ui: React.ReactElement) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>)
}

describe('Equipo del proyecto (Sprint 10)', () => {
  beforeEach(() => {
    datos.equipos = []
  })

  it('el dueño puede crear equipos', async () => {
    useAppStore.setState({ user: usuario(10, 'ESTUDIANTE') })
    montar(<TeamPanel project={PROYECTO} />)
    expect(await screen.findByRole('button', { name: /crear equipo/i })).toBeInTheDocument()
  })

  it('un miembro ve el equipo pero no lo administra', async () => {
    datos.equipos = [
      { id: 5, project_id: 1, name: 'Equipo 1', members: [{ user_id: 30, full_name: 'Ana Ruiz', email: 'ana@uts.edu.co' }] },
    ]
    useAppStore.setState({ user: usuario(30, 'ESTUDIANTE') })
    montar(<TeamPanel project={PROYECTO} />)
    expect(await screen.findByText(/Ana Ruiz/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /crear equipo/i })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /quitar/i })).not.toBeInTheDocument()
  })
})

describe('Administración de la rúbrica (Sprint 10)', () => {
  it('muestra la versión activa, las reglas apagadas y la bitácora', async () => {
    montar(<RubricAdminView />)
    expect(await screen.findByText('Versión activa: 2.0.0+1d')).toBeInTheDocument()
    expect(screen.getByRole('checkbox', { name: /apagada/i })).not.toBeChecked()
    expect(screen.getByText('Siempre activa')).toBeInTheDocument()
    expect(screen.getByText(/Regla C001 apagada/)).toBeInTheDocument()
  })
})
