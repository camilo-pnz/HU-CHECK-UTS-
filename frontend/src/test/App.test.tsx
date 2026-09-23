import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from '../App'

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  })
  return render(
    <QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>,
  )
}

describe('App', () => {
  it('muestra el título HU-CHECK UTS', () => {
    renderWithProviders(<App />)
    expect(screen.getByText('HU-CHECK UTS')).toBeInTheDocument()
  })

  it('muestra el botón de comenzar evaluación', () => {
    renderWithProviders(<App />)
    expect(screen.getByRole('button', { name: /comenzar evaluación/i })).toBeInTheDocument()
  })
})
