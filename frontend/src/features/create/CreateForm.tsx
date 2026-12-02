import { useState } from 'react'
import { navegarConZoom } from '../../lib/transicion'
import { useNavigate } from 'react-router'
import { ScreenHeader } from '../../components/shared'
import { TextField } from '../../components/ui/Controls'
import { useIsMobile } from '../../lib/hooks'
import { mensajeDeError } from '../../services/client'
import { subirSiLocal } from '../../services/media'
import { crearPost } from '../../services/posts'
import { snackbar } from '../../stores/ui'
import { ImageEditor } from './ImageEditor'
import { MediaPicker, type MediaElegida } from './MediaPicker'

/** Formulario común de "Nueva publicación" y "Nuevo reel". */
export function CreateForm({
  tipo,
  titulo,
  destino,
  mensaje,
}: {
  tipo: 'foto' | 'reel'
  titulo: string
  destino: string
  mensaje: string
}) {
  const navigate = useNavigate()
  const mobile = useIsMobile()
  const [media, setMedia] = useState<MediaElegida | null>(null)
  const [texto, setTexto] = useState('')
  const [enviando, setEnviando] = useState(false)
  // Pasos (solo fotos): elegir → editar → publicar
  const [paso, setPaso] = useState<'elegir' | 'editar' | 'publicar'>('elegir')
  const [original, setOriginal] = useState<string | null>(null)
  const elegir = (m: MediaElegida | null) => {
    setMedia(m)
    if (m && tipo === 'foto') {
      setOriginal(m.url_imagen)
      setPaso('editar')
    }
  }

  const compartir = async () => {
    if (!media || enviando) return
    setEnviando(true)
    try {
      const descripcion = texto.trim() || null
      const [url_imagen, url_video] = await Promise.all([subirSiLocal(media.url_imagen), subirSiLocal(media.url_video)])
      await crearPost(
        tipo === 'foto'
          ? { tipo: 'foto', url_imagen, descripcion }
          : {
              tipo: 'reel',
              url_imagen,
              url_video,
              duracion_seg: media.duracion_seg,
              descripcion,
            },
      )
      snackbar(mensaje)
      navigate(destino)
    } catch (e) {
      snackbar(mensajeDeError(e))
      setEnviando(false)
    }
  }

  const puede = !!media && !enviando && (tipo === 'reel' || paso === 'publicar')
  return (
    <div>
      <ScreenHeader
        title={titulo}
        onBack={paso === 'publicar' ? () => setPaso('editar') : mobile ? () => navegarConZoom(navigate, -1) : undefined}
        action={
          <button
            type="button"
            disabled={!puede}
            onClick={() => void compartir()}
            className="state h-10 rounded-full px-3 type-label-l emphasized text-primary disabled:text-on-surface/40"
          >
            {enviando ? 'Enviando…' : 'Compartir'}
          </button>
        }
      />
      {tipo === 'foto' && <Pasos paso={paso} />}
      {tipo === 'foto' && paso === 'editar' && original ? (
        <ImageEditor
          src={original}
          onCancelar={() => {
            setMedia(null)
            setPaso('elegir')
          }}
          onListo={(url) => {
            setMedia((m) => (m ? { ...m, url_imagen: url } : m))
            setPaso('publicar')
          }}
        />
      ) : (
      <div className="mx-auto grid max-w-[900px] gap-4 p-4 lg:grid-cols-2 lg:gap-8 lg:py-8">
        <div className={tipo === 'reel' ? 'mx-auto w-full max-w-[360px] lg:max-w-none' : undefined}>
          <MediaPicker accept={tipo === 'foto' ? 'foto' : 'video'} aspect={tipo === 'foto' ? '1 / 1' : '9 / 16'} value={media} onChange={elegir} />
        </div>
        <div>
          <TextField label="Escribí una descripción…" value={texto} onChange={setTexto} multiline maxLength={2200} hint="Los #hashtags se detectan solos" />
          {tipo === 'foto' && paso === 'publicar' && (
            <p className="mt-3 type-body-s text-on-surface-variant">Revisá cómo queda. Tocá la flecha de atrás para seguir editando o “Compartir” para publicar.</p>
          )}
        </div>
      </div>
      )}
    </div>
  )
}

const PASOS = [
  { id: 'elegir', nombre: 'Elegir' },
  { id: 'editar', nombre: 'Editar' },
  { id: 'publicar', nombre: 'Publicar' },
] as const

/** Indicador de pasos del flujo de creación. */
export function Pasos({ paso }: { paso: (typeof PASOS)[number]['id'] }) {
  const actual = PASOS.findIndex((p) => p.id === paso)
  return (
    <ol className="mx-auto flex max-w-[480px] items-center justify-center gap-2 px-4 pt-3" aria-label="Pasos">
      {PASOS.map((p, i) => (
        <li key={p.id} className="flex items-center gap-2" aria-current={i === actual ? 'step' : undefined}>
          <span
            className={`grid size-6 place-items-center rounded-full type-label-m ${i <= actual ? 'bg-primary text-on-primary' : 'bg-surface-container-high text-on-surface-variant'}`}
          >
            {i + 1}
          </span>
          <span className={`type-label-l ${i === actual ? 'emphasized' : 'text-on-surface-variant'}`}>{p.nombre}</span>
          {i < PASOS.length - 1 && <span className="h-px w-6 bg-outline-variant" aria-hidden />}
        </li>
      ))}
    </ol>
  )
}
