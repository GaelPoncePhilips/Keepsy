/** Panel vacío de Mensajes en escritorio (estilo blob): los chats recientes flotan como formas para abrirlos. */
import { Link } from 'react-router'
import { Button } from '../../components/ui/Button'
import { formaPara } from '../../lib/formasM3'
import { useAsync } from '../../lib/hooks'
import { conversaciones } from '../../services/dms'
import { avatarUrl } from '../../services/temporal/local'
import { useYo } from '../../stores/session'
import { nombreConversacion, otros } from './util'

// Tamaño y desnivel de cada forma, para que no queden en fila.
const LUGARES = ['size-24 translate-y-4', 'size-32 -translate-y-3', 'size-28 translate-y-6', 'size-24 -translate-y-5']

export function SinChat({ onNuevo }: { onNuevo: () => void }) {
  const yo = useYo()
  const { data } = useAsync(() => conversaciones().catch(() => []), [yo.id])
  return (
    <div className="flex h-full flex-col items-center justify-center gap-8 overflow-y-auto px-6 text-center">
      <ul className="flex flex-wrap items-center justify-center gap-4 py-6">
        {(data ?? []).slice(0, LUGARES.length).map((c, i) => {
          const username = otros(c, yo.id)[0]?.username ?? '?'
          const nombre = nombreConversacion(c, yo.id)
          const url = avatarUrl(username)
          return (
            <li key={c.id} className={LUGARES[i]}>
              <Link to={`/direct/${c.id}`} aria-label={`Abrir chat con ${nombre}`} title={nombre} className="anim-fab-item block size-full rounded-full" style={{ animationDelay: `${i * 60}ms` }}>
                <span
                  className="flex size-full items-center justify-center overflow-hidden bg-primary-container type-headline-m text-on-primary-container transition-transform spring-spatial-fast hover:scale-110 active:scale-95"
                  style={{ clipPath: formaPara(username) }}
                >
                  {url ? <img decoding="async" src={url} alt="" className="size-full object-cover" /> : username.slice(0, 1).toUpperCase()}
                </span>
              </Link>
            </li>
          )
        })}
      </ul>
      <div>
        <h2 className="type-headline-m emphasized">Tus mensajes</h2>
        <p className="type-body-l mt-1 text-on-surface-variant">Enviá fotos y mensajes privados a un amigo o grupo</p>
        <Button className="mt-5" icon="edit_square" onClick={onNuevo}>
          Enviar mensaje
        </Button>
      </div>
    </div>
  )
}
