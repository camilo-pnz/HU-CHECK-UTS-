/**
 * True cuando el texto ya no es el ejemplo cargado: quedó vacío o comparte menos de la
 * mitad de sus palabras. Así los criterios del ejemplo no quedan pegados a otra historia.
 */
export function esOtraHistoria(texto: string, ejemplo: string): boolean {
  const palabras = (t: string) =>
    new Set(t.toLowerCase().match(/[a-záéíóúñü0-9]{4,}/g) ?? [])
  const nuevas = palabras(texto)
  const base = palabras(ejemplo)
  if (nuevas.size === 0) return true
  if (base.size === 0) return false
  let comunes = 0
  base.forEach((p) => {
    if (nuevas.has(p)) comunes += 1
  })
  return comunes / base.size < 0.5
}
