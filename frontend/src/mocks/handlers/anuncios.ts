/** Anuncios del feed (como anuncio_router.py): catálogo fijo y "ocultar" por cuenta. */
import type { Anuncio } from '../../types/api'
import { notFound } from '../rules'
import { route } from '../server'
import { idParam } from './util'

const CATALOGO: Anuncio[] = [
  {
    id: 1,
    anunciante: 'Café del Puerto',
    logo: '☕',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-cafe/1080/1080',
    titulo: '2x1 en cafés de especialidad',
    texto: 'Todos los martes en nuestras sucursales. Mostrá este anuncio en caja.',
    cta: 'Ver sucursales',
    url_destino: 'https://example.com/cafe',
  },
  {
    id: 2,
    anunciante: 'RunFast',
    logo: '👟',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-run/1080/1080',
    titulo: 'Zapatillas para tu próximo 10K',
    texto: 'Envío gratis y 6 cuotas sin interés.',
    cta: 'Comprar',
    url_destino: 'https://example.com/run',
  },
  {
    id: 3,
    anunciante: 'Mochila Viajes',
    logo: '✈️',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-viaje/1080/1080',
    titulo: 'Escapadas de fin de semana',
    texto: 'Paquetes a la costa y a las sierras desde $89.000.',
    cta: 'Ver paquetes',
    url_destino: 'https://example.com/viajes',
  },
  {
    id: 4,
    anunciante: 'Aprendé Foto',
    logo: '📷',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-foto/1080/1080',
    titulo: 'Curso online de fotografía con celular',
    texto: 'Sacá mejores fotos para tus álbumes en 4 clases cortas.',
    cta: 'Inscribirme',
    url_destino: 'https://example.com/foto',
  },
]

route('GET', '/anuncios', ({ db, yo, query }) => {
  const limit = Math.min(50, Math.max(1, Number(query.get('limit') ?? 10) || 10))
  return CATALOGO.filter((a) => !db.anunciosOcultos.includes(`${yo}:${a.id}`)).slice(0, limit)
})

route('POST', '/anuncios/{id}/ocultar', ({ db, yo, params }) => {
  const id = idParam(params, 'id')
  if (!CATALOGO.some((a) => a.id === id)) throw notFound('Anuncio no encontrado')
  const k = `${yo}:${id}`
  if (!db.anunciosOcultos.includes(k)) db.anunciosOcultos.push(k)
  return undefined
})
