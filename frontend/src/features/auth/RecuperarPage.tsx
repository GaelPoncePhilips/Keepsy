import { useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router'
import { Button } from '../../components/ui/Button'
import { TextField } from '../../components/ui/Controls'
import { mensajeDeError } from '../../services/client'
import { recuperarPassword, restablecerPassword } from '../../services/usuarios'
import { AuthShell } from './AuthShell'

const volver = (
  <Link to="/login" className="type-label-l emphasized text-primary">
    Volver a iniciar sesión
  </Link>
)

/** Paso 1: pedir el enlace por email. */
export function RecuperarPage() {
  const [email, setEmail] = useState('')
  const [estado, setEstado] = useState<'form' | 'enviando' | 'listo'>('form')
  const [error, setError] = useState<string | null>(null)

  const enviar = async (e: FormEvent) => {
    e.preventDefault()
    if (!email.trim() || estado === 'enviando') return
    setEstado('enviando')
    setError(null)
    try {
      await recuperarPassword(email.trim())
      setEstado('listo')
    } catch (err) {
      setError(mensajeDeError(err))
      setEstado('form')
    }
  }

  return (
    <AuthShell below={volver}>
      {estado === 'listo' ? (
        <p role="status" className="type-body-m text-center">
          Si el email tiene una cuenta, te mandamos un enlace para elegir una contraseña nueva. Revisá también el spam.
        </p>
      ) : (
        <form onSubmit={(e) => void enviar(e)} className="flex flex-col gap-1" noValidate>
          <p className="type-body-m mb-3 text-center text-on-surface-variant">Ingresá tu email y te mandamos un enlace para recuperar la cuenta.</p>
          <TextField label="Email" type="email" autoComplete="email" value={email} onChange={setEmail} error={error} />
          <Button type="submit" variant="filled" size="md" full disabled={!email.trim() || estado === 'enviando'}>
            {estado === 'enviando' ? 'Enviando…' : 'Enviar enlace'}
          </Button>
        </form>
      )}
    </AuthShell>
  )
}

/** Paso 2: el enlace del mail trae ?token=… */
export function RestablecerPage() {
  const token = useSearchParams()[0].get('token') ?? ''
  const [nueva, setNueva] = useState('')
  const [estado, setEstado] = useState<'form' | 'enviando' | 'listo'>('form')
  const [error, setError] = useState<string | null>(null)
  const corta = nueva.length > 0 && nueva.length < 8

  const enviar = async (e: FormEvent) => {
    e.preventDefault()
    if (nueva.length < 8 || estado === 'enviando') return
    setEstado('enviando')
    setError(null)
    try {
      await restablecerPassword(token, nueva)
      setEstado('listo')
    } catch (err) {
      setError(mensajeDeError(err))
      setEstado('form')
    }
  }

  return (
    <AuthShell below={volver}>
      {!token ? (
        <p role="alert" className="type-body-m text-center text-error">
          El enlace no es válido. Pedí uno nuevo desde “¿Olvidaste tu contraseña?”.
        </p>
      ) : estado === 'listo' ? (
        <p role="status" className="type-body-m text-center">
          Listo, ya cambiaste tu contraseña. Iniciá sesión con la nueva.
        </p>
      ) : (
        <form onSubmit={(e) => void enviar(e)} className="flex flex-col gap-1" noValidate>
          <TextField label="Contraseña nueva" type="password" autoComplete="new-password" value={nueva} onChange={setNueva} error={corta ? 'Mínimo 8 caracteres' : error} />
          <Button type="submit" variant="filled" size="md" full disabled={nueva.length < 8 || estado === 'enviando'}>
            {estado === 'enviando' ? 'Guardando…' : 'Cambiar contraseña'}
          </Button>
        </form>
      )}
    </AuthShell>
  )
}
