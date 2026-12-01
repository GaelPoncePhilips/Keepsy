import { lazy, useEffect } from 'react'
import { BrowserRouter, Navigate, Outlet, Route, Routes, useLocation, type Location } from 'react-router'
import { ErrorBoundary } from '../components/ErrorBoundary'
import { CenteredLoader } from '../components/ui/Feedback'
import { LoginPage } from '../features/auth/LoginPage'
import { InstalarIos } from '../components/InstalarIos'
import { RecuperarPage, RestablecerPage } from '../features/auth/RecuperarPage'
import { RegisterPage } from '../features/auth/RegisterPage'
import { HomePage } from '../features/feed/HomePage'
import { ProfilePage } from '../features/profile/ProfilePage'
import { useSession } from '../stores/session'
import { AppLayout } from './layout/AppLayout'

// Pantallas secundarias en chunks aparte: la primera carga en mobile baja mucho.
const AlbumPage = lazy(() => import('../features/albums/AlbumPage').then((m) => ({ default: m.AlbumPage })))
const CreateAlbumPage = lazy(() => import('../features/albums/CreateAlbumPage').then((m) => ({ default: m.CreateAlbumPage })))
const CreatePostPage = lazy(() => import('../features/create/CreatePostPage').then((m) => ({ default: m.CreatePostPage })))
const CreateReelPage = lazy(() => import('../features/create/CreateReelPage').then((m) => ({ default: m.CreateReelPage })))
const DirectPage = lazy(() => import('../features/dm/DirectPage').then((m) => ({ default: m.DirectPage })))
const ExplorePage = lazy(() => import('../features/explore/ExplorePage').then((m) => ({ default: m.ExplorePage })))
const HashtagPage = lazy(() => import('../features/hashtags/HashtagPage').then((m) => ({ default: m.HashtagPage })))
const NotificationsPage = lazy(() => import('../features/notifications/NotificationsPage').then((m) => ({ default: m.NotificationsPage })))
const PostModal = lazy(() => import('../features/post/PostPage').then((m) => ({ default: m.PostModal })))
const PostPage = lazy(() => import('../features/post/PostPage').then((m) => ({ default: m.PostPage })))
const EditProfilePage = lazy(() => import('../features/profile/EditProfilePage').then((m) => ({ default: m.EditProfilePage })))
const FollowListPage = lazy(() => import('../features/profile/FollowListPage').then((m) => ({ default: m.FollowListPage })))
const ReelsPage = lazy(() => import('../features/reels/ReelsPage').then((m) => ({ default: m.ReelsPage })))
const SearchPage = lazy(() => import('../features/search/SearchPage').then((m) => ({ default: m.SearchPage })))
const BestFriendsPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.BestFriendsPage })))
const BlockedPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.BlockedPage })))
const NotFollowingPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.NotFollowingPage })))
const RequestsPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.RequestsPage })))
const SettingsPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.SettingsPage })))
const StatsPage = lazy(() => import('../features/settings/SettingsPages').then((m) => ({ default: m.StatsPage })))
const CreateStoryPage = lazy(() => import('../features/stories/CreateStoryPage').then((m) => ({ default: m.CreateStoryPage })))
const StoryViewerPage = lazy(() => import('../features/stories/StoryViewer').then((m) => ({ default: m.StoryViewerPage })))

function RequireAuth() {
  const estado = useSession((s) => s.estado)
  const location = useLocation()
  if (estado === 'iniciando') return <CenteredLoader className="min-h-svh items-center" />
  if (estado === 'anonimo') return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return <Outlet />
}

function OnlyAnon() {
  const estado = useSession((s) => s.estado)
  if (estado === 'iniciando') return <CenteredLoader className="min-h-svh items-center" />
  if (estado === 'autenticado') return <Navigate to="/" replace />
  return <Outlet />
}

function ArchivoRedirect() {
  const u = useSession((s) => s.usuario)
  return <Navigate to={u ? `/${u.username}/archivo` : '/'} replace />
}

/**
 * Rutas. El detalle de post usa el patrón "background location": en escritorio, abrir /p/:id desde
 * una grilla o el feed lo muestra como modal de dos columnas sobre la pantalla anterior.
 */
function AppRoutes() {
  const location = useLocation()
  const state = location.state as { background?: Location } | null
  const background = state?.background
  const sesionId = useSession((s) => s.sesionId)

  return (
    <>
      <Routes location={background ?? location} key={sesionId}>
        <Route element={<OnlyAnon />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/registro" element={<RegisterPage />} />
          <Route path="/recuperar" element={<RecuperarPage />} />
          <Route path="/restablecer" element={<RestablecerPage />} />
        </Route>
        <Route element={<RequireAuth />}>
          <Route element={<AppLayout />}>
            <Route index element={<HomePage />} />
            <Route path="/buscar" element={<SearchPage />} />
            <Route path="/explorar" element={<ExplorePage />} />
            <Route path="/hashtags/:nombre" element={<HashtagPage />} />
            <Route path="/reels" element={<ReelsPage />} />
            <Route path="/reels/:id" element={<ReelsPage />} />
            <Route path="/p/:id" element={<PostPage />} />
            <Route path="/stories/:usuarioId" element={<StoryViewerPage modo="usuario" />} />
            <Route path="/destacadas/:id" element={<StoryViewerPage modo="destacada" />} />
            <Route path="/story/:id" element={<StoryViewerPage modo="story" />} />
            <Route path="/direct" element={<DirectPage />} />
            <Route path="/direct/solicitudes" element={<DirectPage />} />
            <Route path="/direct/nuevo" element={<DirectPage />} />
            <Route path="/direct/:convId" element={<DirectPage />} />
            <Route path="/notificaciones" element={<NotificationsPage />} />
            <Route path="/crear/publicacion" element={<CreatePostPage />} />
            <Route path="/crear/reel" element={<CreateReelPage />} />
            <Route path="/crear/story" element={<CreateStoryPage />} />
            <Route path="/albumes/nuevo" element={<CreateAlbumPage />} />
            <Route path="/albumes/:id" element={<AlbumPage />} />
            <Route path="/cuenta/editar" element={<EditProfilePage />} />
            <Route path="/cuenta/ajustes" element={<SettingsPage />} />
            <Route path="/cuenta/estadisticas" element={<StatsPage />} />
            <Route path="/cuenta/no-me-siguen" element={<NotFollowingPage />} />
            <Route path="/cuenta/solicitudes" element={<RequestsPage />} />
            <Route path="/cuenta/mejores-amigos" element={<BestFriendsPage />} />
            <Route path="/cuenta/bloqueados" element={<BlockedPage />} />
            <Route path="/cuenta/archivo" element={<ArchivoRedirect />} />
            <Route path="/:username" element={<ProfilePage tab="publicaciones" />} />
            <Route path="/:username/reels" element={<ProfilePage tab="reels" />} />
            <Route path="/:username/albumes" element={<ProfilePage tab="albumes" />} />
            <Route path="/:username/republicaciones" element={<ProfilePage tab="republicaciones" />} />
            <Route path="/:username/archivo" element={<ProfilePage tab="archivo" />} />
            <Route path="/:username/seguidores" element={<FollowListPage tipo="seguidores" />} />
            <Route path="/:username/seguidos" element={<FollowListPage tipo="seguidos" />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Route>
      </Routes>
      {background && (
        <Routes>
          <Route path="/p/:id" element={<PostModal />} />
        </Routes>
      )}
    </>
  )
}

export function App() {
  const iniciar = useSession((s) => s.iniciar)
  useEffect(() => {
    void iniciar()
  }, [iniciar])
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <AppRoutes />
        <InstalarIos />
      </BrowserRouter>
    </ErrorBoundary>
  )
}
