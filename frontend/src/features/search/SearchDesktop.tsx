/**
 * Buscar en escritorio (estilo blob): barra grande, tendencias como mosaico de manchas con foto,
 * personas como fichas con formas M3 y, debajo, Explorar. Al escribir, los resultados van en fichas.
 */
import { useState } from 'react'
import { Link } from 'react-router'
import { FollowButton } from '../../components/shared'
import { Button } from '../../components/ui/Button'
import { SearchBar } from '../../components/ui/Controls'
import { CenteredLoader, EmptyState, ErrorState } from '../../components/ui/Feedback'
import { useAsync, useMediaQuery } from '../../lib/hooks'
import { formaPara } from '../../lib/formasM3'
import { plural } from '../../lib/time'
import { postsDeHashtag, tendencias } from '../../services/posts'
import { buscarUsuarios } from '../../services/temporal'
import { avatarUrl } from '../../services/temporal/local'
import { sugerencias } from '../../services/usuarios'
import { useYo } from '../../stores/session'
import type { HashtagTendencia, UsuarioResumen } from '../../types/api'
import { ExploreGrid } from '../explore/ExplorePage'
import { useDebounced, useRecientes } from './estado'

const MOSAICO = 5 // 1 grande (2×2) + 4 chicas: llena dos filas de 4 columnas

const rutaTag = (nombre: string) => `/hashtags/${encodeURIComponent(nombre)}`

/** Ficha de tendencia: foto del hashtag con el nombre encima. */
function Tendencia({ h, grande }: { h: HashtagTendencia; grande: boolean }) {
  const portada = useAsync(() => postsDeHashtag(h.nombre, { limit: 1 }).catch(() => []), [h.nombre])
  const url = portada.data?.[0]?.url_imagen
  return (
    <Link
      to={rutaTag(h.nombre)}
      className={`group relative flex items-end overflow-hidden rounded-[28px] bg-primary-container p-4 text-white transition-transform spring-spatial-fast [corner-shape:squircle] hover:scale-[1.02] active:scale-95 ${grande ? 'col-span-2 row-span-2' : ''}`}
    >
      {url && <img decoding="async" src={url} alt="" className="absolute inset-0 size-full object-cover transition-transform spring-spatial group-hover:scale-110" />}
      <span aria-hidden="true" className="absolute inset-0 bg-linear-to-t from-black/75 via-black/20 to-transparent" />
      <span className="relative min-w-0">
        <span className={`emphasized block truncate ${grande ? 'type-headline-m' : 'type-title-m'}`}>#{h.nombre}</span>
        <span className="type-body-s block opacity-85">{plural(h.cantidad_posts, 'publicación', 'publicaciones')}</span>
      </span>
    </Link>
  )
}

/** Ficha de persona: foto recortada con su forma M3. */
function Persona({ u, onElegir, detalle }: { u: UsuarioResumen; onElegir: (u: UsuarioResumen) => void; detalle?: string }) {
  const url = avatarUrl(u.username)
  return (
    <li className="flex min-w-0 flex-col items-center gap-3 rounded-[28px] bg-surface-container p-4 [corner-shape:squircle]">
      <Link to={`/${u.username}`} onClick={() => onElegir(u)} className="group flex w-full flex-col items-center gap-2 rounded-lg">
        <span className="flex size-20 items-center justify-center overflow-hidden bg-primary-container text-on-primary-container type-headline-m transition-transform spring-spatial-fast group-hover:scale-110" style={{ clipPath: formaPara(u.username) }}>
          {url ? <img decoding="async" loading="lazy" src={url} alt="" className="size-full object-cover" /> : u.username.slice(0, 1).toUpperCase()}
        </span>
        <span className="w-full text-center">
          <span className="type-title-s emphasized block truncate">{u.username}</span>
          <span className="type-body-s block truncate text-on-surface-variant">{detalle ?? u.nombre}</span>
        </span>
      </Link>
      {u.relacion && <FollowButton usuarioId={u.id} relacion={u.relacion} size="xs" />}
    </li>
  )
}

const FICHAS = 'grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-3'

function Resultados({ q, onElegir }: { q: string; onElegir: (u: UsuarioResumen) => void }) {
  const consulta = useDebounced(q, 250)
  const r = useAsync(() => (consulta ? buscarUsuarios(consulta) : Promise.resolve([] as UsuarioResumen[])), [consulta])
  if (r.loading || consulta !== q) return <CenteredLoader />
  if (r.error) return <ErrorState error={r.error} onRetry={r.reload} />
  const lista = r.data ?? []
  if (lista.length === 0) return <EmptyState icon="search_off" title="Sin resultados" text={`No encontramos a nadie para «${q}».`} />
  return (
    <ul className={FICHAS}>
      {lista.map((u) => (
        <Persona key={u.id} u={u} onElegir={onElegir} />
      ))}
    </ul>
  )
}

export function SearchDesktop() {
  const yo = useYo()
  const [q, setQ] = useState('')
  const puntero = useMediaQuery('(pointer: fine)')
  const { recientes, agregar, borrar } = useRecientes()
  const trend = useAsync(() => tendencias(), [])
  const sugeridos = useAsync(() => sugerencias(yo.id, { limit: 6 }).catch(() => []), [yo.id])
  const top = (trend.data ?? []).slice(0, MOSAICO)
  const resto = (trend.data ?? []).slice(MOSAICO, 14)
  const consulta = q.trim()

  return (
    <div className="mx-auto w-full max-w-[1040px] px-6 pb-8">
      <div className="sticky top-[var(--marco,0px)] z-20 bg-surface py-5">
        <SearchBar value={q} onChange={setQ} autoFocus={puntero} placeholder="Buscar personas" className="h-16 px-6" />
      </div>
      {consulta ? (
        <Resultados q={consulta} onElegir={agregar} />
      ) : (
        <div className="flex flex-col gap-8">
          <section aria-label="Tendencias">
            <h2 className="type-headline-s emphasized pb-3">Tendencias</h2>
            {trend.loading ? (
              <CenteredLoader />
            ) : trend.error ? (
              <ErrorState error={trend.error} onRetry={trend.reload} />
            ) : top.length === 0 ? (
              <p className="type-body-m text-on-surface-variant">Todavía no hay tendencias.</p>
            ) : (
              <div className="grid auto-rows-[136px] grid-cols-4 gap-3">
                {top.map((h, i) => (
                  <Tendencia key={h.nombre} h={h} grande={i === 0} />
                ))}
              </div>
            )}
            {resto.length > 0 && (
              <ul className="flex flex-wrap gap-2 pt-3">
                {resto.map((h) => (
                  <li key={h.nombre}>
                    <Link to={rutaTag(h.nombre)} className="state flex h-10 items-center gap-2 rounded-full bg-surface-container-high px-4 type-label-l">
                      <span className="emphasized">#{h.nombre}</span>
                      <span className="text-on-surface-variant">{h.cantidad_posts}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>
          {recientes.length > 0 && (
            <section aria-label="Recientes">
              <div className="flex items-center justify-between pb-3">
                <h2 className="type-headline-s emphasized">Recientes</h2>
                <Button variant="text" size="xs" onClick={borrar}>
                  Borrar todo
                </Button>
              </div>
              <ul className={FICHAS}>
                {recientes.map((u) => (
                  // Sin botón de seguir: la relación guardada puede estar vieja.
                  <Persona key={u.id} u={{ ...u, relacion: null }} onElegir={agregar} />
                ))}
              </ul>
            </section>
          )}
          {(sugeridos.data ?? []).length > 0 && (
            <section aria-label="Sugerencias para ti">
              <h2 className="type-headline-s emphasized pb-3">Sugerencias para ti</h2>
              <ul className={FICHAS}>
                {(sugeridos.data ?? []).map((s) => (
                  <Persona
                    key={s.id}
                    u={{ ...s, relacion: s.relacion ?? 'ninguna' }}
                    detalle={s.te_sigue ? 'Te sigue' : s.en_comun > 0 ? `${s.en_comun} en común` : undefined}
                    onElegir={agregar}
                  />
                ))}
              </ul>
            </section>
          )}
          <section aria-label="Explorar">
            <h2 className="type-headline-s emphasized pb-3">Explorar</h2>
            <div className="overflow-hidden rounded-[28px]">
              <ExploreGrid />
            </div>
          </section>
        </div>
      )}
    </div>
  )
}
