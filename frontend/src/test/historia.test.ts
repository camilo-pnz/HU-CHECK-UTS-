import { describe, expect, it } from 'vitest'
import { esOtraHistoria } from '../utils/historia'

const EJEMPLO =
  'Como estudiante quiero iniciar sesión con mi correo institucional para consultar mis notas.'

describe('esOtraHistoria (criterios del ejemplo en el Constructor)', () => {
  it('el texto del ejemplo, o con un pequeño ajuste, sigue siendo la misma historia', () => {
    expect(esOtraHistoria(EJEMPLO, EJEMPLO)).toBe(false)
    expect(esOtraHistoria(EJEMPLO.replace('notas', 'calificaciones'), EJEMPLO)).toBe(false)
  })

  it('un texto vacío o una historia distinta retiran los criterios del ejemplo', () => {
    expect(esOtraHistoria('', EJEMPLO)).toBe(true)
    expect(
      esOtraHistoria(
        'Como docente quiero descargar en Excel las notas del primer corte para registrarlas.',
        EJEMPLO
      )
    ).toBe(true)
  })
})
