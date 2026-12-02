"""Visor del progreso de generar.py: últimas líneas del log + últimas imágenes. Solo lectura.

    python visor.py [host] [puerto]     # por defecto escucha en la IP de Tailscale, puerto 8190
"""
import html
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OUT = Path(__file__).parent / "output"
HOST = sys.argv[1] if len(sys.argv) > 1 else subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True).stdout.split()[0]
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8190


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/img/"):
            f = OUT / Path(self.path[5:]).name  # .name evita salir de output/
            if f.suffix != ".png" or not f.is_file():
                return self.send_error(404)
            return self.enviar(f.read_bytes(), "image/png")
        log = (OUT / "generar.log").read_text(encoding="utf-8", errors="replace").splitlines()
        pngs = sorted(OUT.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        ultima = next((l for l in reversed(log) if l.startswith("[")), "")
        errores = sum("✗" in l for l in log)
        imgs = "".join(f'<a href="/img/{p.name}"><img src="/img/{p.name}" loading="lazy" title="{p.name}"></a>' for p in pngs[:48])
        cuerpo = f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<meta http-equiv=refresh content=20><title>Keepsy · generación</title>
<style>body{{font:14px system-ui;background:#111;color:#eee;margin:16px}}pre{{background:#222;padding:8px;overflow:auto}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px}}img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:6px}}</style>
<h2>{html.escape(ultima)}</h2><p>{len(pngs)} imágenes en disco · {errores} errores en esta corrida</p>
<pre>{html.escape(chr(10).join(log[-12:]))}</pre><div class=g>{imgs}</div>"""
        self.enviar(cuerpo.encode(), "text/html; charset=utf-8")

    def enviar(self, datos, tipo):
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


print(f"http://{HOST}:{PORT}")
ThreadingHTTPServer((HOST, PORT), H).serve_forever()
