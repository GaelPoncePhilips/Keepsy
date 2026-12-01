import { useEffect } from 'react'
import type { ReactNode } from 'react'
import { esIOS, esSafariIOS, estaEnStandalone, usePwa } from '../pwa'
import { Button } from './ui/Button'
import { Icon } from './ui/Icon'
import { Sheet } from './ui/Overlay'

const CLAVE = 'keepsy.iosInstall.descartado'
const DIAS_SIN_MOLESTAR = 1
const DEMORA_MS = 1200

const esMovil = () => esIOS() || /android|mobile/i.test(navigator.userAgent)

function descartadoRecientemente(): boolean {
  try {
    const guardado = localStorage.getItem(CLAVE)
    if (!guardado) return false
    const t = Date.parse(guardado)
    return Number.isFinite(t) && Date.now() - t < DIAS_SIN_MOLESTAR * 86_400_000
  } catch {
    return false
  }
}

function recordarDescarte(): void {
  try {
    localStorage.setItem(CLAVE, new Date().toISOString())
  } catch {
    /* modo privado o almacenamiento bloqueado */
  }
}

function Paso({ n, children }: { n: number; children: ReactNode }) {
  return (
    <li className="flex items-center gap-4 rounded-lg bg-surface-container-high px-4 py-3">
      <span className="type-label-l emphasized flex size-8 shrink-0 items-center justify-center rounded-full bg-primary-container text-on-primary-container">
        {n}
      </span>
      <span className="type-body-l flex flex-wrap items-center gap-x-1.5 text-on-surface">{children}</span>
    </li>
  )
}

/**
 * Invitación a instalar la app: aparece al entrar desde un celular (no instalada) y a demanda.
 * Android/Chrome instala con un toque; iOS no tiene ese aviso, así que se explican los pasos.
 */
export function InstalarIos() {
  const abierta = usePwa((s) => s.mostrarAyudaIos)
  const instalada = usePwa((s) => s.instalada)
  const abrir = usePwa((s) => s.abrirAyudaIos)
  const cerrar = usePwa((s) => s.cerrarAyudaIos)
  const instalable = usePwa((s) => s.instalable)
  const instalar = usePwa((s) => s.instalar)

  useEffect(() => {
    if (!esMovil() || estaEnStandalone() || descartadoRecientemente()) return
    const t = window.setTimeout(abrir, DEMORA_MS)
    return () => window.clearTimeout(t)
  }, [abrir])

  const cerrarYRecordar = () => {
    recordarDescarte()
    cerrar()
  }

  if (!esMovil() || instalada || estaEnStandalone()) return null
  const ios = esIOS()
  const safari = esSafariIOS()

  return (
    <Sheet open={abierta} onClose={cerrarYRecordar} title="Instalá Keepsy en tu celular" side="bottom">
      <div className="flex flex-col gap-4 px-6 pt-2 pb-6">
        <p className="type-body-m text-on-surface-variant">
          Agregala a tu pantalla de inicio y abrila como una app, a pantalla completa.
          {ios && !safari && ' Si no ves la opción, abrí Keepsy desde Safari.'}
        </p>
        {!ios && instalable && (
          <Button
            full
            icon="install_mobile"
            onClick={() => {
              void instalar().finally(cerrarYRecordar)
            }}
          >
            Instalar
          </Button>
        )}
        {(ios || !instalable) && (
        <ol className="flex flex-col gap-2">
          {ios ? (
            <>
              <Paso n={1}>
                Tocá el ícono Compartir
                <Icon name="ios_share" className="text-primary" />
                {safari ? 'en la barra de Safari.' : 'del navegador.'}
              </Paso>
              <Paso n={2}>
                Elegí <strong className="emphasized">Agregar a inicio</strong>
                <Icon name="add_box" className="text-primary" />
              </Paso>
              <Paso n={3}>
                Tocá <strong className="emphasized">Agregar</strong> y listo.
              </Paso>
            </>
          ) : (
            <>
              <Paso n={1}>
                Abrí el menú del navegador
                <Icon name="more_vert" className="text-primary" />
              </Paso>
              <Paso n={2}>
                Elegí <strong className="emphasized">Instalar app</strong> o <strong className="emphasized">Agregar a la pantalla de inicio</strong>.
              </Paso>
            </>
          )}
        </ol>
        )}
        <Button variant="tonal" full onClick={cerrarYRecordar}>
          {!ios && instalable ? 'Ahora no' : 'Entendido'}
        </Button>
      </div>
    </Sheet>
  )
}
