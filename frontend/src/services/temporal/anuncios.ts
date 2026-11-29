// TEMPORAL — Hueco 16: publicidad en el feed (docs/TEMPORAL.md).
// El backend no tiene anuncios todavía: el catálogo vive acá y se rota en el cliente.
// Con backend real esto pasaría a GET /anuncios?limit=… (mismo tipo `Anuncio`).
import { temporal } from '../../config/env'

export interface Anuncio {
  id: string
  /** Nombre que se muestra como "autor" del anuncio */
  anunciante: string
  /** Inicial/emoji para el avatar del anunciante */
  logo: string
  url_imagen: string
  titulo: string
  texto: string
  /** Texto del botón de acción ("Ver más", "Comprar"…) */
  cta: string
  /** Destino externo; se abre en una pestaña nueva */
  url_destino: string
}

const CATALOGO: Anuncio[] = [
  {
    id: 'ad-cafe',
    anunciante: 'Café del Puerto',
    logo: '☕',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-cafe/1080/1080',
    titulo: '2x1 en cafés de especialidad',
    texto: 'Todos los martes en nuestras sucursales. Mostrá este anuncio en caja.',
    cta: 'Ver sucursales',
    url_destino: 'https://example.com/cafe',
  },
  {
    id: 'ad-zapas',
    anunciante: 'RunFast',
    logo: '👟',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-run/1080/1080',
    titulo: 'Zapatillas para tu próximo 10K',
    texto: 'Envío gratis y 6 cuotas sin interés.',
    cta: 'Comprar',
    url_destino: 'https://example.com/run',
  },
  {
    id: 'ad-viajes',
    anunciante: 'Mochila Viajes',
    logo: '✈️',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-viaje/1080/1080',
    titulo: 'Escapadas de fin de semana',
    texto: 'Paquetes a la costa y a las sierras desde $89.000.',
    cta: 'Ver paquetes',
    url_destino: 'https://example.com/viajes',
  },
  {
    id: 'ad-cursos',
    anunciante: 'Aprendé Foto',
    logo: '📷',
    url_imagen: 'https://picsum.photos/seed/keepsy-ad-foto/1080/1080',
    titulo: 'Curso online de fotografía con celular',
    texto: 'Sacá mejores fotos para tus álbumes en 4 clases cortas.',
    cta: 'Inscribirme',
    url_destino: 'https://example.com/foto',
  },
]

/** Cada cuántas publicaciones aparece un anuncio en el feed. */
export const ANUNCIO_CADA = 5

const CLAVE_OCULTOS = 'keepsy.anuncios.ocultos'

function leerOcultos(): Set<string> {
  try {
    const raw = localStorage.getItem(CLAVE_OCULTOS)
    return new Set(raw ? (JSON.parse(raw) as string[]) : [])
  } catch {
    return new Set()
  }
}

/** Anuncios activos (sin los que el usuario ocultó). Vacío si el flag está apagado. */
export function anunciosActivos(): Anuncio[] {
  if (!temporal.anuncios) return []
  const ocultos = leerOcultos()
  return CATALOGO.filter((a) => !ocultos.has(a.id))
}

/** "Ocultar anuncio": no vuelve a aparecer en este dispositivo. */
export function ocultarAnuncio(id: string): void {
  const ocultos = leerOcultos()
  ocultos.add(id)
  try {
    localStorage.setItem(CLAVE_OCULTOS, JSON.stringify([...ocultos]))
  } catch {
    /* almacenamiento no disponible */
  }
}
