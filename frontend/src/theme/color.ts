/**
 * Esquema de color M3 Expressive (HCT) según la paleta elegida (ver paletas.ts).
 * Se expone como variables CSS --md-sys-color-<rol> que consume Tailwind (ver index.css).
 */
import { PALETA_DEF, variables, type PaletaId } from './paletas'

export type Tema = 'claro' | 'oscuro' | 'sistema'

function schemeCss(paleta: PaletaId, dark: boolean): string {
  return Object.entries(variables(paleta, dark))
    .map(([nombre, valor]) => `--${nombre}: ${valor};`)
    .join('\n')
}

let styleEl: HTMLStyleElement | null = null

/** Inyecta (o reemplaza) los esquemas claro y oscuro; el tema activo lo decide data-tema en <html>. */
export function instalarEsquema(paleta: PaletaId = PALETA_DEF): void {
  if (!styleEl) {
    styleEl = document.createElement('style')
    styleEl.id = 'md-sys-color'
    document.head.appendChild(styleEl)
  }
  const light = schemeCss(paleta, false)
  const dark = schemeCss(paleta, true)
  styleEl.textContent = `
:root, :root[data-tema="claro"] { ${light} color-scheme: light; }
:root[data-tema="oscuro"] { ${dark} color-scheme: dark; }
@media (prefers-color-scheme: dark) { :root:not([data-tema="claro"]) { ${dark} color-scheme: dark; } }
`
}

export function aplicarPaleta(paleta: PaletaId): void {
  instalarEsquema(paleta)
  sincronizarBarras()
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
