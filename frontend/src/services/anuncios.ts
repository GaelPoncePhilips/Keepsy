/** Publicidad en el feed. */
import type { Anuncio } from '../types/api'
import { api } from './client'

/** Cada cuántas publicaciones aparece un anuncio en el feed. */
export const ANUNCIO_CADA = 5

/** GET /anuncios?limit → Anuncio[] activos (sin los que oculté) */
export const anuncios = (limit = 10) => api.get<Anuncio[]>('/anuncios', { limit })

/** POST /anuncios/{id}/ocultar → 204. No vuelve a aparecer para esta cuenta */
export const ocultarAnuncio = (id: number) => api.post<void>(`/anuncios/${id}/ocultar`)
