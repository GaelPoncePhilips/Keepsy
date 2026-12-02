import { parseFecha } from '../../lib/time'
import { ApiError } from '../../services/client'
import { albumDeMensaje, decodificarLegado, leerMensaje } from '../../lib/adjuntos'
import type { Conversacion, EstadoMensaje, Mensaje, TipoMedia, UsuarioResumen } from '../../types/api'

/** Participantes que no soy yo. */
export function otros(c: Conversacion, yoId: number): UsuarioResumen[] {
  const r = c.participantes.filter((p) => p.id !== yoId)
  return r.length ? r : c.participantes
}

/** Nombre visible: grupo → nombre o lista de usernames; 1 a 1 → username del otro. */
export function nombreConversacion(c: Conversacion, yoId: number): string {
  const o = otros(c, yoId)
  if (c.es_grupal) return c.nombre?.trim() || o.map((p) => p.username).join(', ')
  return o[0]?.username ?? 'Conversación'
}

export function esStatus(e: unknown, ...codes: number[]): boolean {
  return e instanceof ApiError && codes.includes(e.status)
}

// ---------- Acciones sobre mensajes (responder, reaccionar, editar, estado)

/** "lunes, 1 de diciembre de 2026, 23:06" */
export function fechaHoraLarga(iso: string): string {
  return parseFecha(iso).toLocaleString('es-AR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' })
}

export const ICONO_ESTADO: Record<EstadoMensaje, string> = { enviado: 'check', recibido: 'done_all', leido: 'done_all' }

export function etiquetaEstado(e: EstadoMensaje, grupal: boolean): string {
  if (e === 'leido') return grupal ? 'Leído por todos' : 'Leído'
  if (e === 'recibido') return grupal ? 'Recibido por todos' : 'Recibido'
  return 'Enviado'
}

/** Texto visible de un mensaje (sin adjuntos ni el relleno invisible de los mensajes viejos solo-adjunto). */
export function textoVisible(m: Pick<Mensaje, 'texto'>): string {
  return leerMensaje(m).texto
}

/** Resumen corto para citar un mensaje en una respuesta. */
export function resumenMensaje(
  texto: string | null,
  tienePost: boolean,
  tieneStory: boolean,
  mediaTipo: TipoMedia | null = null,
  tieneAlbum = false,
): string {
  const legado = decodificarLegado(texto ?? '')
  const t = legado.texto
  if (t && !tieneAlbum) return t.length > 90 ? `${t.slice(0, 90)}…` : t
  const tipo = mediaTipo ?? legado.media?.tipo ?? null
  if (tipo) return tipo === 'sticker' ? 'Sticker' : tipo === 'gif' ? 'GIF' : 'Foto'
  if (tieneAlbum) return 'Invitación a un álbum'
  if (tienePost) return 'Publicación'
  if (tieneStory) return 'Story'
  return 'Mensaje'
}

/** Solo se edita el texto puro: sin adjunto, invitación a álbum ni post compartido. */
export function esEditable(m: Mensaje): boolean {
  if (m.post_id !== null || albumDeMensaje(m) !== null) return false
  const d = leerMensaje(m)
  return !d.media && d.texto !== ''
}

/** Agrupa las reacciones por emoji: [{ emoji, n, mia }]. */
export function reaccionesAgrupadas(m: Mensaje, yoId: number): { emoji: string; n: number; mia: boolean }[] {
  const g = new Map<string, { emoji: string; n: number; mia: boolean }>()
  for (const r of m.reacciones ?? []) {
    const x = g.get(r.emoji) ?? { emoji: r.emoji, n: 0, mia: false }
    x.n += 1
    x.mia ||= r.usuario_id === yoId
    g.set(r.emoji, x)
  }
  return [...g.values()]
}

/** Texto para editar un mensaje (sin tokens de adjuntos). */
export function textoEditable(m: Mensaje): string {
  return leerMensaje(m).texto
}
