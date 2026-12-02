/** Búsqueda de GIFs (proxy del backend a GIPHY). */
import { api } from './client'

export interface Gif {
  id: string
  titulo: string
  url: string
  preview_url: string
  ancho: number
  alto: number
}

/** GET /gifs?q=&limit=&offset= → Gif[] (tendencias si q está vacío). 503 si GIPHY no está configurado. */
export const buscarGifs = (q: string, offset = 0, limit = 24) => api.get<Gif[]>('/gifs', { q: q.trim(), limit, offset })
