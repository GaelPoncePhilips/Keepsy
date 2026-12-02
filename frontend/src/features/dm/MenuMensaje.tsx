import { useState } from 'react'
import { Icon } from '../../components/ui/Icon'
import { Dialog, Sheet } from '../../components/ui/Overlay'
import { cn, useIsMobile } from '../../lib/hooks'
import { albumDeInvitacion } from '../../services/temporal/invitacionDm'
import type { Mensaje } from '../../types/api'
import { esEditable, etiquetaEstado, fechaHoraLarga, ICONO_ESTADO, textoVisible } from './util'

const REACCIONES = ['❤️', '😂', '😮', '😢', '🙏', '👍']

interface Props {
  m: Mensaje | null
  mio: boolean
  grupal: boolean
  yoId: number
  onClose: () => void
  onReaccionar: (m: Mensaje, emoji: string) => void
  onResponder: (m: Mensaje) => void
  onCopiar: (m: Mensaje) => void
  onEditar: (m: Mensaje) => void
  onEliminar: (m: Mensaje) => void
}

/** Menú de un mensaje: reacciones rápidas, fecha y hora, estado y acciones (responder, copiar, editar, eliminar). */
export function MenuMensaje({ m, mio, grupal, yoId, onClose, onReaccionar, onResponder, onCopiar, onEditar, onEliminar }: Props) {
  const isMobile = useIsMobile()
  // Mientras se cierra (animación) sigue mostrando el último mensaje.
  const [ultimo, setUltimo] = useState<Mensaje | null>(m)
  if (m && m !== ultimo) setUltimo(m)
  const msg = m ?? ultimo
  const open = m !== null
  if (!msg) return null

  const miReaccion = msg.reacciones?.find((r) => r.usuario_id === yoId)?.emoji
  const copiable = textoVisible(msg.texto) !== '' && albumDeInvitacion(msg.texto) === null
  const acciones = [
    { icon: 'reply', label: 'Responder', onClick: () => onResponder(msg) },
    ...(copiable ? [{ icon: 'content_copy', label: 'Copiar', onClick: () => onCopiar(msg) }] : []),
    ...(mio && esEditable(msg) ? [{ icon: 'edit', label: 'Editar', onClick: () => onEditar(msg) }] : []),
    ...(mio ? [{ icon: 'delete', label: 'Eliminar', destructive: true, onClick: () => onEliminar(msg) }] : []),
  ]

  const cuerpo = (
    <div className="flex flex-col pb-2">
      <div className="px-4 pt-1 pb-3 text-center">
        <p className="type-label-m text-on-surface-variant first-letter:uppercase">{fechaHoraLarga(msg.fecha)}</p>
        {mio && msg.estado && (
          <p className="type-label-m mt-1 inline-flex items-center gap-1 text-on-surface-variant">
            <Icon name={ICONO_ESTADO[msg.estado]} size={16} className={cn(msg.estado === 'leido' && 'text-primary')} />
            {etiquetaEstado(msg.estado, grupal)}
          </p>
        )}
        {msg.editado_en && <p className="type-label-s mt-0.5 text-on-surface-variant">Editado · {fechaHoraLarga(msg.editado_en)}</p>}
      </div>
      <div className="flex justify-center gap-1 px-2 pb-3" role="group" aria-label="Reaccionar">
        {REACCIONES.map((e) => (
          <button
            key={e}
            type="button"
            aria-label={`Reaccionar con ${e}`}
            aria-pressed={e === miReaccion}
            className={cn('state flex size-11 items-center justify-center rounded-full text-2xl', e === miReaccion && 'bg-primary-container')}
            onClick={() => {
              onClose()
              onReaccionar(msg, e)
            }}
          >
            {e}
          </button>
        ))}
      </div>
      {acciones.map((a) => (
        <button
          key={a.label}
          type="button"
          className={cn('state flex h-12 items-center gap-3 border-t border-outline-variant/60 px-5 type-label-l', 'destructive' in a && a.destructive && 'text-error emphasized')}
          onClick={() => {
            onClose()
            a.onClick()
          }}
        >
          <Icon name={a.icon} size={22} />
          {a.label}
        </button>
      ))}
      <button type="button" className="state h-12 border-t border-outline-variant/60 type-label-l" onClick={onClose}>
        Cancelar
      </button>
    </div>
  )
  if (isMobile)
    return (
      <Sheet open={open} onClose={onClose} title="Mensaje" hideTitle>
        {cuerpo}
      </Sheet>
    )
  return (
    <Dialog open={open} onClose={onClose} hideHeader width={400}>
      {cuerpo}
    </Dialog>
  )
}
