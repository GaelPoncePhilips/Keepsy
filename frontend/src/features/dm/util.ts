import { parseFecha } from '../../lib/time'
import { ApiError } from '../../services/client'
import { decodificar } from '../../services/temporal/comentariosExtra'
import { albumDeInvitacion } from '../../services/temporal/invitacionDm'
import type { Conversacion, EstadoMensaje, Mensaje, UsuarioResumen } from '../../types/api'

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

/** Texto visible de un mensaje (sin adjuntos codificados ni el relleno invisible de los mensajes solo-adjunto). */
export function textoVisible(texto: string | null): string {
  return decodificar(texto ?? '').texto.replace(/​/g, '').trim()
}

/** Resumen corto para citar un mensaje en una respuesta. */
export function resumenMensaje(texto: string | null, tienePost: boolean, tieneStory: boolean): string {
  const t = textoVisible(texto)
  if (t) return t.length > 90 ? `${t.slice(0, 90)}…` : t
  const { media } = decodificar(texto ?? '')
  if (media) return media.tipo === 'sticker' ? 'Sticker' : media.tipo === 'gif' ? 'GIF' : 'Foto'
  if (tienePost) return 'Publicación'
  if (tieneStory) return 'Story'
  return 'Mensaje'
}

/** Solo se edita el texto puro: sin adjunto, invitación a álbum ni post compartido. */
export function esEditable(m: Mensaje): boolean {
  if (m.post_id !== null || albumDeInvitacion(m.texto) !== null) return false
  return !decodificar(m.texto ?? '').media && textoVisible(m.texto) !== ''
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
  return decodificar(m.texto ?? '').texto
}
