/** Estado compartido de la búsqueda: recientes (localStorage) y debounce. */
import { useEffect, useState } from 'react'
import type { UsuarioResumen } from '../../types/api'

const KEY_RECIENTES = 'keepsy.busquedas.recientes'

function leerRecientes(): UsuarioResumen[] {
  try {
    const v: unknown = JSON.parse(localStorage.getItem(KEY_RECIENTES) ?? '[]')
    if (!Array.isArray(v)) return []
    return v.filter(
      (x): x is UsuarioResumen =>
        typeof x === 'object' && x !== null && typeof (x as UsuarioResumen).id === 'number' && typeof (x as UsuarioResumen).username === 'string',
    )
  } catch {
    return []
  }
}

function guardarRecientes(lista: UsuarioResumen[]): void {
  try {
    localStorage.setItem(KEY_RECIENTES, JSON.stringify(lista))
  } catch {
    /* sin almacenamiento */
  }
}

export function useRecientes() {
  const [recientes, setRecientes] = useState<UsuarioResumen[]>(leerRecientes)
  const poner = (lista: UsuarioResumen[]) => {
    setRecientes(lista)
    guardarRecientes(lista)
  }
  return {
    recientes,
    agregar: (u: UsuarioResumen) => poner([u, ...recientes.filter((r) => r.id !== u.id)].slice(0, 8)),
    borrar: () => poner([]),
  }
}

/** Debounce simple de un valor. */
export function useDebounced(value: string, ms: number): string {
  const [v, setV] = useState(value)
  useEffect(() => {
    const t = window.setTimeout(() => setV(value), ms)
    return () => window.clearTimeout(t)
  }, [value, ms])
  return v
}
