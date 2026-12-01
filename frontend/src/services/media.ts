/** Subida de imágenes y videos (POST /media). */
import { env } from '../config/env'
import { ApiError, auth, request } from './client'

export interface MediaSubida {
  url: string
  tipo: 'imagen' | 'video'
  tamano_bytes: number
}

/**
 * POST /media — multipart, campo `archivo` → {url, tipo, tamano_bytes}. 400 si el formato no es
 * JPG/PNG/WEBP/GIF/MP4/MOV/WEBM o supera 10 MB (imagen) / 100 MB (video).
 * Con el mock no hay servidor de archivos: se usa una URL de objeto (vive mientras la pestaña esté abierta).
 */
export async function subirArchivo(archivo: Blob, nombre = 'archivo'): Promise<string> {
  if (env.useMock) return URL.createObjectURL(archivo)
  const form = new FormData()
  form.append('archivo', archivo, archivo instanceof File ? archivo.name : nombre)
  const r = await request<MediaSubida>('POST', '/media', { body: form })
  return r.url
}

/** Convierte un data: URL (p. ej. la portada capturada de un video) en Blob para subirlo. */
export async function dataUrlABlob(dataUrl: string): Promise<Blob> {
  return (await fetch(dataUrl)).blob()
}


/** Lado más largo al que se achican las fotos antes de subirlas (ahorra datos y memoria en mobile). */
const LADO_MAX = 1440

function esLocal(url: string | null | undefined): url is string {
  return !!url && (url.startsWith('blob:') || url.startsWith('data:'))
}

/** Achica una imagen grande a LADO_MAX y la recomprime como JPEG. Si no hace falta, devuelve el blob tal cual. */
async function achicar(blob: Blob): Promise<Blob> {
  if (!blob.type.startsWith('image/') || blob.type === 'image/gif') return blob
  try {
    const bmp = await createImageBitmap(blob)
    const escala = Math.min(1, LADO_MAX / Math.max(bmp.width, bmp.height))
    if (escala === 1 && blob.size < 1_500_000) return blob
    const c = document.createElement('canvas')
    c.width = Math.round(bmp.width * escala)
    c.height = Math.round(bmp.height * escala)
    c.getContext('2d')!.drawImage(bmp, 0, 0, c.width, c.height)
    bmp.close()
    return await new Promise<Blob>((ok) => c.toBlob((b) => ok(b ?? blob), 'image/jpeg', 0.86))
  } catch {
    return blob
  }
}

/**
 * Si la URL es local del navegador (blob:/data:), sube el archivo a POST /media y devuelve la URL pública.
 * URLs ya públicas (http…) y el modo mock se devuelven sin cambios.
 */
export async function subirSiLocal(url: string): Promise<string>
export async function subirSiLocal(url: string | null | undefined): Promise<string | null | undefined>
export async function subirSiLocal(url: string | null | undefined) {
  if (!esLocal(url) || env.useMock) return url
  const original = await (await fetch(url)).blob()
  const blob = await achicar(original)
  const ext = blob.type.split('/')[1]?.split(';')[0] || 'bin'
  const form = new FormData()
  form.append('archivo', blob, `subida.${ext}`)
  const token = auth.getToken()
  let res: Response
  try {
    res = await fetch(`${env.apiUrl}/media`, {
      method: 'POST',
      headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      body: form,
    })
  } catch {
    throw new ApiError(0, { error: 'NetworkError', message: 'No se pudo subir el archivo' })
  }
  if (!res.ok) throw new ApiError(res.status, { error: 'UploadError', message: `No se pudo subir el archivo (${res.status})` })
  return ((await res.json()) as { url: string }).url
}
