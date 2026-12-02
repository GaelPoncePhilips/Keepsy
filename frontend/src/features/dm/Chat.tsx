import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router'
import { Avatar } from '../../components/ui/Avatar'
import { Button, ButtonGroup } from '../../components/ui/Button'
import { CenteredLoader, EmptyState, ErrorState } from '../../components/ui/Feedback'
import { Icon } from '../../components/ui/Icon'
import { IconButton } from '../../components/ui/IconButton'
import { ActionMenu, Confirm } from '../../components/ui/Overlay'
import { vibrar } from '../../lib/haptics'
import { useAsync } from '../../lib/hooks'
import { etiquetaDia, horaCorta, parseFecha } from '../../lib/time'
import { mensajeDeError } from '../../services/client'
import {
  aceptarConversacion,
  anularMensaje,
  conversacion,
  editarMensaje,
  enviarMensaje,
  marcarLeido,
  mensajes,
  quitarReaccion,
  reaccionar,
  salirDeConversacion,
} from '../../services/dms'
import { albumDeMensaje, type MediaComentario } from '../../lib/adjuntos'
import { perfil } from '../../services/usuarios'
import { useYo } from '../../stores/session'
import { useBadges } from '../../stores/badges'
import { snackbar } from '../../stores/ui'
import type { Conversacion, Mensaje } from '../../types/api'
import { MediaAdjunta } from '../post/comentarios'
import { StickerPicker } from '../post/StickerPicker'
import { Burbuja } from './Burbuja'
import { MenuMensaje } from './MenuMensaje'
import { esStatus, nombreConversacion, otros, resumenMensaje, textoEditable, textoVisible } from './util'

const PAGINA = 30

function NoDisponible({ isMobile }: { isMobile: boolean }) {
  const navigate = useNavigate()
  return (
    <div className="flex h-full flex-col">
      {isMobile && (
        <div className="flex h-12 items-center px-1">
          <IconButton icon="arrow_back" label="Volver" onClick={() => navigate('/direct', { replace: true })} />
        </div>
      )}
      <div className="flex flex-1 items-center justify-center">
        <EmptyState icon="chat_bubble" title="Conversación no disponible" text="Puede que haya sido eliminada o que ya no tengas acceso." />
      </div>
    </div>
  )
}

/** Carga la conversación con GET /conversaciones/{id} (404 si no participo). */
export function ChatPane({ convId, isMobile, onActividad }: { convId: number; isMobile: boolean; onActividad: () => void }) {
  const { data, error, loading, reload, setData } = useAsync(() => conversacion(convId), [convId])
  if (loading && data === undefined) return <CenteredLoader className="pt-24" />
  if (error) return esStatus(error, 404) ? <NoDisponible isMobile={isMobile} /> : <ErrorState error={error} onRetry={reload} />
  if (!data) return <NoDisponible isMobile={isMobile} />
  return <ChatView conv={data} isMobile={isMobile} onActividad={onActividad} onConv={(c) => setData(c)} />
}

type Pendiente = { tipo: 'fondo' } | { tipo: 'mantener'; altoPrevio: number } | null

function ChatView({
  conv,
  isMobile,
  onActividad,
  onConv,
}: {
  conv: Conversacion
  isMobile: boolean
  onActividad: () => void
  onConv: (c: Conversacion) => void
}) {
  const yo = useYo()
  const navigate = useNavigate()
  const [msgs, setMsgs] = useState<Mensaje[]>([])
  const [media, setMedia] = useState<MediaComentario | null>(null)
  const [stickers, setStickers] = useState(false)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState<Error | null>(null)
  const [fin, setFin] = useState(false)
  const [viejos, setViejos] = useState(false)
  const [texto, setTexto] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [bloqueado, setBloqueado] = useState(false)
  const [menuMsg, setMenuMsg] = useState<Mensaje | null>(null)
  const [respondiendo, setRespondiendo] = useState<Mensaje | null>(null)
  const [editando, setEditando] = useState<Mensaje | null>(null)
  const [eliminando, setEliminando] = useState<Mensaje | null>(null)
  const [menuConv, setMenuConv] = useState(false)
  const [confirmSalir, setConfirmSalir] = useState(false)
  const [recarga, setRecarga] = useState(0)
  const scrollRef = useRef<HTMLDivElement>(null)
  const pendiente = useRef<Pendiente>(null)
  const msgsRef = useRef<Mensaje[]>([])
  const cargandoViejos = useRef(false)
  const enviandoRef = useRef(false)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    msgsRef.current = msgs
  }, [msgs])

  const otrosPart = otros(conv, yo.id)
  const nombre = nombreConversacion(conv, yo.id)
  const unoAUno = !conv.es_grupal
  const otro = otrosPart[0]
  const porId = new Map(conv.participantes.map((p) => [p.id, p]))
  const solicitud = conv.estado === 'solicitud'

  // onActividad cambia de identidad en cada render del padre: se lee desde un ref para que `leido` (y los efectos
  // que dependen de él, como la carga inicial que baja el scroll al fondo) no se vuelvan a ejecutar.
  const onActividadRef = useRef(onActividad)
  useEffect(() => {
    onActividadRef.current = onActividad
  })
  const leido = useCallback(() => {
    void marcarLeido(conv.id)
      .then(() => useBadges.getState().refrescar())
      .then(() => onActividadRef.current())
      .catch(() => undefined)
  }, [conv.id])

  // Carga inicial
  useEffect(() => {
    let vivo = true
    mensajes(conv.id, undefined, PAGINA)
      .then((page) => {
        if (!vivo) return
        pendiente.current = { tipo: 'fondo' }
        setMsgs([...page].reverse())
        setFin(page.length < PAGINA)
        leido()
      })
      .catch((e: unknown) => {
        if (vivo) setError(e instanceof Error ? e : new Error(String(e)))
      })
      .finally(() => {
        if (vivo) setCargando(false)
      })
    return () => {
      vivo = false
    }
  }, [conv.id, recarga, leido])

  // Bloqueo en 1 a 1: el perfil del otro da 404
  useEffect(() => {
    if (!unoAUno || !otro) return
    let vivo = true
    perfil(otro.username).catch((e: unknown) => {
      if (vivo && esStatus(e, 404)) setBloqueado(true)
    })
    return () => {
      vivo = false
    }
  }, [unoAUno, otro])

  // Polling cada 5 s
  useEffect(() => {
    const t = setInterval(() => {
      mensajes(conv.id, undefined, PAGINA)
        .then((page) => {
          if (!page.length) return
          const prev = msgsRef.current
          const conocidos = new Set(prev.map((m) => m.id))
          const idsPagina = new Set(page.map((m) => m.id))
          const minId = Math.min(...page.map((m) => m.id))
          const maxId = Math.max(...page.map((m) => m.id))
          const nuevos = page.filter((m) => !conocidos.has(m.id))
          // Los más nuevos que la página (enviados mientras llegaba la respuesta) no se descartan.
          const quedan = prev.filter((m) => m.id < minId || m.id > maxId || idsPagina.has(m.id))
          // Reacciones, ediciones y estado (recibido/leído) de los que ya estaban.
          const frescos = new Map(page.map((m) => [m.id, m]))
          const cambiaron = quedan.filter((m) => {
            const n = frescos.get(m.id)
            return !!n && (n.texto !== m.texto || n.editado_en !== m.editado_en || n.estado !== m.estado || JSON.stringify(n.reacciones) !== JSON.stringify(m.reacciones))
          })
          if (!nuevos.length && quedan.length === prev.length && !cambiaron.length) return
          const el = scrollRef.current
          if (el && el.scrollHeight - el.scrollTop - el.clientHeight < 160 && nuevos.length) pendiente.current = { tipo: 'fondo' }
          setMsgs([...quedan.map((m) => frescos.get(m.id) ?? m), ...nuevos].sort((a, b) => a.id - b.id))
          if (nuevos.some((m) => m.emisor_id !== yo.id)) leido()
        })
        .catch(() => undefined)
    }, 5000)
    return () => clearInterval(t)
  }, [conv.id, yo.id, leido])

  useLayoutEffect(() => {
    const el = scrollRef.current
    const p = pendiente.current
    if (!el || !p) return
    if (p.tipo === 'fondo') el.scrollTop = el.scrollHeight
    else el.scrollTop += el.scrollHeight - p.altoPrevio
    pendiente.current = null
  }, [msgs])

  const cargarViejos = async () => {
    const el = scrollRef.current
    if (cargandoViejos.current || fin || !msgs.length || !el) return
    cargandoViejos.current = true
    setViejos(true)
    try {
      const page = await mensajes(conv.id, msgs[0].id, PAGINA)
      pendiente.current = { tipo: 'mantener', altoPrevio: el.scrollHeight }
      setMsgs((prev) => {
        const ids = new Set(prev.map((m) => m.id))
        return [...[...page].reverse().filter((m) => !ids.has(m.id)), ...prev]
      })
      if (page.length < PAGINA) setFin(true)
    } catch (e) {
      snackbar(mensajeDeError(e))
    } finally {
      cargandoViejos.current = false
      setViejos(false)
    }
  }

  const cancelarAccion = () => {
    setRespondiendo(null)
    setEditando(null)
    setTexto('')
    setMedia(null)
  }

  const enviar = async () => {
    const t = texto.trim()
    if ((!t && !media) || enviandoRef.current || bloqueado) return
    enviandoRef.current = true
    setEnviando(true)
    try {
      if (editando) {
        const m = await editarMensaje(editando.id, t)
        setMsgs((prev) => prev.map((x) => (x.id === m.id ? m : x)))
        cancelarAccion()
        onActividad()
      } else {
        const m = await enviarMensaje(conv.id, {
          texto: t || null,
          respuesta_a_id: respondiendo?.id ?? null,
          media_url: media?.valor ?? null,
          media_tipo: media?.tipo ?? null,
        })
        pendiente.current = { tipo: 'fondo' }
        setMsgs((prev) => (prev.some((x) => x.id === m.id) ? prev : [...prev, m]))
        setTexto('')
        setMedia(null)
        setRespondiendo(null)
        vibrar('click')
        onActividad()
      }
    } catch (e) {
      if (esStatus(e, 403, 404) && !editando) setBloqueado(true)
      else snackbar(mensajeDeError(e))
    } finally {
      enviandoRef.current = false
      setEnviando(false)
    }
  }

  const responder = (m: Mensaje) => {
    setEditando(null)
    setRespondiendo(m)
    inputRef.current?.focus()
  }

  const editar = (m: Mensaje) => {
    setRespondiendo(null)
    setMedia(null)
    setEditando(m)
    setTexto(textoEditable(m))
    inputRef.current?.focus()
  }

  /** Reaccionar con el mismo emoji que ya puse la quita (como Instagram). */
  const reaccionarMsg = async (m: Mensaje, emoji: string) => {
    const mia = m.reacciones?.find((r) => r.usuario_id === yo.id)?.emoji
    try {
      const nuevo = mia === emoji ? await quitarReaccion(m.id) : await reaccionar(m.id, emoji)
      setMsgs((prev) => prev.map((x) => (x.id === nuevo.id ? nuevo : x)))
      vibrar('click')
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }

  const irA = (id: number) => {
    const el = document.getElementById(`msg-${id}`)
    if (!el) {
      snackbar('Ese mensaje es más viejo: subí en la conversación para verlo')
      return
    }
    el.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }

  const anular = async (m: Mensaje) => {
    try {
      await anularMensaje(m.id)
      setMsgs((prev) => prev.filter((x) => x.id !== m.id))
      onActividad()
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }

  const copiar = async (m: Mensaje) => {
    try {
      await navigator.clipboard.writeText(textoVisible(m))
      snackbar('Copiado')
    } catch {
      snackbar('No se pudo copiar')
    }
  }

  const aceptar = async () => {
    try {
      const c = await aceptarConversacion(conv.id)
      onConv(c)
      void useBadges.getState().refrescar()
      onActividad()
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }

  const salir = async (destino: string) => {
    try {
      await salirDeConversacion(conv.id)
      void useBadges.getState().refrescar()
      onActividad()
      navigate(destino, { replace: true })
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }

  const accionesConv = [
    ...(unoAUno && otro ? [{ label: 'Ver perfil', onClick: () => navigate(`/${otro.username}`) }] : []),
    {
      label: unoAUno ? 'Eliminar chat' : 'Salir de la conversación',
      destructive: true,
      onClick: () => setConfirmSalir(true),
    },
  ]

  return (
    <div className="flex h-full min-h-0 flex-col bg-surface">
      <header className="flex h-[calc(4rem+env(safe-area-inset-top))] shrink-0 items-center gap-2 border-b border-outline-variant/60 px-2 pt-[env(safe-area-inset-top)] md:h-16 md:pt-0">
        {isMobile && <IconButton icon="arrow_back" label="Volver" onClick={() => navigate('/direct', { replace: true })} />}
        {conv.es_grupal && otrosPart.length > 1 ? (
          <span className="relative ml-2 block size-10 shrink-0" aria-hidden="true">
            <Avatar username={otrosPart[0].username} size={26} className="absolute top-0 left-0 ring-2 ring-surface" />
            <Avatar username={otrosPart[1].username} size={26} className="absolute right-0 bottom-0 ring-2 ring-surface" />
          </span>
        ) : (
          <Avatar username={otro?.username ?? '?'} size={40} className="ml-2" />
        )}
        <div className="min-w-0 flex-1">
          <h2 className="type-title-m emphasized truncate">{nombre}</h2>
          {unoAUno && otro && <p className="type-body-s truncate text-on-surface-variant">{otro.nombre}</p>}
          {!unoAUno && <p className="type-body-s truncate text-on-surface-variant">{conv.participantes.length} participantes</p>}
        </div>
        <IconButton icon="more_horiz" label="Opciones de la conversación" onClick={() => setMenuConv(true)} />
      </header>

      <div className="relative min-h-0 flex-1">
      {viejos && (
        <div className="pointer-events-none absolute inset-x-0 top-1 z-10 flex justify-center" aria-live="polite">
          <CenteredLoader className="py-1" />
        </div>
      )}
      <div
        ref={scrollRef}
        className="h-full overflow-y-auto px-4 py-3 [overflow-anchor:none]"
        onScroll={(e) => {
          if (e.currentTarget.scrollTop < 80) void cargarViejos()
        }}
      >
        {cargando && <CenteredLoader />}
        {error && <ErrorState error={error} onRetry={() => {
              setError(null)
              setCargando(true)
              setRecarga((r) => r + 1)
            }} />}
        {!cargando && !error && msgs.length === 0 && (
          <EmptyState icon="send" title="Todavía no hay mensajes" text="Escribí el primero." />
        )}
        {msgs.map((m, i) => {
          const prev = msgs[i - 1]
          const next = msgs[i + 1]
          const dia = parseFecha(m.fecha).toDateString()
          const nuevoDia = !prev || parseFecha(prev.fecha).toDateString() !== dia
          const conPrev = !!prev && !nuevoDia && prev.emisor_id === m.emisor_id
          const conNext = !!next && parseFecha(next.fecha).toDateString() === dia && next.emisor_id === m.emisor_id
          return (
            <div key={m.id}>
              {nuevoDia && (
                <p className="type-label-m my-3 text-center text-on-surface-variant">
                  {etiquetaDia(m.fecha)}, {horaCorta(m.fecha)}
                </p>
              )}
              <Burbuja
                m={m}
                mio={m.emisor_id === yo.id}
                emisor={porId.get(m.emisor_id)}
                grupal={conv.es_grupal}
                conPrev={conPrev}
                conNext={conNext}
                isMobile={isMobile}
                yoId={yo.id}
                porId={porId}
                onMenu={setMenuMsg}
                onReaccionar={(msg, emoji) => void reaccionarMsg(msg, emoji)}
                onIrA={irA}
              />
            </div>
          )
        })}
      </div>
      </div>

      {solicitud ? (
        <div className="shrink-0 border-t border-outline-variant/60 px-4 py-3 text-center">
          <p className="type-body-m mb-3">
            {otro ? `@${otro.username}` : 'Alguien'} quiere enviarte un mensaje
          </p>
          <ButtonGroup className="justify-center">
            <Button variant="filled" onClick={() => void aceptar()}>
              Aceptar
            </Button>
            <Button variant="tonal" onClick={() => void salir('/direct/solicitudes')}>
              Eliminar
            </Button>
          </ButtonGroup>
        </div>
      ) : bloqueado ? (
        <p className="type-body-m shrink-0 border-t border-outline-variant/60 px-4 py-4 text-center text-on-surface-variant">
          No podés responder a esta conversación.
        </p>
      ) : (
        <>
        {(respondiendo || editando) && (
          <div className="anim-fade-in mx-4 mt-2 flex items-center gap-2 rounded-md bg-surface-container px-3 py-2">
            <Icon name={editando ? 'edit' : 'reply'} size={18} />
            <div className="min-w-0 flex-1">
              <p className="type-label-m emphasized truncate">
                {editando
                  ? 'Editando mensaje'
                  : `Respondiendo a ${respondiendo?.emisor_id === yo.id ? 'vos' : (porId.get(respondiendo?.emisor_id ?? 0)?.username ?? 'mensaje')}`}
              </p>
              <p className="type-body-s truncate text-on-surface-variant">
                {editando
                  ? resumenMensaje(editando.texto, false, false)
                  : respondiendo &&
                    resumenMensaje(
                      respondiendo.texto,
                      respondiendo.post_id !== null,
                      (respondiendo.story_id ?? null) !== null,
                      respondiendo.media_tipo ?? null,
                      albumDeMensaje(respondiendo) !== null,
                    )}
              </p>
            </div>
            <IconButton icon="close" label={editando ? 'Cancelar edición' : 'Cancelar respuesta'} size={20} onClick={cancelarAccion} />
          </div>
        )}
        <form
          className="flex shrink-0 items-center gap-2 px-4 py-3"
          onSubmit={(e) => {
            e.preventDefault()
            void enviar()
          }}
        >
          <div className="flex min-h-11 flex-1 items-center rounded-full border border-outline-variant pr-2 pl-4">
            <input
              ref={inputRef}
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Escape' && (editando || respondiendo)) cancelarAccion()
              }}
              placeholder={editando ? 'Editá tu mensaje…' : 'Mensaje…'}
              aria-label="Mensaje"
              maxLength={1000}
              className="type-body-l h-11 min-w-0 flex-1 bg-transparent outline-none placeholder:text-on-surface-variant"
            />
            {!editando && <IconButton icon="sticker" label="Stickers y GIFs" size={20} onClick={() => setStickers(true)} />}
            {(texto.trim() || media) && (
              <button type="submit" disabled={enviando} className="state rounded-full px-3 py-1 type-label-l emphasized text-primary disabled:opacity-50">
                {editando ? 'Guardar' : 'Enviar'}
              </button>
            )}
          </div>
        </form>
        {media && (
          <div className="anim-scale-in relative mx-4 mb-2 -mt-1 w-fit">
            <MediaAdjunta media={media} className="max-h-24" />
            <button
              type="button"
              aria-label="Quitar adjunto"
              className="absolute -top-2 -right-2 flex size-6 items-center justify-center rounded-full bg-inverse-surface text-inverse-on-surface"
              onClick={() => setMedia(null)}
            >
              <Icon name="close" size={14} />
            </button>
          </div>
        )}
        <StickerPicker open={stickers} onClose={() => setStickers(false)} onElegir={setMedia} />
        </>
      )}

      <MenuMensaje
        m={menuMsg}
        mio={menuMsg?.emisor_id === yo.id}
        grupal={conv.es_grupal}
        yoId={yo.id}
        onClose={() => setMenuMsg(null)}
        onReaccionar={(msg, emoji) => void reaccionarMsg(msg, emoji)}
        onResponder={responder}
        onCopiar={(msg) => void copiar(msg)}
        onEditar={editar}
        onEliminar={setEliminando}
      />
      <Confirm
        open={eliminando !== null}
        title="¿Eliminar este mensaje?"
        text="Se elimina para todos en la conversación. No se puede deshacer."
        confirmLabel="Eliminar"
        destructive
        onConfirm={() => {
          if (eliminando) void anular(eliminando)
        }}
        onClose={() => setEliminando(null)}
      />
      <ActionMenu open={menuConv} onClose={() => setMenuConv(false)} actions={accionesConv} />
      <Confirm
        open={confirmSalir}
        title={unoAUno ? '¿Eliminar este chat?' : '¿Salir de la conversación?'}
        text="Dejarás de ver esta conversación en tu bandeja."
        confirmLabel={unoAUno ? 'Eliminar' : 'Salir'}
        destructive
        onConfirm={() => void salir('/direct')}
        onClose={() => setConfirmSalir(false)}
      />
    </div>
  )
}
