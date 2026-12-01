import { useState } from 'react'
import { useNavigate } from 'react-router'
import { Avatar } from '../../components/ui/Avatar'
import { Dialog } from '../../components/ui/Overlay'
import { Icon } from '../../components/ui/Icon'
import { IconButton } from '../../components/ui/IconButton'
import { LoadingShape } from '../../components/ui/Feedback'
import { env } from '../../config/env'
import { cn, useAsync } from '../../lib/hooks'
import { mensajeDeError } from '../../services/client'
import * as devApi from '../../services/dev'
import { cuentasDev } from '../../services/temporal/local'
import { useBadges } from '../../stores/badges'
import { useSession } from '../../stores/session'
import { snackbar, useUi } from '../../stores/ui'

/** Cambia de cuenta de desarrollo sin recargar la página (mock: login con la cuenta de prueba; entorno /test: sin contraseña). */
export function useCambiarCuenta() {
  const login = useSession((s) => s.login)
  const entrarConTokens = useSession((s) => s.entrarConTokens)
  const navigate = useNavigate()
  const [cambiando, setCambiando] = useState<string | null>(null)
  const cambiar = async (username: string, entrar: () => Promise<void>) => {
    setCambiando(username)
    try {
      useUi.getState().setPanel(null)
      useBadges.getState().reset()
      await entrar()
      void useBadges.getState().refrescar()
      navigate('/')
      snackbar(`Ahora sos @${username}`)
    } catch (e) {
      snackbar(mensajeDeError(e))
    } finally {
      setCambiando(null)
    }
  }
  const cambiarMock = (email: string, password: string, username: string) => cambiar(username, () => login(email, password))
  const cambiarReal = (id: number, username: string) =>
    cambiar(username, async () => {
      const t = await devApi.loginComo(id)
      await entrarConTokens(t.access_token, t.refresh_token ?? null)
    })
  return { cambiarMock, cambiarReal, cambiando }
}

interface Cuenta {
  key: string
  username: string
  nombre: string
  privada: boolean
  id?: number
  email?: string
  password?: string
}

export function DevSwitcherList({ onDone, compact }: { onDone?: () => void; compact?: boolean }) {
  const yo = useSession((s) => s.usuario)
  const { cambiarMock, cambiarReal, cambiando } = useCambiarCuenta()
  const real = !env.useMock
  const remotas = useAsync(() => (real ? devApi.usuariosDev() : Promise.resolve([])), [real])
  const [filtro, setFiltro] = useState('')
  if (!env.devMode) return null
  const cuentas: Cuenta[] = real
    ? (remotas.data ?? []).map((u) => ({ key: String(u.id), id: u.id, username: u.username, nombre: u.nombre, privada: u.es_privada }))
    : cuentasDev.map((c) => ({ key: c.username, username: c.username, nombre: c.nombre, privada: !!c.privada, email: c.email, password: c.password }))
  const visibles = cuentas.filter((c) => c.username.includes(filtro.trim().toLowerCase()))
  const borrar = async (c: Cuenta) => {
    if (!c.id || !window.confirm(`¿Borrar a @${c.username} y todo su contenido? No se puede deshacer.`)) return
    try {
      await devApi.borrarUsuarioDev(c.id)
      snackbar(`@${c.username} borrado`)
      remotas.reload()
    } catch (e) {
      snackbar(mensajeDeError(e))
    }
  }
  if (real && remotas.loading && !remotas.data) return <div className="p-4"><LoadingShape size={28} /></div>
  return (
    <div>
      {real && cuentas.length > 8 && (
        <input
          value={filtro}
          onChange={(e) => setFiltro(e.target.value)}
          placeholder="Filtrar usuarios…"
          aria-label="Filtrar usuarios"
          className="type-body-m mx-4 my-2 h-10 w-[calc(100%-2rem)] rounded-full border border-outline-variant bg-transparent px-4 outline-none"
        />
      )}
      <ul className={cn('flex flex-col', (compact || real) && 'max-h-72 overflow-y-auto')}>
        {visibles.map((c) => {
          const actual = c.username === yo?.username
          return (
            <li key={c.key} className="flex items-center">
              <button
                type="button"
                disabled={actual || cambiando !== null}
                onClick={() =>
                  void (c.id !== undefined ? cambiarReal(c.id, c.username) : cambiarMock(c.email ?? '', c.password ?? '', c.username)).then(() => onDone?.())
                }
                className="state flex min-w-0 flex-1 items-center gap-3 px-4 py-2 text-left disabled:cursor-default"
              >
                <Avatar username={c.username} size={36} />
                <span className="min-w-0 flex-1">
                  <span className="type-label-l emphasized flex items-center gap-1 truncate">
                    {c.username}
                    {c.privada && <Icon name="lock" size={14} className="text-on-surface-variant" />}
                  </span>
                  <span className="type-body-s block truncate text-on-surface-variant">{c.nombre}</span>
                </span>
                {cambiando === c.username ? <LoadingShape size={22} /> : actual ? <Icon name="check_circle" fill className="text-primary" /> : null}
              </button>
              {real && !actual && <IconButton icon="delete" label={`Borrar a ${c.username}`} onClick={() => void borrar(c)} />}
            </li>
          )
        })}
      </ul>
    </div>
  )
}

export function DevSwitcherDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <Dialog open={open} onClose={onClose} title="Cambiar de cuenta (pruebas)" width={420}>
      <p className="px-4 pt-3 pb-1 type-body-s text-on-surface-variant">
        {env.useMock ? 'Contraseña de todas las cuentas de prueba: keepsy123' : 'Entrás sin contraseña. El tacho borra la cuenta y todo su contenido.'}
      </p>
      <DevSwitcherList onDone={onClose} />
    </Dialog>
  )
}
