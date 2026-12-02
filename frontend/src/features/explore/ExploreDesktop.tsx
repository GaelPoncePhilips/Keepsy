/** Explorar en escritorio (estilo blob): burbujas de tendencias con foto que filtran la grilla en el lugar. */
import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router'
import { GridSkeleton, PostGrid } from '../../components/shared'
import { Button } from '../../components/ui/Button'
import { SearchBar } from '../../components/ui/Controls'
import { EmptyState, ErrorState, LoadingShape } from '../../components/ui/Feedback'
import { Icon } from '../../components/ui/Icon'
import { cn, useAsync, useInfinite, useIsDesktop } from '../../lib/hooks'
import { formaPara } from '../../lib/formasM3'
import { explorar, postsDeHashtag, tendencias } from '../../services/posts'
import { useYo } from '../../stores/session'

/** Burbuja de filtro: portada recortada con una forma M3 y el nombre debajo. */
function Burbuja({ tag, activa, onClick }: { tag: string | null; activa: boolean; onClick: () => void }) {
  const portada = useAsync(() => (tag ? postsDeHashtag(tag, { limit: 1 }).catch(() => []) : Promise.resolve([])), [tag])
  const url = portada.data?.[0]?.url_imagen
  const forma = formaPara(tag ?? 'para-vos')
  return (
    <li className="shrink-0">
      <button type="button" aria-pressed={activa} onClick={onClick} className="group flex w-24 flex-col items-center gap-2 rounded-lg py-1">
        <span
          className={cn('flex size-20 items-center justify-center p-[3px] transition-transform spring-spatial-fast group-hover:scale-110 group-active:scale-95', activa ? 'bg-primary' : 'bg-transparent')}
          style={{ clipPath: forma }}
        >
          <span className="flex size-full items-center justify-center overflow-hidden bg-primary-container text-on-primary-container" style={{ clipPath: forma }}>
            {url ? <img decoding="async" src={url} alt="" className="size-full object-cover" /> : <Icon name={tag ? 'tag' : 'auto_awesome'} fill size={28} />}
          </span>
        </span>
        <span className={cn('type-label-l w-full truncate text-center', activa ? 'emphasized text-on-surface' : 'text-on-surface-variant')}>{tag ? `#${tag}` : 'Para vos'}</span>
      </button>
    </li>
  )
}

function Grilla({ tag }: { tag: string | null }) {
  const yo = useYo()
  const location = useLocation()
  const desktop = useIsDesktop()
  const { items, error, loading, done, reload, sentinelRef } = useInfinite(
    (offset, limit) => (tag ? postsDeHashtag(tag, { offset, limit }) : explorar(yo.id, { offset, limit })),
    [yo.id, tag],
    24,
  )
  if (error && items.length === 0) return <ErrorState error={error} onRetry={reload} />
  if (loading && items.length === 0) return <GridSkeleton n={12} />
  if (done && items.length === 0) return <EmptyState icon="explore" title="Nada para explorar todavía" text="Seguí a más gente para ver publicaciones recomendadas." />
  return (
    <>
      <div className="anim-fade-in overflow-hidden rounded-[28px]">
        <PostGrid posts={items} sentinelRef={done ? undefined : sentinelRef} linkState={desktop ? { background: location } : undefined} />
      </div>
      {loading && (
        <div className="flex justify-center py-6">
          <LoadingShape />
        </div>
      )}
      {error && <ErrorState error={error} onRetry={reload} />}
    </>
  )
}

export function ExploreDesktop() {
  const navigate = useNavigate()
  const [tag, setTag] = useState<string | null>(null)
  const trend = useAsync(() => tendencias().catch(() => []), [])
  return (
    <div className="mx-auto w-full max-w-[1040px] px-6 py-5">
      <div className="flex items-center justify-between gap-6 pb-4">
        <h1 className="type-headline-l emphasized">Explorar</h1>
        <SearchBar value="" onChange={() => undefined} onFocus={() => navigate('/buscar')} placeholder="Buscar" className="w-full max-w-[360px]" />
      </div>
      <ul className="no-scrollbar flex gap-2 overflow-x-auto pb-4" aria-label="Filtrar por tendencia">
        <Burbuja tag={null} activa={tag === null} onClick={() => setTag(null)} />
        {(trend.data ?? []).slice(0, 12).map((h) => (
          <Burbuja key={h.nombre} tag={h.nombre} activa={tag === h.nombre} onClick={() => setTag(h.nombre)} />
        ))}
      </ul>
      {tag && (
        <div className="flex justify-end pb-3">
          <Button variant="text" size="sm" icon="open_in_new" onClick={() => navigate(`/hashtags/${encodeURIComponent(tag)}`)}>
            Abrir #{tag}
          </Button>
        </div>
      )}
      <Grilla key={tag ?? ''} tag={tag} />
    </div>
  )
}
