/** Solo entorno de pruebas (VITE_DEV_MODE con backend real): endpoints /dev/* del backend con DEV_MODE=true. */
import { api } from './client'
import type { TokenDTO } from '../types/api'

export interface UsuarioDev {
  id: number
  username: string
  nombre: string
  es_privada: boolean
}

export const usuariosDev = () => api.get<UsuarioDev[]>('/dev/usuarios')
export const loginComo = (id: number) => api.post<TokenDTO>(`/dev/login-as/${id}`)
export const borrarUsuarioDev = (id: number) => api.del(`/dev/usuarios/${id}`)
export const borrarDev = (tipo: 'posts' | 'comentarios' | 'stories' | 'albums' | 'destacadas', id: number) => api.del(`/dev/${tipo}/${id}`)
/** Reemplaza la base de pruebas por una copia de la de producción. */
export const pullProduccion = () => api.post<{ ok: boolean }>('/dev/pull')
