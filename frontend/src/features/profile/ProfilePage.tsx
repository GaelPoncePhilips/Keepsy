/** Perfil (HU1, HU3, HU4) con destacadas, pestañas y archivo de stories. */
import { navegarConZoom } from '../../lib/transicion'
import { useState, type ReactNode } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { FollowButton } from '../../components/shared'
import { Avatar, type Anillo } from '../../components/ui/Avatar'
import { Button, ButtonGroup } from '../../components/ui/Button'
import { Tabs, type TabItem } from '../../components/ui/Controls'
import { CenteredLoader, EmptyState, ErrorState } from '../../components/ui/Feedback'
import { Icon } from '../../components/ui/Icon'
import { IconButton } from '../../components/ui/IconButton'
import { ActionMenu, Confirm, type MenuAction } from '../../components/ui/Overlay'
import { cn, useAsync, useIsMobile } from '../../lib/hooks'
import { useTinte } from '../../lib/paleta'
import { numeroCorto } from '../../lib/time'
import { avatarUrl } from '../../services/temporal/local'
import { ApiError, mensajeDeError } from '../../services/client'
import { crearConversacion } from '../../services/dms'
import * as storiesApi from '../../services/stories'
import * as usuariosApi from '../../services/usuarios'
import { useYo } from '../../stores/session'
import { snackbar, useUi } from '../../stores/ui'
import type { Perfil, Relacion } from '../../types/api'
import { AlbumsTab } from '../albums/AlbumsTab'
import { HighlightsRow } from '../highlights/HighlightsRow'
import { ProfileFab } from './ProfileFab'
import { ArchivoTab, GuardadosTab, PostsTab, ReelsTab, RepostsTab } from './ProfileTabs'

export type ProfileTab = 'publicaciones' | 'reels' | 'albumes' | 'republicaciones' | 'guardados' | 'archivo'

const RUTA: Record<ProfileTab, string> = { publicaciones: '', reels: '/reels', albumes: '/albumes', republicaciones: '/republicaciones', guardados: '/guardados', archivo: '/archivo' }

export function ProfilePage({ tab }: { tab: ProfileTab }) {
  const { username = '' } = useParams()
  const yo = useYo()
  const navigate = useNavigate()
  const perfil = useAsync(() => usuariosApi.perfil(username), [username])
  const [bloqueado, setBloqueado] = useState<string | null>(null)
  const [destKey, setDestKey] = useState(0)
  const tinte = useTinte(avatarUrl(username))

  if (bloqueado === username) return <NoDisponible />
  if (perfil.loading && !perfil.data) return <CenteredLoader className="py-24" />
  if (perfil.error) {
    if (perfil.error instanceof ApiError && perfil.error.status === 404) return <NoDisponible />
    if (perfil.error instanceof ApiError && perfil.error.status === 403) return <Privada />
    return <ErrorState error={perfil.error} onRetry={perfil.reload} />
  }
  const p = perfil.data
  if (!p) return null
  const esPropio = p.id === yo.id
  const sinPermiso = !esPropio && p.es_privada && p.relacion !== 'siguiendo'

  const items: TabItem[] = [
    { id: 'publicaciones', label: 'Publicaciones', icon: 'grid_on' },
    { id: 'reels', label: 'Keeps', icon: 'movie' },
    { id: 'albumes', label: 'Álbumes', icon: 'photo_album', tone: 'tertiary' },
    { id: 'republicaciones', label: 'Republicaciones', icon: 'repeat', tone: 'primary' },
    ...(esPropio
      ? [
          { id: 'guardados', label: 'Guardados', icon: 'bookmark' },
          { id: 'archivo', label: 'Archivo', icon: 'history' },
        ]
      : []),
  ]
  const tabActual: ProfileTab = (tab === 'archivo' || tab === 'guardados') && !esPropio ? 'publicaciones' : tab

  return (
    <div className="relative isolate mx-auto w-full max-w-[935px] pb-8">
      {tinte && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 top-0 -z-10 h-80 transition-opacity duration-700"
          style={{ background: `radial-gradient(120% 100% at 50% 0%, color-mix(in oklab, ${tinte} 30%, transparent), transparent 70%)` }}
        />
      )}
      <Encabezado
        key={p.id}
        p={p}
        esPropio={esPropio}
        sinPermiso={sinPermiso}
        onRelacion={(r, prev) => {
          const delta = r === 'siguiendo' && prev !== 'siguiendo' ? 1 : prev === 'siguiendo' && r !== 'siguiendo' ? -1 : 0
          perfil.setData((old) => (old ? { ...old, relacion: r, cantidad_seguidores: old.cantidad_seguidores + delta } : p))
          if (p.es_privada && (r === 'siguiendo' || prev === 'siguiendo')) perfil.reload()
        }}
        onBloqueado={() => setBloqueado(username)}
      />
      {!sinPermiso && <HighlightsRow key={`${p.id}-${destKey}`} usuarioId={p.id} esPropio={esPropio} />}
      {sinPermiso ? (
        <div className="border-t border-outline-variant/60">
          <EmptyState icon="lock" title="Esta cuenta es privada" text="Seguila para ver sus fotos y videos." />
        </div>
      ) : (
        <>
          <div className="tabs-lamina border-t border-outline-variant/60">
            <Tabs items={items} value={tabActual} onChange={(id) => navigate(`/${p.username}${RUTA[id as ProfileTab]}`)} iconOnlyMobile />
          </div>
          <div key={tabActual} className="anim-fade-in pt-[2px] [[data-estilo=blob]_&]:md:mx-4 [[data-estilo=blob]_&]:md:overflow-hidden [[data-estilo=blob]_&]:md:rounded-[28px]">
            {tabActual === 'publicaciones' && <PostsTab usuarioId={p.id} esPropio={esPropio} />}
            {tabActual === 'reels' && <ReelsTab usuarioId={p.id} esPropio={esPropio} />}
            {tabActual === 'albumes' && <AlbumsTab usuarioId={p.id} esPropio={esPropio} />}
            {tabActual === 'republicaciones' && <RepostsTab usuarioId={p.id} esPropio={esPropio} />}
            {tabActual === 'guardados' && <GuardadosTab usuarioId={p.id} />}
            {tabActual === 'archivo' && <ArchivoTab usuarioId={p.id} onDestacada={() => setDestKey((k) => k + 1)} />}
          </div>
          {esPropio && <ProfileFab tab={tabActual} />}
        </>
      )}
    </div>
  )
}

function NoDisponible() {
  const navigate = useNavigate()
  return (
    <EmptyState
      icon="link_off"
      title="Perfil no disponible"
      text="Es posible que el enlace no funcione o que se haya eliminado el perfil."
      action={<Button onClick={() => navigate('/')}>Volver al inicio</Button>}
    />
  )
}

function Privada() {
  return <EmptyState icon="lock" title="Esta cuenta es privada" text="Seguila para ver sus fotos y videos." />
}

function Contador({ n, label, to, ficha }: { n: number; label: string; to?: string; ficha?: boolean }) {
  const contenido = ficha ? (
    <>
      <span className="num type-headline-s block">{numeroCorto(n)}</span>
      <span className="type-body-m block truncate text-on-surface-variant">{label}</span>
    </>
  ) : (
    <>
      <span className="num">{numeroCorto(n)}</span> <span className="max-md:text-on-surface-variant @[19rem]:block">{label}</span>
    </>
  )
  const cls = ficha
    ? cn('block min-w-0 rounded-[20px] bg-surface-container-highest px-4 py-3', to && 'transition-transform spring-spatial-fast hover:scale-[1.03] active:scale-95')
    : 'type-body-l min-w-0 max-md:type-body-m max-md:@[19rem]:text-center'
  return to ? (
    <Link to={to} className={cn(cls, !ficha && 'hover:opacity-80')}>
      {contenido}
    </Link>
  ) : (
    <span className={cls}>{contenido}</span>
  )
}

function Encabezado({
  p,
  esPropio,
  sinPermiso,
  onRelacion,
  onBloqueado,
}: {
  p: Perfil
  esPropio: boolean
  sinPermiso: boolean
  onRelacion: (r: Relacion, prev: Relacion) => void
  onBloqueado: () => void
}) {
  const yo = useYo()
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const blob = useUi((s) => s.estilo.ui) === 'blob'
  const [menu, setMenu] = useState(false)
  const [confirmarBloqueo, setConfirmarBloqueo] = useState(false)
  const [rel, setRel] = useState<Relacion>(p.relacion)
  const stories = useAsync(() => storiesApi.storiesPublicadas(p.id).catch(() => []), [p.id])
  const amigos = useAsync(() => (esPropio ? Promise.resolve([]) : usuariosApi.mejoresAmigos(yo.id).catch(() => [])), [yo.id, esPropio])
  const esAmigo = (amigos.data ?? []).some((u) => u.id === p.id)

  const vigentes = stories.data ?? []
  const anillo: Anillo = vigentes.length === 0 ? 'ninguno' : vigentes.some((s) => !s.vista) ? 'sin-ver' : 'visto'

  const mensaje = async () => {
    try {
      const c = await crearConversacion({ participantes: [p.id] })
      navigate(`/direct/${c.id}`)
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }
  const alternarAmigo = async () => {
    try {
      if (esAmigo) {
        await usuariosApi.quitarMejorAmigo(yo.id, p.id)
        amigos.setData((l) => (l ?? []).filter((u) => u.id !== p.id))
        snackbar('Quitado de mejores amigos')
      } else {
        await usuariosApi.agregarMejorAmigo(yo.id, p.id)
        amigos.setData((l) => [...(l ?? []), { id: p.id, username: p.username, nombre: p.nombre }])
        snackbar('Añadido a mejores amigos')
      }
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }
  const bloquear = async () => {
    try {
      await usuariosApi.bloquear(p.id)
      snackbar(`Bloqueaste a ${p.username}`)
      onBloqueado()
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }

  const acciones: MenuAction[] = [
    { label: 'Bloquear', destructive: true, onClick: () => setConfirmarBloqueo(true) },
    { label: esAmigo ? 'Quitar de mejores amigos' : 'Añadir a mejores amigos', onClick: () => void alternarAmigo() },
    {
      label: 'Copiar enlace',
      onClick: () => {
        void navigator.clipboard
          .writeText(`${window.location.origin}/${p.username}`)
          .then(() => snackbar('Enlace copiado'))
          .catch(() => snackbar('No se pudo copiar el enlace'))
      },
    },
  ]

  const avatar = (
    <span className="relative shrink-0">
      <button
        type="button"
        disabled={vigentes.length === 0 && !esPropio}
        onClick={() =>
          vigentes.length ? navegarConZoom(navigate, `/stories/${p.id}?solo=1`) : navegarConZoom(navigate, '/cuenta/editar')
        }
        aria-label={vigentes.length ? `Ver stories de ${p.username}` : esPropio ? 'Cambiar foto de perfil' : `Foto de perfil de ${p.username}`}
        className="rounded-full disabled:cursor-default"
      >
        <Avatar username={p.username} size={isMobile ? 86 : blob ? 176 : 150} anillo={anillo} />
      </button>
      {esPropio && (
        // Cambiar la foto en cualquier momento, aunque haya stories activas.
        <button
          type="button"
          onClick={() => navegarConZoom(navigate, '/cuenta/editar')}
          aria-label="Cambiar foto de perfil"
          className="absolute right-0 bottom-0 flex size-7 items-center justify-center rounded-full bg-primary text-on-primary ring-2 ring-surface"
        >
          <Icon name="photo_camera" size={16} />
        </button>
      )}
    </span>
  )

  // Perfil propio: "Editar perfil" vive en Configuración y crear va en el FAB de la esquina.
  const botones: ReactNode = esPropio ? (
    isMobile ? null : <IconButton icon="settings" label="Configuración" onClick={() => navigate('/cuenta/ajustes')} />
  ) : (
    <div className="flex items-center gap-2 max-md:w-full">
      <ButtonGroup className="max-md:flex-1">
        <span className="contents max-md:[&>button]:flex-1">
          <FollowButton
            usuarioId={p.id}
            relacion={rel}
            esPrivada={p.es_privada}
            onChange={(r) => {
              const prev = rel
              setRel(r)
              onRelacion(r, prev)
            }}
          />
        </span>
        <Button variant="tonal" className="max-md:flex-1" onClick={() => void mensaje()}>
          Mensaje
        </Button>
      </ButtonGroup>
      {!isMobile && <IconButton icon="more_horiz" label="Opciones" onClick={() => setMenu(true)} />}
    </div>
  )

  const contadores = (
    <>
      <Contador n={p.cantidad_posts} label="publicaciones" />
      <Contador n={p.cantidad_seguidores} label="seguidores" to={sinPermiso ? undefined : `/${p.username}/seguidores`} />
      <Contador n={p.cantidad_seguidos} label="seguidos" to={sinPermiso ? undefined : `/${p.username}/seguidos`} />
    </>
  )
  const bio = (
    <div>
      <p className="type-label-l emphasized">{p.nombre}</p>
      {p.bio && <p className="type-body-m whitespace-pre-line">{p.bio}</p>}
    </div>
  )

  return (
    <>
      {isMobile ? (
        <>
          <header className="sticky top-0 z-20 flex h-[calc(3rem+env(safe-area-inset-top))] pt-[env(safe-area-inset-top)] items-center gap-1 border-b border-outline-variant/60 bg-surface px-3">
            {p.es_privada && <Icon name="lock" size={18} />}
            <h1 className="type-title-m emphasized min-w-0 flex-1 truncate">{p.username}</h1>
            {esPropio ? (
              <IconButton icon="menu" label="Configuración" onClick={() => navigate('/cuenta/ajustes')} />
            ) : (
              <IconButton icon="more_horiz" label="Opciones" onClick={() => setMenu(true)} />
            )}
          </header>
          <div className="flex flex-col gap-3 px-4 pt-4">
            <div className="flex items-center gap-6">
              {avatar}
              <div className="@container min-w-0 flex-1">
                <div className="grid grid-cols-1 gap-1 @[19rem]:grid-cols-3">{contadores}</div>
              </div>
            </div>
            {bio}
            {botones}
          </div>
        </>
      ) : blob ? (
        // Ficha de perfil: foto grande, datos y contadores como bloques.
        <div className="mx-4 mt-4 mb-2 flex items-center gap-6 rounded-[32px] bg-surface-container/80 p-6 [corner-shape:squircle] lg:gap-10 lg:p-8">
          {avatar}
          <div className="flex min-w-0 flex-1 flex-col gap-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <h1 className="type-headline-l emphasized min-w-0 truncate">{p.username}</h1>
              {botones}
            </div>
            {bio}
            <div className="grid grid-cols-3 gap-3">
              <Contador ficha n={p.cantidad_posts} label="publicaciones" />
              <Contador ficha n={p.cantidad_seguidores} label="seguidores" to={sinPermiso ? undefined : `/${p.username}/seguidores`} />
              <Contador ficha n={p.cantidad_seguidos} label="seguidos" to={sinPermiso ? undefined : `/${p.username}/seguidos`} />
            </div>
          </div>
        </div>
      ) : (
        <div className="flex items-start gap-8 px-4 pt-8 pb-4 lg:gap-24 lg:px-12">
          <div className="flex w-[150px] justify-center lg:w-[230px]">{avatar}</div>
          <div className="flex min-w-0 flex-1 flex-col gap-4">
            <div className="flex flex-wrap items-center gap-4">
              <h1 className="type-title-l min-w-0 truncate">{p.username}</h1>
              {botones}
            </div>
            <div className="flex flex-wrap gap-x-10 gap-y-1">{contadores}</div>
            {bio}
          </div>
        </div>
      )}
      <ActionMenu open={menu} onClose={() => setMenu(false)} actions={acciones} />
      <Confirm
        open={confirmarBloqueo}
        title={`¿Bloquear a ${p.username}?`}
        text="No podrá ver tu perfil, tus publicaciones ni tus stories. No le avisaremos que lo bloqueaste."
        confirmLabel="Bloquear"
        destructive
        onConfirm={() => void bloquear()}
        onClose={() => setConfirmarBloqueo(false)}
      />
    </>
  )
}
