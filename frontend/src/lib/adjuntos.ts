/**
 * Adjuntos (imagen / GIF / sticker), respuestas e invitaciones a álbum en comentarios y mensajes.
 *
 * El backend los guarda en campos propios (`respuesta_a`, `media_url`, `media_tipo`, `album_id`).
 * Antes viajaban codificados dentro del texto (tokens U+2063 al final, o el enlace /albumes/{id});
 * esos mensajes y comentarios viejos se siguen leyendo con `decodificarLegado` / `albumDeTextoLegado`.
 */
import type { Comentario, Mensaje, TipoMedia } from '../types/api'

export type TipoMediaComentario = TipoMedia

export interface MediaComentario {
  tipo: TipoMediaComentario
  /** URL (imagen / gif) o el emoji (sticker). */
  valor: string
}

export interface ContenidoLeido {
  /** Texto visible: sin tokens viejos ni el relleno de ancho cero. */
  texto: string
  respuestaA: number | null
  media: MediaComentario | null
}

const SEP = '⁣'
const ANCHO_CERO = /​/g

/** Formato viejo: "hola" + SEP + "r:12" + SEP + "m:gif:https://…". */
export function decodificarLegado(raw: string): ContenidoLeido {
  if (!raw.includes(SEP)) return { texto: raw.replace(ANCHO_CERO, '').trim(), respuestaA: null, media: null }
  const [texto, ...tokens] = raw.split(SEP)
  let respuestaA: number | null = null
  let media: MediaComentario | null = null
  for (const t of tokens) {
    if (t.startsWith('r:')) {
      const n = Number(t.slice(2))
      if (Number.isFinite(n)) respuestaA = n
    } else if (t.startsWith('m:')) {
      const resto = t.slice(2)
      const i = resto.indexOf(':')
      const tipo = resto.slice(0, i)
      if (i > 0 && (tipo === 'imagen' || tipo === 'gif' || tipo === 'sticker')) media = { tipo, valor: resto.slice(i + 1) }
    }
  }
  return { texto: texto.replace(ANCHO_CERO, '').trim(), respuestaA, media }
}

function mediaDe(url: string | null | undefined, tipo: TipoMedia | null | undefined): MediaComentario | null {
  return url && tipo ? { tipo, valor: url } : null
}

/** Texto, respuesta y adjunto de un comentario (campos reales; si no hay, el formato viejo). */
export function leerComentario(c: Pick<Comentario, 'texto'> & Partial<Pick<Comentario, 'respuesta_a' | 'media_url' | 'media_tipo'>>): ContenidoLeido {
  const legado = decodificarLegado(c.texto ?? '')
  return {
    texto: legado.texto,
    respuestaA: c.respuesta_a ?? legado.respuestaA,
    media: mediaDe(c.media_url, c.media_tipo) ?? legado.media,
  }
}

/** Texto y adjunto de un mensaje directo. */
export function leerMensaje(m: Pick<Mensaje, 'texto'> & Partial<Pick<Mensaje, 'media_url' | 'media_tipo'>>): { texto: string; media: MediaComentario | null } {
  const legado = decodificarLegado(m.texto ?? '')
  return { texto: legado.texto, media: mediaDe(m.media_url, m.media_tipo) ?? legado.media }
}

const RE_ALBUM = /\/albumes\/(\d+)\b/

/** Invitaciones viejas: texto "📸 Te invité a «…»" con el enlace /albumes/{id}. */
export function albumDeTextoLegado(texto: string | null | undefined): number | null {
  if (!texto || !texto.startsWith('📸 Te invité a «')) return null
  const m = RE_ALBUM.exec(texto)
  return m ? Number(m[1]) : null
}

/** Álbum al que invita un mensaje (album_id, o el formato viejo en el texto). */
export function albumDeMensaje(m: Pick<Mensaje, 'texto'> & Partial<Pick<Mensaje, 'album_id'>>): number | null {
  return m.album_id ?? albumDeTextoLegado(m.texto)
}

export interface HiloComentario {
  comentario: Comentario
  respuestas: Comentario[]
}

/** Agrupa: comentarios raíz en orden + sus respuestas (también las de respuestas) debajo. */
export function agruparHilos(lista: Comentario[]): HiloComentario[] {
  const porId = new Map(lista.map((c) => [c.id, c]))
  const raizDe = (c: Comentario): number => {
    let actual = c
    const visto = new Set<number>()
    for (;;) {
      const padre = leerComentario(actual).respuestaA
      const p = padre !== null ? porId.get(padre) : undefined
      if (!p || visto.has(p.id)) return actual.id
      visto.add(actual.id)
      actual = p
    }
  }
  const hilos = new Map<number, HiloComentario>()
  for (const c of lista) {
    if (raizDe(c) === c.id) hilos.set(c.id, { comentario: c, respuestas: [] })
  }
  for (const c of lista) {
    const r = raizDe(c)
    if (r !== c.id) hilos.get(r)?.respuestas.push(c)
  }
  return [...hilos.values()]
}

export const STICKERS = [
  '🔥', '😂', '😍', '🥹', '😭', '😎', '🤯', '🥳', '❤️', '💜', '💀', '🙌',
  '👏', '🫶', '✨', '💯', '🎉', '🤝', '😴', '🤔', '😅', '🥰', '🫡', '🌈',
  '🍕', '☕', '🐶', '🐱', '🌮', '🎶', '⚡', '🚀',
]
