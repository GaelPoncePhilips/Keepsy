import { useState } from 'react'
import { mensajeDeError } from '../../services/client'
import { guardarPost, quitarGuardado } from '../../services/posts'
import { snackbar } from '../../stores/ui'
import type { Post } from '../../types/api'

/** Guardar / quitar de guardados (POST/DELETE /posts/{id}/guardado), optimista y con vuelta atrás si falla. */
export function useGuardado(post: Post) {
  const [guardado, setGuardado] = useState(post.guardado === true)
  const [busy, setBusy] = useState(false)
  const alternar = async (aviso = true) => {
    if (busy) return
    const nuevo = !guardado
    setGuardado(nuevo)
    setBusy(true)
    try {
      await (nuevo ? guardarPost(post.id) : quitarGuardado(post.id))
      if (aviso) snackbar(nuevo ? 'Guardado' : 'Eliminado de guardados')
    } catch (e) {
      setGuardado(!nuevo)
      snackbar(mensajeDeError(e))
    } finally {
      setBusy(false)
    }
  }
  return { guardado, alternar }
}
