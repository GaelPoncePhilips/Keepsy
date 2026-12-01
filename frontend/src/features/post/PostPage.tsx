import { useDescripcion } from '../../lib/eventos'
import { useEffect, useState } from 'react'
import { navegarConZoom } from '../../lib/transicion'
import { Link, useLocation, useNavigate, useParams } from 'react-router'
import { ScreenHeader } from '../../components/shared'
import { Avatar } from '../../components/ui/Avatar'
import { CenteredLoader, EmptyState, ErrorState } from '../../components/ui/Feedback'
import { IconButton } from '../../components/ui/IconButton'
import { Dialog } from '../../components/ui/Overlay'
import { useAsync, useIsMobile } from '../../lib/hooks'
import { fechaLarga, numeroCorto, tiempoCorto } from '../../lib/time'
import { ApiError } from '../../services/client'
import * as postsApi from '../../services/posts'
import { useYo } from '../../stores/session'
import type { Comentario, Post } from '../../types/api'
import { Ambient } from '../../components/ui/Ambient'
import { CajaComentario, HilosComentarios } from './comentarios'
import { LikesSheet } from './LikesSheet'
import { PostActions, PostCard, PostMedia, PostMenu, useLike } from './PostCard'
import { RichText } from './RichText'
import { ShareSheet } from './ShareSheet'

function usePost() {
  const { id } = useParams()
  const postId = Number(id)
  const estado = useAsync(() => postsApi.obtenerPost(postId), [postId])
  return { postId, ...estado }
}

/**
 * Publicación anterior / siguiente del mismo autor (el orden del perfil: más nuevas primero).
 * Se navega con replace para que "volver" siga llevando al perfil. Flechas ← → del teclado.
 */
function useVecinas(post: Post | null | undefined) {
  const navigate = useNavigate()
  const location = useLocation()
  const lista = useAsync(() => (post ? postsApi.postsDeUsuario(post.usuario_id, { limit: 50 }) : Promise.resolve([])), [post?.usuario_id])
  const ids = (lista.data ?? []).map((p) => p.id)
  const i = post ? ids.indexOf(post.id) : -1
  const anterior = i > 0 ? ids[i - 1] : null
  const siguiente = i >= 0 && i < ids.length - 1 ? ids[i + 1] : null
  const ir = (id: number | null) => {
    if (id !== null) void navigate(`/p/${id}`, { replace: true, state: location.state })
  }
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement
      if (t.closest('input, textarea, [contenteditable]')) return
      if (e.key === 'ArrowLeft') ir(anterior)
      else if (e.key === 'ArrowRight') ir(siguiente)
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  })
  return { anterior, siguiente, ir }
}

function FlechasVecinas({ v }: { v: ReturnType<typeof useVecinas> }) {
  return (
    <span className="flex">
      <IconButton icon="chevron_left" label="Publicación anterior" disabled={v.anterior === null} onClick={() => v.ir(v.anterior)} />
      <IconButton icon="chevron_right" label="Publicación siguiente" disabled={v.siguiente === null} onClick={() => v.ir(v.siguiente)} />
    </span>
  )
}

/** Escritorio: flechas a los costados del contenedor. */
function FlechasLaterales({ v }: { v: ReturnType<typeof useVecinas> }) {
  return (
    <>
      {v.anterior !== null && (
        <IconButton className="absolute top-1/2 -left-14 -translate-y-1/2" icon="chevron_left" label="Publicación anterior" variant="tonal" onClick={() => v.ir(v.anterior)} />
      )}
      {v.siguiente !== null && (
        <IconButton className="absolute top-1/2 -right-14 -translate-y-1/2" icon="chevron_right" label="Publicación siguiente" variant="tonal" onClick={() => v.ir(v.siguiente)} />
      )}
    </>
  )
}

function ErrorDePost({ error, onRetry }: { error: unknown; onRetry: () => void }) {
  if (error instanceof ApiError && error.status === 403) {
    return <EmptyState icon="lock" title="Esta cuenta es privada" text="Seguí la cuenta para ver sus fotos y videos." />
  }
  if (error instanceof ApiError && error.status === 404) {
    return <EmptyState icon="link_off" title="Esta publicación no está disponible" text="Puede que el enlace no funcione o que se haya eliminado." />
  }
  return <ErrorState error={error} onRetry={onRetry} />
}

/** Lista de comentarios con la descripción del autor como primer "comentario". */
function ListaComentarios({
  post,
  items,
  onBorrado,
  onResponder,
}: {
  post: Post
  items: Comentario[] | undefined
  onBorrado: (id: number) => void
  onResponder?: (c: Comentario) => void
}) {
  const yo = useYo()
  const descripcion = useDescripcion(post.id, post.descripcion)
  return (
    <div className="py-2">
      {descripcion && (
        <div className="flex items-start gap-3 px-4 py-2">
          <Link to={`/${post.autor_username}`} className="shrink-0">
            <Avatar username={post.autor_username} size={32} />
          </Link>
          <div className="min-w-0 flex-1">
            <p className="type-body-m break-words">
              <Link to={`/${post.autor_username}`} className="emphasized mr-1.5 font-semibold">
                {post.autor_username}
              </Link>
              <RichText text={descripcion} />
            </p>
            <p className="type-label-s mt-0.5 text-on-surface-variant">{tiempoCorto(post.fecha_publicacion)}</p>
          </div>
        </div>
      )}
      {items === undefined ? (
        <CenteredLoader />
      ) : items.length === 0 && !descripcion ? (
        <EmptyState icon="chat_bubble" title="Todavía no hay comentarios" text="Iniciá la conversación." />
      ) : (
        <HilosComentarios
          comentarios={items}
          puedeBorrar={(c) => c.usuario_id === yo.id || post.usuario_id === yo.id}
          onBorrado={onBorrado}
          onResponder={onResponder}
        />
      )}
    </div>
  )
}

/** Vista de escritorio en dos columnas: media (fondo negro) + panel. */
function DetalleDosColumnas({ post, onDeleted }: { post: Post; onDeleted: () => void }) {
  const { meGusta, likes, set } = useLike(post)
  const coms = useAsync(() => postsApi.comentarios(post.id, { limit: 50 }), [post.id])
  const [sheet, setSheet] = useState<'likes' | 'compartir' | null>(null)
  const [foco, setFoco] = useState(0)
  const [respondiendo, setRespondiendo] = useState<Comentario | null>(null)
  return (
    <div className="flex h-full min-h-0 w-full">
      <div className="relative flex min-w-0 flex-[1.4] items-center justify-center bg-black">
        <Ambient src={post.url_imagen} />
        <div className="relative z-10 flex size-full items-center justify-center">
          <PostMedia post={post} fill onDoubleLike={() => void set(true)} />
        </div>
      </div>
      <div className="flex w-[400px] max-w-[45%] shrink-0 flex-col border-l border-outline-variant bg-surface">
        <header className="flex items-center gap-3 border-b border-outline-variant px-4 py-3">
          <Link to={`/${post.autor_username}`}>
            <Avatar username={post.autor_username} size={32} />
          </Link>
          <Link to={`/${post.autor_username}`} className="type-label-l emphasized min-w-0 flex-1 truncate font-semibold">
            {post.autor_username}
          </Link>
          <PostMenu post={post} onDeleted={onDeleted} onBlocked={onDeleted} />
        </header>
        <div className="min-h-0 flex-1 overflow-y-auto">
          {coms.error ? (
            <ErrorState error={coms.error} onRetry={coms.reload} />
          ) : (
            <ListaComentarios
              post={post}
              items={coms.data}
              onResponder={setRespondiendo}
              onBorrado={(id) => coms.setData((prev) => (prev ?? []).filter((c) => c.id !== id))}
            />
          )}
        </div>
        <div className="border-t border-outline-variant px-2 pt-1">
          <PostActions
            post={post}
            meGusta={meGusta}
            onLike={() => void set(!meGusta)}
            onComment={() => setFoco((n) => n + 1)}
            onShare={() => setSheet('compartir')}
          />
          <div className="px-2">
            {likes > 0 ? (
              <button type="button" className="type-label-l emphasized font-semibold" onClick={() => setSheet('likes')}>
                {numeroCorto(likes)} Me gusta
              </button>
            ) : (
              <p className="type-body-m">Sé el primero en indicar que te gusta</p>
            )}
            <p className="type-label-s pb-2 text-on-surface-variant uppercase">{fechaLarga(post.fecha_publicacion)}</p>
          </div>
        </div>
        <CajaComentario
          key={foco}
          autoFocus={foco > 0}
          postId={post.id}
          className="border-t border-outline-variant px-4 py-2"
          respondiendoA={respondiendo}
          onCancelarRespuesta={() => setRespondiendo(null)}
          onComentado={(c) => coms.setData((prev) => [...(prev ?? []), c])}
        />
      </div>
      <LikesSheet postId={post.id} open={sheet === 'likes'} onClose={() => setSheet(null)} />
      <ShareSheet postId={post.id} open={sheet === 'compartir'} onClose={() => setSheet(null)} />
    </div>
  )
}

/** Vista móvil: PostCard + comentarios debajo. */
function DetalleMovil({ post, onDeleted }: { post: Post; onDeleted: () => void }) {
  const coms = useAsync(() => postsApi.comentarios(post.id, { limit: 50 }), [post.id])
  const [respondiendo, setRespondiendo] = useState<Comentario | null>(null)
  return (
    <div>
      <PostCard post={post} onDeleted={onDeleted} />
      {coms.error ? (
        <ErrorState error={coms.error} onRetry={coms.reload} />
      ) : (
        <ListaComentarios
          post={{ ...post, descripcion: null }}
          items={coms.data}
          onResponder={setRespondiendo}
          onBorrado={(id) => coms.setData((prev) => (prev ?? []).filter((c) => c.id !== id))}
        />
      )}
      {respondiendo && (
        <div className="anim-slide-up sticky bottom-0 border-t border-outline-variant bg-surface px-4 py-2 pb-[calc(env(safe-area-inset-bottom)+8px)]">
          <CajaComentario
            postId={post.id}
            autoFocus
            respondiendoA={respondiendo}
            onCancelarRespuesta={() => setRespondiendo(null)}
            onComentado={(c) => coms.setData((prev) => [...(prev ?? []), c])}
          />
        </div>
      )}
    </div>
  )
}

/** Ruta /p/:id como página propia. */
export function PostPage() {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const { data, error, loading, reload } = usePost()
  const vecinas = useVecinas(data)
  const salir = () => navegarConZoom(navigate, -1)
  return (
    <div className="mx-auto w-full max-w-[935px] md:px-4 md:py-6">
      {isMobile && <ScreenHeader title="Publicación" onBack={salir} action={data ? <FlechasVecinas v={vecinas} /> : undefined} />}
      {loading && !data ? (
        <CenteredLoader />
      ) : error ? (
        <ErrorDePost error={error} onRetry={reload} />
      ) : !data ? null : isMobile ? (
        <DetalleMovil post={data} onDeleted={() => navigate('/')} />
      ) : (
        <div className="relative h-[min(85vh,720px)] rounded-xs border border-outline-variant">
          <div className="size-full overflow-hidden">
            <DetalleDosColumnas post={data} onDeleted={() => navigate('/')} />
          </div>
          <FlechasLaterales v={vecinas} />
        </div>
      )}
    </div>
  )
}

/** /p/:id sobre la pantalla anterior (background location). */
export function PostModal() {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const { data, error, loading, reload } = usePost()
  const vecinas = useVecinas(data)
  const cerrar = () => navegarConZoom(navigate, -1)
  if (isMobile) {
    return (
      <div className="fixed inset-0 z-40 overflow-y-auto bg-surface">
        <ScreenHeader title="Publicación" onBack={cerrar} action={data ? <FlechasVecinas v={vecinas} /> : undefined} />
        {loading && !data ? (
          <CenteredLoader />
        ) : error ? (
          <ErrorDePost error={error} onRetry={reload} />
        ) : data ? (
          <DetalleMovil post={data} onDeleted={cerrar} />
        ) : null}
      </div>
    )
  }
  return (
    <Dialog open onClose={cerrar} width={1100} hideHeader className="overflow-hidden p-0">
      <div className="relative h-[min(90vh,820px)]">
        {loading && !data ? (
          <CenteredLoader className="h-full" />
        ) : error ? (
          <ErrorDePost error={error} onRetry={reload} />
        ) : data ? (
          <DetalleDosColumnas post={data} onDeleted={cerrar} />
        ) : null}
        {data && (
          <div className="pointer-events-none absolute inset-x-2 top-1/2 z-20 flex -translate-y-1/2 justify-between [&>*]:pointer-events-auto">
            <IconButton icon="chevron_left" label="Publicación anterior" variant="tonal" disabled={vecinas.anterior === null} onClick={() => vecinas.ir(vecinas.anterior)} />
            <IconButton icon="chevron_right" label="Publicación siguiente" variant="tonal" disabled={vecinas.siguiente === null} onClick={() => vecinas.ir(vecinas.siguiente)} />
          </div>
        )}
      </div>
    </Dialog>
  )
}
