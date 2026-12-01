// Editor de videos: proporción y encuadre, recorte de inicio/fin, volumen y música de fondo.
// Todo en el cliente: se reproduce el video sobre un canvas y se graba (MediaRecorder) con el audio mezclado,
// así que exportar dura lo mismo que el tramo elegido. Salida: WebM (o MP4 donde el navegador lo graba).
import { useEffect, useRef, useState } from 'react'
import { IconButton } from '../../components/ui/IconButton'
import { Button } from '../../components/ui/Button'
import { FilterChip } from '../../components/ui/Controls'
import { Icon } from '../../components/ui/Icon'
import { mensajeDeError } from '../../services/client'

type Ratio = '9:16' | '4:5' | '1:1'
const RATIOS: Record<Ratio, number> = { '9:16': 9 / 16, '4:5': 4 / 5, '1:1': 1 }
const ANCHO = 720

function mimeSoportado(): string {
  const c = ['video/mp4;codecs=avc1,mp4a.40.2', 'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm']
  return c.find((m) => typeof MediaRecorder !== 'undefined' && MediaRecorder.isTypeSupported(m)) ?? ''
}

export function VideoEditor({ src, onListo, onCancelar }: { src: string; onListo: (b: Blob) => void; onCancelar: () => void }) {
  const vid = useRef<HTMLVideoElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const musica = useRef<HTMLAudioElement>(null)
  const grabando = useRef(false)
  const [ratio, setRatio] = useState<Ratio>('9:16')
  const [zoom, setZoom] = useState(1)
  const [px, setPx] = useState(0.5)
  const [py, setPy] = useState(0.5)
  const [dur, setDur] = useState(0)
  const [ini, setIni] = useState(0)
  const [fin, setFin] = useState(0)
  const [volOrig, setVolOrig] = useState(1)
  const [volMusica, setVolMusica] = useState(0.8)
  const [urlMusica, setUrlMusica] = useState<string | null>(null)
  const [nombreMusica, setNombreMusica] = useState('')
  const [exportando, setExportando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const ajustes = useRef({ ratio, zoom, px, py, ini, fin })
  ajustes.current = { ratio, zoom, px, py, ini, fin }

  // Dibuja el recorte actual del video en el canvas (vista previa = resultado).
  useEffect(() => {
    let raf = 0
    const pintar = () => {
      const v = vid.current
      const c = canvas.current
      const a = ajustes.current
      if (v && c && v.videoWidth) {
        const r = RATIOS[a.ratio]
        c.width = ANCHO
        c.height = Math.round(ANCHO / r)
        const base = v.videoWidth / v.videoHeight > r ? { w: v.videoHeight * r, h: v.videoHeight } : { w: v.videoWidth, h: v.videoWidth / r }
        const w = base.w / a.zoom
        const h = base.h / a.zoom
        c.getContext('2d')?.drawImage(v, (v.videoWidth - w) * a.px, (v.videoHeight - h) * a.py, w, h, 0, 0, c.width, c.height)
        if (!grabando.current && !v.paused && v.currentTime >= a.fin) v.currentTime = a.ini // bucle del tramo elegido
      }
      raf = requestAnimationFrame(pintar)
    }
    raf = requestAnimationFrame(pintar)
    return () => cancelAnimationFrame(raf)
  }, [])

  useEffect(() => {
    if (vid.current) vid.current.volume = volOrig
    if (musica.current) musica.current.volume = volMusica
  }, [volOrig, volMusica, urlMusica])

  useEffect(() => () => { if (urlMusica) URL.revokeObjectURL(urlMusica) }, [urlMusica])

  const exportar = async () => {
    const v = vid.current
    const c = canvas.current
    if (!v || !c) return
    setExportando(true)
    setError(null)
    grabando.current = true
    const ctx = new AudioContext()
    try {
      const destino = ctx.createMediaStreamDestination()
      const nodo = (el: HTMLMediaElement, vol: number) => {
        const g = ctx.createGain()
        g.gain.value = vol
        ctx.createMediaElementSource(el).connect(g).connect(destino)
      }
      v.muted = false
      nodo(v, volOrig)
      const m = musica.current
      if (m && urlMusica) nodo(m, volMusica)
      const stream = new MediaStream([...c.captureStream(30).getVideoTracks(), ...destino.stream.getAudioTracks()])
      const mime = mimeSoportado()
      const rec = new MediaRecorder(stream, { ...(mime ? { mimeType: mime } : {}), videoBitsPerSecond: 3_500_000 })
      const trozos: Blob[] = []
      rec.ondataavailable = (e) => e.data.size && trozos.push(e.data)
      const terminado = new Promise<Blob>((ok) => {
        rec.onstop = () => ok(new Blob(trozos, { type: rec.mimeType || 'video/webm' }))
      })
      v.pause()
      v.currentTime = ini
      await new Promise<void>((ok) => { v.onseeked = () => ok() })
      v.onseeked = null
      if (m && urlMusica) { m.currentTime = 0; void m.play() }
      rec.start(250)
      await v.play()
      await new Promise<void>((ok) => {
        const t = window.setInterval(() => {
          if (v.currentTime >= fin || v.ended) { window.clearInterval(t); ok() }
        }, 50)
      })
      v.pause()
      m?.pause()
      rec.stop()
      onListo(await terminado)
    } catch (e) {
      setError(e instanceof DOMException && e.name === 'SecurityError' ? 'Este video no se puede editar (origen externo).' : mensajeDeError(e))
      grabando.current = false
      setExportando(false)
    } finally {
      void ctx.close()
    }
  }

  const seg = (n: number) => `${n.toFixed(1)} s`
  return (
    <div className="fixed inset-0 z-[70] flex flex-col overflow-x-hidden overflow-y-auto bg-surface" role="dialog" aria-label="Editar video">
      <video
        ref={vid}
        src={src}
        playsInline
        muted
        autoPlay
        className="hidden"
        onLoadedMetadata={(e) => {
          const d = e.currentTarget.duration
          setDur(d)
          setFin(d)
        }}
        onEnded={(e) => { if (!grabando.current) { e.currentTarget.currentTime = ajustes.current.ini; void e.currentTarget.play() } }}
      />
      {urlMusica && <audio ref={musica} src={urlMusica} className="hidden" />}
      <div className="sticky top-0 z-20 flex items-center gap-1 border-b border-outline-variant/60 bg-surface px-2 pt-[env(safe-area-inset-top)]">
        <IconButton icon="close" label="Cancelar" onClick={onCancelar} />
        <span className="type-title-m emphasized flex-1 text-center">Editar video</span>
        <span className="w-10" />
      </div>
      <div className="mx-auto flex w-full max-w-md flex-col gap-4 p-4">
        <div className="flex justify-center rounded-lg bg-black">
          <canvas ref={canvas} aria-label="Vista previa" className="max-h-[48svh] w-auto max-w-full" />
        </div>

        <section aria-label="Proporción" className="flex flex-wrap items-center gap-2">
          <span className="type-label-l">Proporción</span>
          {(Object.keys(RATIOS) as Ratio[]).map((r) => (
            <FilterChip key={r} label={r} selected={ratio === r} onClick={() => setRatio(r)} />
          ))}
        </section>

        <label className="type-label-l flex flex-col gap-1">
          Zoom
          <input type="range" min={1} max={3} step={0.05} value={zoom} onChange={(e) => setZoom(+e.target.value)} />
        </label>
        {zoom > 1 && (
          <div className="grid grid-cols-2 gap-3">
            <label className="type-label-m flex flex-col gap-1">Horizontal<input type="range" min={0} max={1} step={0.01} value={px} onChange={(e) => setPx(+e.target.value)} /></label>
            <label className="type-label-m flex flex-col gap-1">Vertical<input type="range" min={0} max={1} step={0.01} value={py} onChange={(e) => setPy(+e.target.value)} /></label>
          </div>
        )}

        <section aria-label="Recorte" className="flex flex-col gap-1">
          <span className="type-label-l">Recortar: {seg(ini)} → {seg(fin)} ({seg(Math.max(0, fin - ini))})</span>
          <input type="range" aria-label="Inicio" min={0} max={dur || 1} step={0.1} value={ini} onChange={(e) => { const n = Math.min(+e.target.value, fin - 0.5); setIni(n); if (vid.current) vid.current.currentTime = n }} />
          <input type="range" aria-label="Fin" min={0} max={dur || 1} step={0.1} value={fin} onChange={(e) => setFin(Math.max(+e.target.value, ini + 0.5))} />
        </section>

        <section aria-label="Audio" className="flex flex-col gap-2">
          <label className="type-label-l flex flex-col gap-1">
            Volumen del video
            <input type="range" min={0} max={1} step={0.05} value={volOrig} onChange={(e) => setVolOrig(+e.target.value)} />
          </label>
          <div className="flex items-center gap-2">
            <label className="state type-label-l flex h-10 cursor-pointer items-center gap-2 rounded-full border border-outline-variant px-4">
              <Icon name="music_note" size={20} />
              {nombreMusica || 'Agregar música'}
              <input
                type="file"
                accept="audio/*"
                hidden
                onChange={(e) => {
                  const f = e.target.files?.[0]
                  e.target.value = ''
                  if (!f) return
                  setUrlMusica(URL.createObjectURL(f))
                  setNombreMusica(f.name.slice(0, 24))
                }}
              />
            </label>
            {urlMusica && (
              <button type="button" aria-label="Quitar música" className="state grid size-10 place-items-center rounded-full" onClick={() => { setUrlMusica(null); setNombreMusica('') }}>
                <Icon name="close" size={20} />
              </button>
            )}
          </div>
          {urlMusica && (
            <label className="type-label-m flex flex-col gap-1">
              Volumen de la música
              <input type="range" min={0} max={1} step={0.05} value={volMusica} onChange={(e) => setVolMusica(+e.target.value)} />
            </label>
          )}
        </section>

        {error && (
          <p role="alert" className="flex items-center gap-2 type-body-m text-error">
            <Icon name="error" size={20} /> {error}
          </p>
        )}
        <div className="grid grid-cols-[auto_1fr] gap-2 pt-2">
          <Button variant="outlined" onClick={onCancelar} disabled={exportando}>
            Cancelar
          </Button>
          <Button full icon="check" disabled={!dur || exportando} onClick={() => void exportar()}>
            {exportando ? `Procesando… (${seg(fin - ini)})` : 'Listo'}
          </Button>
        </div>
      </div>
    </div>
  )
}
