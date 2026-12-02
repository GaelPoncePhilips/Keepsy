import { useState } from 'react'
import { Button } from '../../components/ui/Button'
import { IconButton } from '../../components/ui/IconButton'
import { ActionMenu } from '../../components/ui/Overlay'
import { ocultarAnuncio } from '../../services/anuncios'
import { mensajeDeError } from '../../services/client'
import { snackbar } from '../../stores/ui'
import type { Anuncio } from '../../types/api'

/** Publicación patrocinada: misma estructura plana que un post, con etiqueta "Publicidad" y botón de acción. */
export function AdCard({ anuncio, onHide }: { anuncio: Anuncio; onHide: () => void }) {
  const [menu, setMenu] = useState(false)
  const abrir = () => window.open(anuncio.url_destino, '_blank', 'noopener,noreferrer')

  return (
    <article aria-label={`Publicidad de ${anuncio.anunciante}`} className="pb-4">
      <header className="flex items-center gap-2.5 px-3 py-2 md:px-0">
        <span
          aria-hidden="true"
          className="flex size-8 shrink-0 items-center justify-center rounded-full bg-secondary-container text-base"
        >
          {anuncio.logo ?? anuncio.anunciante.slice(0, 1)}
        </span>
        <p className="min-w-0 flex-1">
          <span className="type-label-l emphasized block truncate font-semibold">{anuncio.anunciante}</span>
          <span className="type-body-s block text-on-surface-variant">Publicidad</span>
        </p>
        <IconButton icon="more_horiz" label="Opciones del anuncio" onClick={() => setMenu(true)} />
      </header>

      <button type="button" onClick={abrir} className="block w-full md:overflow-hidden md:rounded-xs" aria-label={anuncio.titulo}>
        <img
          decoding="async"
          loading="lazy"
          src={anuncio.url_imagen}
          alt=""
          className="aspect-square w-full object-cover"
        />
      </button>

      <div className="flex items-center gap-3 border-b border-outline-variant bg-surface-container-low px-3 py-2.5">
        <p className="type-title-s emphasized min-w-0 flex-1 truncate">{anuncio.titulo}</p>
        <Button size="sm" icon="open_in_new" onClick={abrir}>
          {anuncio.cta}
        </Button>
      </div>

      <p className="type-body-m px-3 pt-2 md:px-0">
        <span className="emphasized font-semibold">{anuncio.anunciante}</span> {anuncio.texto ?? ''}
      </p>

      <ActionMenu
        open={menu}
        onClose={() => setMenu(false)}
        actions={[
          {
            label: 'Ocultar anuncio',
            icon: 'visibility_off',
            onClick: () => {
              onHide()
              snackbar('No vas a ver más este anuncio')
              ocultarAnuncio(anuncio.id).catch((e: unknown) => snackbar(mensajeDeError(e)))
            },
          },
          { label: 'Ir al sitio', icon: 'open_in_new', onClick: abrir },
        ]}
      />
    </article>
  )
}
