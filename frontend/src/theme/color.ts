/**
 * Esquema de color dinámico M3 Expressive (HCT) a partir del color semilla.
 * Se expone como variables CSS --md-sys-color-<rol> que consume Tailwind (ver index.css).
 */
import {
  DynamicScheme,
  Hct,
  MaterialDynamicColors,
  SchemeTonalSpot,
  TonalPalette,
  argbFromHex,
  hexFromArgb,
} from '@material/material-color-utilities'

/** Rojo vino de marca (más cerca del rojo que del violeta). */
export const SEED = '#A81E34'
/** Acento terciario: rosa empolvado (nada de amarillo/oliva, que es lo que da Tonal Spot por defecto). */
const TERCIARIO = '#B5788A'

/**
 * Oscuro más profundo y acento vino más fuerte que el generado por HCT (tono 80 = rosa pastel).
 * Se pisan solo estos roles; el resto sale del esquema.
 */
const OSCURO: Record<string, string> = {
  primary: '#DA3B52',
  'on-primary': '#FFFFFF',
  'primary-container': '#7D1527',
  'on-primary-container': '#FFDADC',
  surface: '#0A0709',
  background: '#0A0709',
  'surface-dim': '#0A0709',
  'surface-bright': '#241B1F',
  'surface-container-lowest': '#050304',
  'surface-container-low': '#100B0E',
  'surface-container': '#151013',
  'surface-container-high': '#1D1619',
  'surface-container-highest': '#271E22',
  'outline-variant': '#3A2C32',
  'inverse-primary': '#A81E34',
}

export type Tema = 'claro' | 'oscuro' | 'sistema'

function schemeCss(dark: boolean): string {
  const base = new SchemeTonalSpot(Hct.fromInt(argbFromHex(SEED)), dark, 0, '2025')
  const coral = Hct.fromInt(argbFromHex(TERCIARIO))
  const scheme = new DynamicScheme({
    sourceColorHct: base.sourceColorHct,
    variant: base.variant,
    contrastLevel: 0,
    isDark: dark,
    specVersion: '2025',
    primaryPalette: base.primaryPalette,
    secondaryPalette: base.secondaryPalette,
    // Corrido unos grados hacia el rosa para que no sea un segundo primario.
    tertiaryPalette: TonalPalette.fromHueAndChroma((coral.hue + 8) % 360, 36),
    neutralPalette: base.neutralPalette,
    neutralVariantPalette: base.neutralVariantPalette,
    errorPalette: base.errorPalette,
  })
  const mdc = new MaterialDynamicColors()
  const lines: string[] = []
  for (const color of mdc.allColors) {
    const name = color.name.replace(/_/g, '-')
    lines.push(`--md-sys-color-${name}: ${(dark && OSCURO[name]) || hexFromArgb(color.getArgb(scheme))};`)
  }
  return lines.join('\n')
}

let styleEl: HTMLStyleElement | null = null

/** Inyecta ambos esquemas una vez; el tema activo lo decide data-tema en <html>. */
export function instalarEsquema(): void {
  if (styleEl) return
  styleEl = document.createElement('style')
  styleEl.id = 'md-sys-color'
  const light = schemeCss(false)
  const dark = schemeCss(true)
  styleEl.textContent = `
:root, :root[data-tema="claro"] { ${light} color-scheme: light; }
:root[data-tema="oscuro"] { ${dark} color-scheme: dark; }
@media (prefers-color-scheme: dark) { :root:not([data-tema="claro"]) { ${dark} color-scheme: dark; } }
`
  document.head.appendChild(styleEl)
}

export function aplicarTema(tema: Tema): void {
  const root = document.documentElement
  if (tema === 'sistema') root.removeAttribute('data-tema')
  else root.setAttribute('data-tema', tema)
  sincronizarBarras()
}

/**
 * Barra de estado y de navegación del sistema (PWA instalada): mismo color que el fondo de la app.
 * El <meta theme-color> se actualiza con el valor real de --md-sys-color-surface del tema activo.
 */
export function sincronizarBarras(): void {
  const color = getComputedStyle(document.documentElement).getPropertyValue('--md-sys-color-surface').trim()
  if (!color) return
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => m.remove())
  const meta = document.createElement('meta')
  meta.name = 'theme-color'
  meta.content = color
  document.head.appendChild(meta)
}

export function vigilarEsquemaSistema(): void {
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', sincronizarBarras)
}
