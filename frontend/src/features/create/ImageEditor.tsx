// Editor de imágenes de Keepsy: recorte/rotación, ajustes, filtros, texto y stickers.
// Todo se resuelve en el cliente: al terminar se exporta un canvas a JPEG (data URL),
// que se manda como `url_imagen` sin cambiar el contrato del backend.
import { useEffect, useRef, useState, type PointerEvent as RPointerEvent } from 'react'
import { Button } from '../../components/ui/Button'
import { FilterChip, Tabs } from '../../components/ui/Controls'
import { Icon } from '../../components/ui/Icon'
import { IconButton } from '../../components/ui/IconButton'

export type Proporcion = '1:1' | '4:5' | '9:16'
const RATIO: Record<Proporcion, number> = { '1:1': 1, '4:5': 4 / 5, '9:16': 9 / 16 }

interface Ajustes {
  brillo: number // -100..100
  contraste: number
  saturacion: number
  calidez: number
}
interface Capa {
  id: number
  tipo: 'texto' | 'sticker'
  contenido: string
  color: string
  fondo: boolean
  x: number // 0..1 relativo al marco
  y: number
  escala: number
  rot: number // grados
}
interface Estado {
  proporcion: Proporcion
  zoom: number // 1..4
  panX: number // fracción del ancho del marco
  panY: number
  giro: number // 0, 90, 180, 270
  enderezar: number // -45..45
  espejo: boolean
  ajustes: Ajustes
  filtro: string
  capas: Capa[]
}

const AJUSTES_CERO: Ajustes = { brillo: 0, contraste: 0, saturacion: 0, calidez: 0 }

const FILTROS: { id: string; nombre: string; css: string }[] = [
  { id: 'ninguno', nombre: 'Original', css: '' },
  { id: 'vivido', nombre: 'Vívido', css: 'saturate(1.4) contrast(1.1)' },
  { id: 'calido', nombre: 'Cálido', css: 'sepia(0.3) saturate(1.2) hue-rotate(-8deg)' },
  { id: 'frio', nombre: 'Frío', css: 'saturate(0.9) hue-rotate(12deg) brightness(1.05)' },
  { id: 'retro', nombre: 'Retro', css: 'sepia(0.5) contrast(0.9) brightness(1.05)' },
  { id: 'bn', nombre: 'B y N', css: 'grayscale(1) contrast(1.1)' },
  { id: 'drama', nombre: 'Drama', css: 'contrast(1.35) saturate(0.8) brightness(0.95)' },
  { id: 'suave', nombre: 'Suave', css: 'contrast(0.85) brightness(1.1) saturate(0.9)' },
]

const AJUSTES_INFO: { id: keyof Ajustes; nombre: string; ayuda: string; icono: string }[] = [
  { id: 'brillo', nombre: 'Brillo', ayuda: 'Más clara o más oscura', icono: 'light_mode' },
  { id: 'contraste', nombre: 'Contraste', ayuda: 'Diferencia entre luces y sombras', icono: 'contrast' },
  { id: 'saturacion', nombre: 'Saturación', ayuda: 'Intensidad de los colores', icono: 'palette' },
  { id: 'calidez', nombre: 'Calidez', ayuda: 'Tonos más naranjas o más azules', icono: 'thermostat' },
]

const STICKERS = ['😀', '😍', '😂', '🥳', '😎', '🔥', '❤️', '✨', '🎉', '👍', '🌈', '☀️', '🌸', '🍕', '🐶', '⭐', '💯', '📍']
const COLORES = ['#ffffff', '#000000', '#e53935', '#fdd835', '#43a047', '#1e88e5', '#8e24aa']

/** Filtro CSS combinado (ajustes + filtro predefinido). Sirve para la vista previa y para el canvas. */
function filtroCss(a: Ajustes, filtro: string): string {
  const base = FILTROS.find((f) => f.id === filtro)?.css ?? ''
  const partes = [
    `brightness(${1 + a.brillo / 200})`,
    `contrast(${1 + a.contraste / 150})`,
    `saturate(${1 + a.saturacion / 100})`,
  ]
  if (a.calidez > 0) partes.push(`sepia(${a.calidez / 250})`)
  if (a.calidez < 0) partes.push(`hue-rotate(${a.calidez / 5}deg)`)
  return `${partes.join(' ')} ${base}`.trim()
}

function estadoInicial(p: Proporcion): Estado {
  return { proporcion: p, zoom: 1, panX: 0, panY: 0, giro: 0, enderezar: 0, espejo: false, ajustes: AJUSTES_CERO, filtro: 'ninguno', capas: [] }
}

/** Escala "cover" de la imagen dentro de un marco de W×H, considerando rotación. */
function escalaCover(iw: number, ih: number, W: number, H: number, rotDeg: number): number {
  const r = (rotDeg * Math.PI) / 180
  const c = Math.abs(Math.cos(r))
  const s = Math.abs(Math.sin(r))
  // caja del marco rotado al sistema de la imagen
  const bw = W * c + H * s
  const bh = W * s + H * c
  return Math.max(bw / iw, bh / ih)
}

function cargarImagen(src: string): Promise<HTMLImageElement> {
  return new Promise((ok, mal) => {
    const img = new Image()
    if (!src.startsWith('blob:') && !src.startsWith('data:')) img.crossOrigin = 'anonymous'
    img.onload = () => ok(img)
    img.onerror = () => mal(new Error('No se pudo cargar la imagen'))
    img.src = src
  })
}

function dibujarCapa(ctx: CanvasRenderingContext2D, c: Capa, W: number, H: number) {
  ctx.save()
  ctx.translate(c.x * W, c.y * H)
  ctx.rotate((c.rot * Math.PI) / 180)
  ctx.scale(c.escala, c.escala)
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  if (c.tipo === 'sticker') {
    ctx.font = `${W * 0.14}px system-ui, "Apple Color Emoji", "Segoe UI Emoji", sans-serif`
    ctx.fillText(c.contenido, 0, 0)
  } else {
    const fs = W * 0.065
    ctx.font = `700 ${fs}px system-ui, sans-serif`
    const lineas = c.contenido.split('\n')
    const lh = fs * 1.2
    const ancho = Math.max(...lineas.map((l) => ctx.measureText(l).width))
    const alto = lh * lineas.length
    if (c.fondo) {
      ctx.fillStyle = c.color === '#ffffff' ? 'rgba(0,0,0,0.6)' : 'rgba(255,255,255,0.85)'
      const pad = fs * 0.35
      ctx.beginPath()
      ctx.roundRect(-ancho / 2 - pad, -alto / 2 - pad, ancho + pad * 2, alto + pad * 2, fs * 0.3)
      ctx.fill()
    } else {
      ctx.shadowColor = 'rgba(0,0,0,0.5)'
      ctx.shadowBlur = fs * 0.15
    }
    ctx.fillStyle = c.color
    lineas.forEach((l, i) => ctx.fillText(l, 0, -alto / 2 + lh * (i + 0.5)))
  }
  ctx.restore()
}

/** Exporta el estado a un JPEG. Si la imagen no permite leer píxeles (CORS), devuelve null. */
async function exportar(src: string, e: Estado): Promise<string | null> {
  const img = await cargarImagen(src)
  const W = 1080
  const H = Math.round(W / RATIO[e.proporcion])
  const canvas = document.createElement('canvas')
  canvas.width = W
  canvas.height = H
  const ctx = canvas.getContext('2d')
  if (!ctx) return null
  ctx.fillStyle = '#000'
  ctx.fillRect(0, 0, W, H)
  const rot = e.giro + e.enderezar
  const s = escalaCover(img.naturalWidth, img.naturalHeight, W, H, rot) * e.zoom
  ctx.save()
  ctx.filter = filtroCss(e.ajustes, e.filtro)
  ctx.translate(W / 2 + e.panX * W, H / 2 + e.panY * W)
  ctx.rotate((rot * Math.PI) / 180)
  ctx.scale(e.espejo ? -s : s, s)
  ctx.drawImage(img, -img.naturalWidth / 2, -img.naturalHeight / 2)
  ctx.restore()
  ctx.filter = 'none'
  e.capas.forEach((c) => dibujarCapa(ctx, c, W, H))
  try {
    return canvas.toDataURL('image/jpeg', 0.88)
  } catch {
    return null
  }
}

type Herramienta = 'recorte' | 'ajustes' | 'filtros' | 'texto' | 'stickers'

/**
 * Editor por pasos para fotos. `proporciones` limita las opciones de recorte
 * (las stories usan solo 9:16). `onListo` recibe la imagen final como data URL.
 */
export function ImageEditor({
  src,
  proporciones = ['1:1', '4:5', '9:16'],
  onListo,
  onCancelar,
}: {
  src: string
  proporciones?: Proporcion[]
  onListo: (url: string) => void
  onCancelar: () => void
}) {
  const [e, setE] = useState<Estado>(() => estadoInicial(proporciones[0]))
  const [hist, setHist] = useState<{ pasado: Estado[]; futuro: Estado[] }>({ pasado: [], futuro: [] })
  const ultimo = useRef<Estado>(e)
  const [tool, setTool] = useState<Herramienta>('recorte')
  const [sel, setSel] = useState<number | null>(null)
  const [nat, setNat] = useState<{ w: number; h: number } | null>(null)
  const [exportando, setExportando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const marcoRef = useRef<HTMLDivElement>(null)
  const [marcoW, setMarcoW] = useState(300)
  const [textoNuevo, setTextoNuevo] = useState('')
  const [colorTexto, setColorTexto] = useState(COLORES[0])
  const [fondoTexto, setFondoTexto] = useState(false)

  // Historial: guarda un punto cuando el estado se "asienta" (350 ms sin cambios).
  useEffect(() => {
    if (e === ultimo.current) return
    const t = window.setTimeout(() => {
      const prev = ultimo.current
      ultimo.current = e
      setHist((h) => ({ pasado: [...h.pasado.slice(-40), prev], futuro: [] }))
    }, 350)
    return () => window.clearTimeout(t)
  }, [e])

  const deshacer = () => {
    const prev = hist.pasado.at(-1)
    if (!prev) return
    setHist((h) => ({ pasado: h.pasado.slice(0, -1), futuro: [ultimo.current, ...h.futuro] }))
    ultimo.current = prev
    setE(prev)
  }
  const rehacer = () => {
    const sig = hist.futuro[0]
    if (!sig) return
    setHist((h) => ({ pasado: [...h.pasado, ultimo.current], futuro: h.futuro.slice(1) }))
    ultimo.current = sig
    setE(sig)
  }
  const restablecer = () => {
    setSel(null)
    setE(estadoInicial(proporciones[0]))
  }

  useEffect(() => {
    const onKey = (ev: KeyboardEvent) => {
      const t = ev.target as HTMLElement | null
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return
      if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'z') {
        ev.preventDefault()
        if (ev.shiftKey) rehacer()
        else deshacer()
      } else if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'y') {
        ev.preventDefault()
        rehacer()
      } else if ((ev.key === 'Delete' || ev.key === 'Backspace') && sel != null) {
        quitarCapa(sel)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  })

  useEffect(() => {
    let vivo = true
    cargarImagen(src)
      .then((img) => vivo && setNat({ w: img.naturalWidth, h: img.naturalHeight }))
      .catch(() => vivo && setError('No se pudo abrir la imagen. Probá con otra.'))
    return () => {
      vivo = false
    }
  }, [src])

  useEffect(() => {
    const el = marcoRef.current
    if (!el) return
    const ro = new ResizeObserver(() => setMarcoW(el.clientWidth))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

  const set = (p: Partial<Estado>) => setE((x) => ({ ...x, ...p }))
  const setCapa = (id: number, p: Partial<Capa>) => setE((x) => ({ ...x, capas: x.capas.map((c) => (c.id === id ? { ...c, ...p } : c)) }))
  const quitarCapa = (id: number) => {
    setSel(null)
    setE((x) => ({ ...x, capas: x.capas.filter((c) => c.id !== id) }))
  }
  const agregarCapa = (c: Omit<Capa, 'id' | 'x' | 'y' | 'escala' | 'rot'>) => {
    const id = Date.now()
    setE((x) => ({ ...x, capas: [...x.capas, { ...c, id, x: 0.5, y: 0.5, escala: 1, rot: 0 }] }))
    setSel(id)
  }

  // ---------- Gestos: 1 dedo arrastra, 2 dedos escalan/rotan (imagen o capa seleccionada)
  const punteros = useRef(new Map<number, { x: number; y: number }>())
  const gesto = useRef<{ objetivo: 'imagen' | number; inicio: Estado; d0: number; a0: number; cx: number; cy: number } | null>(null)

  const iniciarGesto = (ev: RPointerEvent, objetivo: 'imagen' | number) => {
    ev.stopPropagation()
    ;(ev.currentTarget as HTMLElement).setPointerCapture(ev.pointerId)
    punteros.current.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
    if (objetivo !== 'imagen') setSel(objetivo)
    else setSel(null)
    reiniciarBase(objetivo)
  }
  const reiniciarBase = (objetivo: 'imagen' | number) => {
    const ps = [...punteros.current.values()]
    const cx = ps.reduce((s, p) => s + p.x, 0) / ps.length
    const cy = ps.reduce((s, p) => s + p.y, 0) / ps.length
    const d0 = ps.length > 1 ? Math.hypot(ps[0].x - ps[1].x, ps[0].y - ps[1].y) : 0
    const a0 = ps.length > 1 ? Math.atan2(ps[1].y - ps[0].y, ps[1].x - ps[0].x) : 0
    setE((x) => {
      gesto.current = { objetivo, inicio: x, d0, a0, cx, cy }
      return x
    })
  }
  const moverGesto = (ev: RPointerEvent) => {
    if (!punteros.current.has(ev.pointerId) || !gesto.current) return
    punteros.current.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
    const g = gesto.current
    const ps = [...punteros.current.values()]
    const cx = ps.reduce((s, p) => s + p.x, 0) / ps.length
    const cy = ps.reduce((s, p) => s + p.y, 0) / ps.length
    const W = marcoW
    const H = W / RATIO[g.inicio.proporcion]
    const dx = (cx - g.cx) / W
    const dy = (cy - g.cy) / W
    let f = 1
    let da = 0
    if (ps.length > 1 && g.d0 > 0) {
      f = Math.hypot(ps[0].x - ps[1].x, ps[0].y - ps[1].y) / g.d0
      da = ((Math.atan2(ps[1].y - ps[0].y, ps[1].x - ps[0].x) - g.a0) * 180) / Math.PI
    }
    if (g.objetivo === 'imagen') {
      if (tool !== 'recorte') return
      set({
        panX: g.inicio.panX + dx,
        panY: g.inicio.panY + dy,
        zoom: Math.min(4, Math.max(1, g.inicio.zoom * f)),
      })
    } else {
      const c0 = g.inicio.capas.find((c) => c.id === g.objetivo)
      if (!c0) return
      setCapa(c0.id, {
        x: Math.min(1, Math.max(0, c0.x + dx)),
        y: Math.min(1, Math.max(0, c0.y + (dy * W) / H)),
        escala: Math.min(5, Math.max(0.3, c0.escala * f)),
        rot: c0.rot + da,
      })
    }
  }
  const finGesto = (ev: RPointerEvent) => {
    punteros.current.delete(ev.pointerId)
    if (punteros.current.size > 0 && gesto.current) reiniciarBase(gesto.current.objetivo)
    else gesto.current = null
  }

  const listo = async () => {
    setExportando(true)
    try {
      const url = await exportar(src, e)
      if (!url) {
        setError('Esta imagen no se puede editar (está protegida por su sitio de origen). Se usará sin cambios.')
        onListo(src)
        return
      }
      onListo(url)
    } catch {
      setError('No se pudo guardar la edición. Probá de nuevo.')
    } finally {
      setExportando(false)
    }
  }

  // ---------- Vista previa
  const ratio = RATIO[e.proporcion]
  const W = marcoW
  const H = W / ratio
  const rot = e.giro + e.enderezar
  const sCover = nat ? escalaCover(nat.w, nat.h, W, H, rot) * e.zoom : 1
  const capaSel = e.capas.find((c) => c.id === sel) ?? null

  return (
    <>
    {/* Barra superior fija: salir siempre a mano, también bajo la muesca del iPhone */}
    <div className="sticky top-0 z-20 flex items-center gap-1 border-b border-outline-variant/60 bg-surface px-2 pt-[env(safe-area-inset-top)]">
      <IconButton icon="close" label="Cancelar" onClick={onCancelar} />
      <span className="type-title-m emphasized flex-1 text-center">Editar foto</span>
      <span className="w-10" />
    </div>
    <div className="mx-auto grid w-full max-w-[1000px] grid-cols-[minmax(0,1fr)] gap-4 p-4 lg:grid-cols-[minmax(0,1fr)_360px] lg:gap-8">
      <div className="flex min-w-0 flex-col items-center gap-3">
        <div className="flex w-full items-center justify-between gap-2">
          <div className="flex gap-1">
            <IconButton icon="undo" label="Deshacer (Ctrl+Z)" disabled={!hist.pasado.length} onClick={deshacer} />
            <IconButton icon="redo" label="Rehacer (Ctrl+Y)" disabled={!hist.futuro.length} onClick={rehacer} />
          </div>
          <Button size="sm" variant="text" icon="restart_alt" onClick={restablecer}>
            Restablecer
          </Button>
        </div>

        <div
          ref={marcoRef}
          className="relative w-full touch-none select-none overflow-hidden rounded-lg bg-black"
          style={{ aspectRatio: String(ratio), maxWidth: ratio < 1 ? `calc(70dvh * ${ratio})` : undefined }}
          onPointerDown={(ev) => iniciarGesto(ev, 'imagen')}
          onPointerMove={moverGesto}
          onPointerUp={finGesto}
          onPointerCancel={finGesto}
          role="img"
          aria-label="Vista previa de la edición"
        >
          {nat && (
            <img decoding="async"
              src={src}
              alt=""
              draggable={false}
              className="pointer-events-none absolute top-1/2 left-1/2 max-w-none"
              style={{
                width: nat.w,
                height: nat.h,
                filter: filtroCss(e.ajustes, e.filtro),
                transform: `translate(-50%, -50%) translate(${e.panX * W}px, ${e.panY * W}px) rotate(${rot}deg) scale(${e.espejo ? -sCover : sCover}, ${sCover})`,
              }}
            />
          )}
          {tool === 'recorte' && (
            <div className="pointer-events-none absolute inset-0 grid grid-cols-3 grid-rows-3" aria-hidden>
              {Array.from({ length: 9 }, (_, i) => (
                <div key={i} className="border border-white/25" />
              ))}
            </div>
          )}
          {e.capas.map((c) => (
            <div
              key={c.id}
              className={`absolute cursor-move whitespace-pre text-center ${sel === c.id ? 'outline-2 outline-dashed outline-white' : ''}`}
              style={{
                left: `${c.x * 100}%`,
                top: `${c.y * 100}%`,
                transform: `translate(-50%, -50%) rotate(${c.rot}deg) scale(${c.escala})`,
                fontSize: c.tipo === 'sticker' ? W * 0.14 : W * 0.065,
                lineHeight: 1.2,
                fontWeight: 700,
                color: c.color,
                padding: c.tipo === 'texto' && c.fondo ? W * 0.065 * 0.35 : 2,
                borderRadius: W * 0.02,
                background: c.tipo === 'texto' && c.fondo ? (c.color === '#ffffff' ? 'rgba(0,0,0,0.6)' : 'rgba(255,255,255,0.85)') : undefined,
                textShadow: c.tipo === 'texto' && !c.fondo ? '0 0 6px rgba(0,0,0,0.5)' : undefined,
              }}
              tabIndex={0}
              role="button"
              aria-label={`${c.tipo === 'texto' ? 'Texto' : 'Sticker'}: ${c.contenido}. Arrastrá para mover.`}
              onFocus={() => setSel(c.id)}
              onKeyDown={(ev) => {
                const paso = 0.02
                const mov: Record<string, [number, number]> = { ArrowLeft: [-paso, 0], ArrowRight: [paso, 0], ArrowUp: [0, -paso], ArrowDown: [0, paso] }
                const m = mov[ev.key]
                if (m) {
                  ev.preventDefault()
                  setCapa(c.id, { x: Math.min(1, Math.max(0, c.x + m[0])), y: Math.min(1, Math.max(0, c.y + m[1])) })
                }
              }}
              onPointerDown={(ev) => iniciarGesto(ev, c.id)}
              onPointerMove={moverGesto}
              onPointerUp={finGesto}
              onPointerCancel={finGesto}
            >
              {c.contenido}
            </div>
          ))}
          {!nat && !error && <div className="absolute inset-0 grid place-items-center text-white/70 type-body-m">Cargando imagen…</div>}
        </div>

        <p className="type-body-s text-center text-on-surface-variant">
          {tool === 'recorte'
            ? 'Arrastrá la foto para encuadrarla. Con dos dedos podés acercar.'
            : e.capas.length
              ? 'Tocá un texto o sticker para moverlo. Con dos dedos lo agrandás o girás.'
              : 'Los cambios se ven al instante. Podés deshacer cuando quieras.'}
        </p>

        {capaSel && (
          <div className="flex flex-wrap items-center justify-center gap-1 rounded-full bg-surface-container-high px-2 py-1" role="toolbar" aria-label="Elemento seleccionado">
            <IconButton icon="remove" label="Achicar" onClick={() => setCapa(capaSel.id, { escala: Math.max(0.3, capaSel.escala / 1.15) })} />
            <IconButton icon="add" label="Agrandar" onClick={() => setCapa(capaSel.id, { escala: Math.min(5, capaSel.escala * 1.15) })} />
            <IconButton icon="rotate_left" label="Girar a la izquierda" onClick={() => setCapa(capaSel.id, { rot: capaSel.rot - 15 })} />
            <IconButton icon="rotate_right" label="Girar a la derecha" onClick={() => setCapa(capaSel.id, { rot: capaSel.rot + 15 })} />
            <IconButton icon="delete" label="Quitar" onClick={() => quitarCapa(capaSel.id)} />
          </div>
        )}
      </div>

      <div className="flex min-w-0 flex-col gap-4">
        <Tabs
          iconOnlyMobile
          value={tool}
          onChange={(id) => setTool(id as Herramienta)}
          items={[
            { id: 'recorte', label: 'Recortar', icon: 'crop_rotate' },
            { id: 'ajustes', label: 'Ajustes', icon: 'tune' },
            { id: 'filtros', label: 'Filtros', icon: 'filter_vintage' },
            { id: 'texto', label: 'Texto', icon: 'title' },
            { id: 'stickers', label: 'Stickers', icon: 'add_reaction' },
          ]}
        />

        {tool === 'recorte' && (
          <section className="space-y-4" aria-label="Recortar y rotar">
            {proporciones.length > 1 && (
              <div>
                <p className="mb-2 type-label-l">Proporción</p>
                <div className="flex flex-wrap gap-2">
                  {proporciones.map((p) => (
                    <FilterChip
                      key={p}
                      label={p === '1:1' ? '1:1 Cuadrada' : p === '4:5' ? '4:5 Vertical' : '9:16 Pantalla'}
                      selected={e.proporcion === p}
                      onClick={() => set({ proporcion: p, panX: 0, panY: 0 })}
                    />
                  ))}
                </div>
              </div>
            )}
            <Deslizador etiqueta="Zoom" ayuda="Acercá para recortar" min={100} max={400} valor={Math.round(e.zoom * 100)} sufijo="%" onChange={(v) => set({ zoom: v / 100 })} />
            <Deslizador etiqueta="Enderezar" ayuda="Corregí una foto torcida" min={-45} max={45} valor={e.enderezar} sufijo="°" onChange={(v) => set({ enderezar: v })} />
            <div className="flex flex-wrap gap-2">
              <Button variant="tonal" size="sm" icon="rotate_90_degrees_ccw" onClick={() => set({ giro: (e.giro + 270) % 360 })}>
                Girar
              </Button>
              <Button variant="tonal" size="sm" icon="flip" onClick={() => set({ espejo: !e.espejo })}>
                Espejo
              </Button>
              <Button variant="text" size="sm" icon="center_focus_strong" onClick={() => set({ panX: 0, panY: 0, zoom: 1 })}>
                Centrar
              </Button>
            </div>
          </section>
        )}

        {tool === 'ajustes' && (
          <section className="space-y-4" aria-label="Ajustes de color">
            {AJUSTES_INFO.map((a) => (
              <Deslizador
                key={a.id}
                etiqueta={a.nombre}
                ayuda={a.ayuda}
                icono={a.icono}
                min={-100}
                max={100}
                valor={e.ajustes[a.id]}
                onChange={(v) => set({ ajustes: { ...e.ajustes, [a.id]: v } })}
              />
            ))}
            <Button variant="text" size="sm" icon="restart_alt" onClick={() => set({ ajustes: AJUSTES_CERO })}>
              Quitar ajustes
            </Button>
          </section>
        )}

        {tool === 'filtros' && (
          <section aria-label="Filtros">
            <p className="mb-2 type-body-s text-on-surface-variant">Tocá un filtro para probarlo.</p>
            <div className="grid grid-cols-4 gap-2">
              {FILTROS.map((f) => (
                <button
                  key={f.id}
                  type="button"
                  aria-pressed={e.filtro === f.id}
                  onClick={() => set({ filtro: f.id })}
                  className={`state flex flex-col items-center gap-1 rounded-md p-1 ${e.filtro === f.id ? 'bg-secondary-container text-on-secondary-container' : ''}`}
                >
                  <img decoding="async" src={src} alt="" className="aspect-square w-full rounded-sm object-cover" style={{ filter: f.css || undefined }} />
                  <span className="type-label-m">{f.nombre}</span>
                </button>
              ))}
            </div>
          </section>
        )}

        {tool === 'texto' && (
          <section className="space-y-3" aria-label="Agregar texto">
            <label className="block">
              <span className="mb-1 block type-label-l">Tu texto</span>
              <textarea
                value={textoNuevo}
                onChange={(ev) => setTextoNuevo(ev.target.value)}
                maxLength={120}
                rows={2}
                placeholder="Escribí algo…"
                className="w-full resize-none rounded-sm border border-outline bg-transparent p-3 type-body-l focus:border-primary focus:outline-none"
              />
            </label>
            <div>
              <span className="mb-1 block type-label-l">Color</span>
              <div className="flex flex-wrap gap-2" role="radiogroup" aria-label="Color del texto">
                {COLORES.map((c) => (
                  <button
                    key={c}
                    type="button"
                    role="radio"
                    aria-checked={colorTexto === c}
                    aria-label={`Color ${c}`}
                    onClick={() => {
                      setColorTexto(c)
                      if (capaSel?.tipo === 'texto') setCapa(capaSel.id, { color: c })
                    }}
                    className={`size-9 rounded-full border-2 ${colorTexto === c ? 'border-primary ring-2 ring-primary' : 'border-outline-variant'}`}
                    style={{ background: c }}
                  />
                ))}
              </div>
            </div>
            <FilterChip
              label="Con fondo"
              selected={fondoTexto}
              onClick={() => {
                setFondoTexto(!fondoTexto)
                if (capaSel?.tipo === 'texto') setCapa(capaSel.id, { fondo: !fondoTexto })
              }}
            />
            <Button
              icon="add"
              full
              disabled={!textoNuevo.trim()}
              onClick={() => {
                agregarCapa({ tipo: 'texto', contenido: textoNuevo.trim(), color: colorTexto, fondo: fondoTexto })
                setTextoNuevo('')
              }}
            >
              Agregar texto
            </Button>
          </section>
        )}

        {tool === 'stickers' && (
          <section aria-label="Stickers">
            <p className="mb-2 type-body-s text-on-surface-variant">Tocá uno para agregarlo. Después podés moverlo y agrandarlo.</p>
            <div className="grid grid-cols-6 gap-1">
              {STICKERS.map((s) => (
                <button
                  key={s}
                  type="button"
                  aria-label={`Agregar sticker ${s}`}
                  className="state grid aspect-square place-items-center rounded-md text-3xl"
                  onClick={() => agregarCapa({ tipo: 'sticker', contenido: s, color: '#000', fondo: false })}
                >
                  {s}
                </button>
              ))}
            </div>
          </section>
        )}

        {error && (
          <p role="alert" className="flex items-center gap-2 type-body-m text-error">
            <Icon name="error" size={20} /> {error}
          </p>
        )}

        <div className="mt-auto flex gap-2 pt-2">
          <Button variant="outlined" onClick={onCancelar}>
            Cambiar foto
          </Button>
          <div className="min-w-0 flex-1">
            <Button full icon="arrow_forward" disabled={!nat || exportando} onClick={() => void listo()}>
              {exportando ? 'Guardando…' : 'Siguiente'}
            </Button>
          </div>
        </div>
      </div>
    </div>
    </>
  )
}

function Deslizador({
  etiqueta,
  ayuda,
  icono,
  min,
  max,
  valor,
  sufijo = '',
  onChange,
}: {
  etiqueta: string
  ayuda?: string
  icono?: string
  min: number
  max: number
  valor: number
  sufijo?: string
  onChange: (v: number) => void
}) {
  const centro = min < 0 ? 0 : min
  return (
    <label className="block">
      <span className="flex items-center gap-2">
        {icono && <Icon name={icono} size={20} className="text-on-surface-variant" />}
        <span className="type-label-l">{etiqueta}</span>
        <span className="ml-auto tabular-nums type-label-m text-on-surface-variant">
          {valor > 0 && min < 0 ? '+' : ''}
          {valor}
          {sufijo}
        </span>
      </span>
      {ayuda && <span className="block type-body-s text-on-surface-variant">{ayuda}</span>}
      <input
        type="range"
        min={min}
        max={max}
        value={valor}
        onChange={(ev) => onChange(Number(ev.target.value))}
        onDoubleClick={() => onChange(centro)}
        className="mt-2 h-8 w-full cursor-pointer accent-[var(--color-primary)]"
        title="Doble clic para volver al centro"
      />
    </label>
  )
}
