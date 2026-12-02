/** Selector de paleta: cada tarjeta es una vista previa con los colores reales del tema activo. */
import { useMemo, useSyncExternalStore } from 'react'
import { Icon } from '../../components/ui/Icon'
import { useUi } from '../../stores/ui'
import { PALETAS, variables } from '../../theme/paletas'

const consultaOscuro = () => window.matchMedia('(prefers-color-scheme: dark)')

function suscribir(avisar: () => void) {
  const m = consultaOscuro()
  m.addEventListener('change', avisar)
  return () => m.removeEventListener('change', avisar)
}

export function SelectorPaleta() {
  const tema = useUi((s) => s.tema)
  const paleta = useUi((s) => s.paleta)
  const setPaleta = useUi((s) => s.setPaleta)
  const sistemaOscuro = useSyncExternalStore(suscribir, () => consultaOscuro().matches)
  const dark = tema === 'oscuro' || (tema === 'sistema' && sistemaOscuro)
  const muestras = useMemo(() => PALETAS.map((p) => ({ ...p, v: variables(p.id, dark) })), [dark])

  return (
    <div className="grid grid-cols-2 gap-3 px-4 py-2 sm:grid-cols-3">
      {muestras.map(({ id, nombre, descripcion, v }) => {
        const activa = paleta === id
        const c = (rol: string) => v[`md-sys-color-${rol}`]
        return (
          <button
            key={id}
            type="button"
            aria-pressed={activa}
            onClick={() => setPaleta(id)}
            className={`state flex flex-col gap-2 rounded-lg border-2 p-2 text-left ${activa ? 'border-primary' : 'border-outline-variant'}`}
          >
            <span aria-hidden="true" className="flex w-full flex-col gap-2 rounded-md p-2" style={{ background: c('surface') }}>
              <span className="flex items-center gap-1.5 rounded-sm p-1.5" style={{ background: c('surface-container-high') }}>
                <span className="size-5 shrink-0 rounded-full" style={{ background: c('primary-container') }} />
                <span className="h-1.5 flex-1 rounded-full" style={{ background: c('on-surface') }} />
                <span className="h-1.5 w-4 rounded-full" style={{ background: c('on-surface-variant') }} />
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-5 flex-1 rounded-full" style={{ background: c('primary') }} />
                <span className="size-5 rounded-full" style={{ background: c('secondary-container') }} />
                <span className="size-5 rounded-full" style={{ background: v['keepsy-nav-icono'] }} />
              </span>
            </span>
            <span className="flex items-center gap-1">
              <span className="type-title-s flex-1">{nombre}</span>
              {activa && <Icon name="check_circle" fill size={18} className="text-primary" />}
            </span>
            <span className="type-body-s text-on-surface-variant">{descripcion}</span>
          </button>
        )
      })}
    </div>
  )
}
