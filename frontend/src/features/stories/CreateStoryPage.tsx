import { useState } from 'react'
import { navegarConZoom } from '../../lib/transicion'
import { useNavigate } from 'react-router'
import { ScreenHeader } from '../../components/shared'
import { Button } from '../../components/ui/Button'
import { Switch } from '../../components/ui/Controls'
import { mensajeDeError } from '../../services/client'
import * as storiesApi from '../../services/stories'
import { snackbar } from '../../stores/ui'
import { subirSiLocal } from '../../services/media'
import { Pasos } from '../create/CreateForm'
import { ImageEditor } from '../create/ImageEditor'
import { MediaPicker, type MediaElegida } from '../create/MediaPicker'

export function CreateStoryPage() {
  const navigate = useNavigate()
  const [media, setMedia] = useState<MediaElegida | null>(null)
  const [amigos, setAmigos] = useState(false)
  const [busy, setBusy] = useState(false)
  const [original, setOriginal] = useState<string | null>(null)
  const [editado, setEditado] = useState(false)
  const elegir = (m: MediaElegida | null) => {
    setMedia(m)
    setOriginal(m?.url_imagen ?? null)
    setEditado(false)
  }
  const editando = !!original && !editado

  const compartir = async () => {
    if (!media || editando) return
    setBusy(true)
    try {
      await storiesApi.crearStory({ url_imagen: await subirSiLocal(media.url_imagen), solo_mejores_amigos: amigos })
      snackbar(amigos ? 'Story compartida con Mejores amigos' : 'Story compartida')
      navigate('/')
    } catch (e) {
      snackbar(mensajeDeError(e))
      setBusy(false)
    }
  }

  return (
    <div className={`mx-auto w-full pb-8 ${editando ? "max-w-[1000px]" : "max-w-[420px]"}`}>
      <ScreenHeader
        title="Nueva story"
        onBack={editado ? () => setEditado(false) : () => navegarConZoom(navigate, -1)}
        action={
          <Button size="sm" disabled={!media || busy || editando} onClick={() => void compartir()}>
            Compartir
          </Button>
        }
      />
      <Pasos paso={!media ? 'elegir' : editando ? 'editar' : 'publicar'} />
      {editando && original ? (
        <ImageEditor
          src={original}
          proporciones={['9:16']}
          onCancelar={() => elegir(null)}
          onListo={(url) => {
            setMedia((m) => (m ? { ...m, url_imagen: url } : m))
            setEditado(true)
          }}
        />
      ) : (
      <div className="space-y-4 px-4 pt-2">
        <div className="overflow-hidden rounded-lg">
          <MediaPicker accept="foto" aspect="9 / 16" value={media} onChange={elegir} />
        </div>
        <Switch
          checked={amigos}
          onChange={setAmigos}
          icon="crown"
          label="Solo mejores amigos"
          description="Solo la verán las personas de tu lista de mejores amigos"
        />
        <Button full disabled={!media || busy || editando} onClick={() => void compartir()}>
          Compartir
        </Button>
      </div>
      )}
    </div>
  )
}
