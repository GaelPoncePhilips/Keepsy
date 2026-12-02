// Stickers (emojis grandes) y GIFs buscados en GIPHY vía /api/gifs, con "Pegar enlace" de respaldo.
import { useEffect, useState } from 'react'
import { Button } from '../../components/ui/Button'
import { SearchBar } from '../../components/ui/Controls'
import { LoadingShape } from '../../components/ui/Feedback'
import { Icon } from '../../components/ui/Icon'
import { Sheet } from '../../components/ui/Overlay'
import { vibrar } from '../../lib/haptics'
import { cn, useInfinite } from '../../lib/hooks'
import { ApiError } from '../../services/client'
import { buscarGifs } from '../../services/gifs'
import { STICKERS, type MediaComentario } from '../../lib/adjuntos'

const KEY_RECIENTES = 'keepsy.temporal.gifsRecientes'

function leerRecientes(): string[] {
  try {
    const v: unknown = JSON.parse(localStorage.getItem(KEY_RECIENTES) ?? '[]')
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string').slice(0, 12) : []
  } catch {
    return []
  }
}
function guardarReciente(url: string): void {
  try {
    localStorage.setItem(KEY_RECIENTES, JSON.stringify([url, ...leerRecientes().filter((u) => u !== url)].slice(0, 12)))
  } catch {
    /* sin almacenamiento */
  }
}

const esUrlHttp = (v: string) => /^https?:\/\/\S+$/i.test(v)

function useDebounced<T>(valor: T, ms: number): T {
  const [v, setV] = useState(valor)
  useEffect(() => {
    const id = window.setTimeout(() => setV(valor), ms)
    return () => window.clearTimeout(id)
  }, [valor, ms])
  return v
}

function GifBuscador({ onElegir }: { onElegir: (url: string) => void }) {
  const [texto, setTexto] = useState('')
  const q = useDebounced(texto.trim(), 350)
  const { items, error, loading, done, sentinelRef, reload } = useInfinite((offset, limit) => buscarGifs(q, offset, limit), [q], 24)
  const noDisponible = error instanceof ApiError && error.status === 503

  return (
    <div className="flex flex-col gap-3">
      <SearchBar value={texto} onChange={setTexto} placeholder="Buscar GIFs" />
      {noDisponible ? (
        <p className="type-body-m py-6 text-center text-on-surface-variant">Los GIF no están disponibles</p>
      ) : error && items.length === 0 ? (
        <div className="flex flex-col items-center gap-2 py-6">
          <p className="type-body-m text-on-surface-variant">No se pudieron cargar los GIF</p>
          <Button variant="tonal" onClick={reload}>
            Reintentar
          </Button>
        </div>
      ) : !loading && done && items.length === 0 ? (
        <p className="type-body-m py-6 text-center text-on-surface-variant">Sin resultados</p>
      ) : (
        <div className="grid grid-cols-3 gap-1">
          {items.map((g) => (
            <button
              key={g.id}
              type="button"
              aria-label={`Usar GIF ${g.titulo}`}
              className="state aspect-square overflow-hidden rounded-xs bg-surface-container-high"
              onClick={() => onElegir(g.url)}
            >
              <img decoding="async" src={g.preview_url} alt={g.titulo} loading="lazy" className="size-full object-cover" />
            </button>
          ))}
        </div>
      )}
      {loading && <LoadingShape size={32} className="mx-auto" />}
      {!done && !error && <div ref={sentinelRef} className="h-1" />}
      <p className="type-label-s text-center text-on-surface-variant">Powered by GIPHY</p>
    </div>
  )
}

export function StickerPicker({
  open,
  onClose,
  onElegir,
}: {
  open: boolean
  onClose: () => void
  onElegir: (m: MediaComentario) => void
}) {
  const [tab, setTab] = useState<'stickers' | 'gif'>('stickers')
  const [url, setUrl] = useState('')
  const [recientes, setRecientes] = useState(leerRecientes)
  const valida = esUrlHttp(url.trim())

  const elegirGif = (u: string) => {
    guardarReciente(u)
    setRecientes(leerRecientes())
    vibrar('click')
    onElegir({ tipo: 'gif', valor: u })
    setUrl('')
    onClose()
  }

  return (
    <Sheet open={open} onClose={onClose} title="Stickers y GIFs">
      <div className="flex gap-2 px-4 pt-3">
        {(['stickers', 'gif'] as const).map((t) => (
          <button
            key={t}
            type="button"
            data-selected={tab === t}
            onClick={() => setTab(t)}
            className={cn(
              'morph state type-label-l h-9 px-4',
              tab === t ? 'bg-secondary-container text-on-secondary-container' : 'border border-outline-variant text-on-surface-variant',
            )}
          >
            {t === 'stickers' ? 'Stickers' : 'GIF'}
          </button>
        ))}
      </div>

      {tab === 'stickers' ? (
        <div className="grid grid-cols-6 gap-1 p-4">
          {STICKERS.map((e) => (
            <button
              key={e}
              type="button"
              aria-label={`Sticker ${e}`}
              className="state flex aspect-square items-center justify-center rounded-md text-[32px] transition-transform spring-spatial-fast active:scale-90"
              onClick={() => {
                vibrar('click')
                onElegir({ tipo: 'sticker', valor: e })
                onClose()
              }}
            >
              {e}
            </button>
          ))}
        </div>
      ) : (
        <div className="flex flex-col gap-3 p-4">
          <GifBuscador onElegir={elegirGif} />
          <details className="group">
            <summary className="state type-label-l flex cursor-pointer list-none items-center gap-2 rounded-md px-2 py-2 text-on-surface-variant">
              <Icon name="link" size={20} />
              Pegar enlace
            </summary>
            <div className="flex flex-col gap-3 pt-2">
          <div className="flex items-center gap-2">
            <div className="flex h-11 min-w-0 flex-1 items-center rounded-full border border-outline-variant px-4 focus-within:border-primary">
              <input
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                inputMode="url"
                placeholder="https://…/imagen.gif"
                aria-label="Enlace del GIF"
                className="type-body-m h-full min-w-0 flex-1 bg-transparent outline-none placeholder:text-on-surface-variant"
              />
            </div>
            <Button disabled={!valida} onClick={() => elegirGif(url.trim())}>
              Usar
            </Button>
          </div>
          {valida && <img decoding="async" src={url.trim()} alt="Vista previa del GIF" className="max-h-40 w-fit max-w-full rounded-md" />}
            </div>
          </details>
          {recientes.length > 0 && (
            <>
              <h3 className="type-label-l emphasized text-on-surface-variant">Recientes</h3>
              <div className="grid grid-cols-3 gap-1">
                {recientes.map((u) => (
                  <button
                    key={u}
                    type="button"
                    aria-label="Usar GIF reciente"
                    className="state aspect-square overflow-hidden rounded-sm"
                    onClick={() => elegirGif(u)}
                  >
                    <img decoding="async" src={u} alt="" loading="lazy" className="size-full object-cover" />
                  </button>
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </Sheet>
  )
}
