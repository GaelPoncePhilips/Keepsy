/**
 * Paletas de color seleccionables. Todas parten del esquema M3 del rojo de marca y reemplazan fondos y
 * acentos con rampas HCT: cada paleta decide cuánto rojo lleva el fondo y dónde se concentra la saturación.
 * "Original" es el esquema Tonal Spot sin cambios.
 */
import {
  Hct,
  MaterialDynamicColors,
  SchemeTonalSpot,
  argbFromHex,
  hexFromArgb,
} from '@material/material-color-utilities'

/** Rojo de marca. Tonal Spot da superficies cálidas y tranquilas (Expressive viraba a marrón + cian). */
export const SEED = '#D12C23'

/** [tono HCT, croma, luminosidad] */
type Color = readonly [number, number, number]

interface Acentos {
  primary: Color
  onPrimary: Color
  primaryContainer: Color
  onPrimaryContainer: Color
  secondary: Color
  secondaryContainer: Color
  onSecondaryContainer: Color
  tertiary: Color
  tertiaryContainer: Color
  onTertiaryContainer: Color
}

interface Modo {
  /** Tinte de los fondos: tono HCT y croma (0 = gris puro). */
  fondo: readonly [number, number]
  /** Luminosidad de: surface, lowest, low, container, high, highest. */
  capas: readonly [number, number, number, number, number, number]
  acentos: Acentos
  /** Detalles de marca: íconos de navegación, mejores amigos y logo. */
  navIcono: Color
  amigos: Color
  logo: Color
}

interface Definicion {
  id: string
  nombre: string
  descripcion: string
  /** null = esquema original sin reemplazos. */
  modos: { oscuro: Modo; claro: Modo } | null
}

const ROJO = 28
const CORAL = 36
const CARMIN = 14
const AMBAR = 80

/** Capas claras comunes: casi blancas, sin virar a crema. */
const CAPAS_CLARAS = [98.5, 100, 96.5, 94.5, 92.5, 90] as const

function acentosOscuros(h: number, croma: number, tono: number, onTono = 100): Acentos {
  return {
    primary: [h, croma, tono],
    onPrimary: [h, onTono === 100 ? 0 : 40, onTono],
    primaryContainer: [h, croma * 0.8, 30],
    onPrimaryContainer: [h, 16, 93],
    secondary: [h, 24, 76],
    secondaryContainer: [h, 28, 22],
    onSecondaryContainer: [h, 20, 91],
    tertiary: [AMBAR, 62, 78],
    tertiaryContainer: [AMBAR, 44, 28],
    onTertiaryContainer: [AMBAR, 36, 92],
  }
}

function acentosClaros(h: number, croma: number, tono: number): Acentos {
  return {
    primary: [h, croma, tono],
    onPrimary: [h, 0, 100],
    primaryContainer: [h, 34, 89],
    onPrimaryContainer: [h, 60, 24],
    secondary: [h, 24, 40],
    secondaryContainer: [h, 18, 90],
    onSecondaryContainer: [h, 32, 20],
    tertiary: [AMBAR, 56, 42],
    tertiaryContainer: [AMBAR, 48, 88],
    onTertiaryContainer: [AMBAR, 40, 20],
  }
}

function claro(fondo: readonly [number, number], acentos: Acentos): Modo {
  return {
    fondo,
    capas: CAPAS_CLARAS,
    acentos,
    navIcono: [AMBAR, 70, 48],
    amigos: [acentos.primary[0], 62, 52],
    logo: acentos.primary,
  }
}

function oscuro(fondo: readonly [number, number], capas: Modo['capas'], acentos: Acentos): Modo {
  return {
    fondo,
    capas,
    acentos,
    navIcono: [AMBAR, 75, 82],
    amigos: [acentos.primary[0], 70, 64],
    logo: [acentos.primary[0], 85, 50],
  }
}

export const PALETAS = [
  {
    id: 'carbon',
    nombre: 'Carbón',
    descripcion: 'Negro apenas rojizo, detalles intensos',
    modos: {
      oscuro: oscuro([ROJO, 3], [4, 2, 7, 9.5, 13, 17], acentosOscuros(ROJO, 90, 52)),
      claro: claro([ROJO, 2], acentosClaros(ROJO, 90, 46)),
    },
  },
  {
    id: 'oled',
    nombre: 'Negro puro',
    descripcion: 'Fondo negro total y rojo encendido',
    modos: {
      oscuro: oscuro([ROJO, 0], [0, 0, 5, 7.5, 11, 15], acentosOscuros(ROJO, 100, 53)),
      claro: claro([ROJO, 0], acentosClaros(ROJO, 100, 48)),
    },
  },
  {
    id: 'grafito',
    nombre: 'Grafito',
    descripcion: 'Grises neutros, el rojo solo en acciones',
    modos: {
      oscuro: oscuro([260, 2], [9, 6, 12, 15, 19, 23], {
        ...acentosOscuros(ROJO, 84, 56),
        secondary: [260, 6, 76],
        secondaryContainer: [260, 5, 28],
        onSecondaryContainer: [260, 4, 93],
      }),
      claro: claro([260, 1.5], {
        ...acentosClaros(ROJO, 82, 47),
        secondary: [260, 8, 40],
        secondaryContainer: [260, 6, 89],
        onSecondaryContainer: [260, 8, 18],
      }),
    },
  },
  {
    id: 'coral',
    nombre: 'Coral',
    descripcion: 'Acento más claro y cálido, texto oscuro',
    modos: {
      oscuro: oscuro([CORAL, 3], [6, 3, 9, 12, 16, 20], acentosOscuros(CORAL, 75, 68, 10)),
      claro: claro([CORAL, 2.5], acentosClaros(CORAL, 75, 48)),
    },
  },
  {
    id: 'brasa',
    nombre: 'Brasa',
    descripcion: 'Rojo y ámbar sobre negro tostado',
    modos: {
      oscuro: oscuro([45, 3.5], [4.5, 2, 7.5, 10, 14, 18], {
        ...acentosOscuros(32, 92, 54),
        secondary: [AMBAR, 60, 80],
        secondaryContainer: [AMBAR, 42, 25],
        onSecondaryContainer: [AMBAR, 40, 91],
      }),
      claro: claro([60, 3], {
        ...acentosClaros(32, 90, 47),
        secondary: [AMBAR, 50, 42],
        secondaryContainer: [AMBAR, 44, 87],
        onSecondaryContainer: [AMBAR, 40, 20],
      }),
    },
  },
  {
    id: 'vino',
    nombre: 'Vino',
    descripcion: 'Fondo borravino profundo y carmín',
    modos: {
      oscuro: oscuro([CARMIN, 11], [6, 3, 9, 12, 16, 20], acentosOscuros(CARMIN, 80, 54)),
      claro: claro([CARMIN, 5], acentosClaros(CARMIN, 76, 42)),
    },
  },
  {
    id: 'tinta',
    nombre: 'Tinta',
    descripcion: 'Negro azulado que hace saltar el rojo',
    modos: {
      oscuro: oscuro([270, 6], [5, 2.5, 8, 11, 15, 19], {
        ...acentosOscuros(ROJO, 92, 54),
        secondary: [270, 16, 78],
        secondaryContainer: [270, 16, 24],
        onSecondaryContainer: [270, 10, 92],
        tertiary: [240, 40, 76],
        tertiaryContainer: [250, 32, 28],
        onTertiaryContainer: [250, 20, 92],
      }),
      claro: claro([270, 3], {
        ...acentosClaros(ROJO, 88, 46),
        secondary: [270, 20, 40],
        secondaryContainer: [270, 14, 90],
        onSecondaryContainer: [270, 24, 18],
      }),
    },
  },
  {
    id: 'bloque',
    nombre: 'Bloque',
    descripcion: 'Contenedores rojos plenos, máximo contraste',
    modos: {
      oscuro: oscuro([ROJO, 1.5], [3, 0, 7, 10, 15, 20], {
        ...acentosOscuros(ROJO, 100, 55),
        primaryContainer: [ROJO, 90, 44],
        onPrimaryContainer: [ROJO, 0, 100],
        secondaryContainer: [ROJO, 82, 40],
        onSecondaryContainer: [ROJO, 0, 100],
      }),
      claro: claro([ROJO, 1], {
        ...acentosClaros(ROJO, 100, 46),
        primaryContainer: [ROJO, 90, 48],
        onPrimaryContainer: [ROJO, 0, 100],
        secondaryContainer: [ROJO, 84, 44],
        onSecondaryContainer: [ROJO, 0, 100],
      }),
    },
  },
  { id: 'original', nombre: 'Original', descripcion: 'La paleta anterior, rosada y suave', modos: null },
] as const satisfies readonly Definicion[]

export type PaletaId = (typeof PALETAS)[number]['id']

export const PALETA_DEF: PaletaId = 'carbon'

export function esPaletaId(v: unknown): v is PaletaId {
  return PALETAS.some((p) => p.id === v)
}

const hex = ([h, c, t]: Color): string => hexFromArgb(Hct.from(h, c, t).toInt())

/** Variables CSS (nombre sin "--" → valor) de una paleta en un modo. */
export function variables(id: PaletaId, dark: boolean): Record<string, string> {
  const scheme = new SchemeTonalSpot(Hct.fromInt(argbFromHex(SEED)), dark, 0, '2025')
  const vars: Record<string, string> = {}
  for (const color of new MaterialDynamicColors().allColors) {
    vars[`md-sys-color-${color.name.replace(/_/g, '-')}`] = hexFromArgb(color.getArgb(scheme))
  }
  const modo = (PALETAS.find((p) => p.id === id) ?? PALETAS[0]).modos?.[dark ? 'oscuro' : 'claro']

  if (!modo) {
    vars['keepsy-amigos'] = '#e3746e'
    vars['keepsy-nav-icono'] = '#ecc457'
    vars['keepsy-logo'] = dark ? '#d12c23' : '#a72720'
    vars['keepsy-lamina'] = 'color-mix(in srgb, var(--md-sys-color-surface) 62%, black)'
    vars['keepsy-hueco'] = '#080810'
    return vars
  }

  const poner = (rol: string, c: Color) => {
    vars[`md-sys-color-${rol}`] = hex(c)
  }
  const [h, croma] = modo.fondo
  const [surface, lowest, low, container, high, highest] = modo.capas
  const capa = (t: number): Color => [h, croma, t]

  poner('surface', capa(surface))
  poner('background', capa(surface))
  poner('surface-dim', capa(dark ? surface : 87))
  poner('surface-bright', capa(dark ? highest + 5 : surface))
  poner('surface-container-lowest', capa(lowest))
  poner('surface-container-low', capa(low))
  poner('surface-container', capa(container))
  poner('surface-container-high', capa(high))
  poner('surface-container-highest', capa(highest))
  poner('surface-variant', capa(highest))
  poner('on-surface', capa(dark ? 93 : 10))
  poner('on-background', capa(dark ? 93 : 10))
  poner('on-surface-variant', capa(dark ? 74 : 34))
  poner('outline', capa(dark ? 52 : 50))
  poner('outline-variant', capa(dark ? 23 : 83))
  poner('inverse-surface', capa(dark ? 91 : 18))
  poner('inverse-on-surface', capa(dark ? 15 : 95))

  const a = modo.acentos
  poner('primary', a.primary)
  poner('surface-tint', a.primary)
  poner('on-primary', a.onPrimary)
  poner('primary-container', a.primaryContainer)
  poner('on-primary-container', a.onPrimaryContainer)
  poner('inverse-primary', [a.primary[0], a.primary[1], dark ? 44 : 74])
  poner('secondary', a.secondary)
  poner('on-secondary', [a.secondary[0], 10, dark ? 12 : 100])
  poner('secondary-container', a.secondaryContainer)
  poner('on-secondary-container', a.onSecondaryContainer)
  poner('tertiary', a.tertiary)
  poner('on-tertiary', [a.tertiary[0], 10, dark ? 12 : 100])
  poner('tertiary-container', a.tertiaryContainer)
  poner('on-tertiary-container', a.onTertiaryContainer)

  // Corazón de "me gusta" y globos de aviso usan error: igual de intensos que el acento.
  poner('error', [CARMIN, 82, dark ? 60 : 46])
  poner('on-error', [CARMIN, 0, 100])

  vars['keepsy-amigos'] = hex(modo.amigos)
  vars['keepsy-nav-icono'] = hex(modo.navIcono)
  vars['keepsy-logo'] = hex(modo.logo)
  // Lámina-blob (móvil) y hueco que la separa de la barra: dos luminosidades cercanas pero distinguibles.
  vars['keepsy-lamina'] = hex(capa(dark ? surface + 1 : 96))
  vars['keepsy-hueco'] = hex(capa(dark ? (surface < 2 ? 7 : 0) : 85))
  return vars
}
