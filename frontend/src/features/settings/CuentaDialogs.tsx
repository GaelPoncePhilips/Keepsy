/** Diálogos de cuenta: cambiar contraseña y borrar cuenta (PATCH/DELETE /usuarios/{id}). */
import { useState } from 'react'
import { Button } from '../../components/ui/Button'
import { TextField } from '../../components/ui/Controls'
import { Dialog } from '../../components/ui/Overlay'
import { auth, mensajeDeError } from '../../services/client'
import * as usuariosApi from '../../services/usuarios'
import { useSession, useYo } from '../../stores/session'
import { snackbar } from '../../stores/ui'

export function PasswordDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const yo = useYo()
  const [actual, setActual] = useState('')
  const [nueva, setNueva] = useState('')
  const [repetir, setRepetir] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  const cerrar = () => {
    setActual('')
    setNueva('')
    setRepetir('')
    setError(null)
    onClose()
  }
  const guardar = async () => {
    if (nueva.length < 8 || nueva.length > 72) return setError('La contraseña nueva debe tener entre 8 y 72 caracteres')
    if (nueva !== repetir) return setError('Las contraseñas no coinciden')
    if (nueva === actual) return setError('La contraseña nueva tiene que ser distinta')
    setBusy(true)
    setError(null)
    try {
      const t = await usuariosApi.cambiarPassword(yo.id, { actual, nueva })
      auth.setTokens(t.access_token, t.refresh_token ?? null)
      snackbar('Contraseña actualizada. Se cerraron tus otras sesiones')
      cerrar()
    } catch (e) {
      setError(mensajeDeError(e))
    } finally {
      setBusy(false)
    }
  }
  return (
    <Dialog
      open={open}
      onClose={cerrar}
      title="Cambiar contraseña"
      actions={
        <>
          <Button variant="text" onClick={cerrar} disabled={busy}>
            Cancelar
          </Button>
          <Button onClick={() => void guardar()} disabled={busy || !actual || !nueva || !repetir}>
            Guardar
          </Button>
        </>
      }
    >
      <form
        className="space-y-2 px-6 py-4"
        onSubmit={(e) => {
          e.preventDefault()
          void guardar()
        }}
      >
        <TextField label="Contraseña actual" type="password" autoComplete="current-password" value={actual} onChange={setActual} />
        <TextField label="Contraseña nueva" type="password" autoComplete="new-password" maxLength={72} value={nueva} onChange={setNueva} hint="Mínimo 8 caracteres" />
        <TextField label="Repetí la contraseña nueva" type="password" autoComplete="new-password" value={repetir} onChange={setRepetir} error={error} />
        <button type="submit" hidden />
      </form>
    </Dialog>
  )
}

export function BorrarCuentaDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const yo = useYo()
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  const cerrar = () => {
    setPassword('')
    setError(null)
    onClose()
  }
  const borrar = async () => {
    setBusy(true)
    setError(null)
    try {
      await usuariosApi.borrarCuenta(yo.id, password)
      snackbar('Tu cuenta fue eliminada')
      // Los tokens ya fueron revocados: se evita llamar a /auth/logout.
      auth.setToken(null)
      useSession.getState().logout()
    } catch (e) {
      setError(mensajeDeError(e))
      setBusy(false)
    }
  }
  return (
    <Dialog
      open={open}
      onClose={cerrar}
      title="Eliminar cuenta"
      actions={
        <>
          <Button variant="text" onClick={cerrar} disabled={busy}>
            Cancelar
          </Button>
          <button
            type="button"
            onClick={() => void borrar()}
            disabled={busy || !password}
            className="state type-label-l emphasized h-10 rounded-full px-4 text-error disabled:opacity-40"
          >
            Eliminar cuenta
          </button>
        </>
      }
    >
      <form
        className="space-y-2 px-6 py-4"
        onSubmit={(e) => {
          e.preventDefault()
          void borrar()
        }}
      >
        <p className="type-body-m text-on-surface-variant">
          Tu perfil, tus publicaciones y tus datos dejarán de verse y se cerrará tu sesión. Ingresá tu contraseña para confirmar.
        </p>
        <TextField label="Contraseña" type="password" autoComplete="current-password" value={password} onChange={setPassword} error={error} />
        <button type="submit" hidden />
      </form>
    </Dialog>
  )
}
