/** GIFs simulados (deterministas) para el modo mock. */
import type { Gif } from '../../services/gifs'
import { route } from '../server'

const TEMAS = ['gato', 'perro', 'risa', 'aplausos', 'baile', 'fiesta', 'café', 'lluvia', 'playa', 'fútbol']
const TONOS = ['feliz', 'loco', 'tierno', 'épico']

const GIFS: Gif[] = Array.from({ length: 30 }, (_, i) => {
  const ancho = 200 + (i % 3) * 40
  const alto = 200
  return {
    id: `mock-gif-${i + 1}`,
    titulo: `${TEMAS[i % TEMAS.length]} ${TONOS[i % TONOS.length]}`,
    url: `https://picsum.photos/seed/keepsy-gif-${i + 1}/${ancho * 2}/${alto * 2}`,
    preview_url: `https://picsum.photos/seed/keepsy-gif-${i + 1}/${ancho}/${alto}`,
    ancho,
    alto,
  }
})

route('GET', '/gifs', ({ query }) => {
  const q = (query.get('q') ?? '').trim().toLowerCase()
  const limit = Math.min(50, Math.max(1, Number(query.get('limit') ?? 24) || 24))
  const offset = Math.max(0, Number(query.get('offset') ?? 0) || 0)
  const lista = q ? GIFS.filter((g) => g.titulo.toLowerCase().includes(q)) : GIFS
  return lista.slice(offset, offset + limit)
})
