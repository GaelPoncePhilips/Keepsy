"""Genera todas las imágenes y videos del manifest con ComfyUI (API HTTP local). Reanudable.

    python generar.py                          # todo, en orden: perfiles → posts → stories → publicidades → reels
    python generar.py --solo perfiles,posts    # solo algunas categorías
    python generar.py --limite 20              # prueba rápida
    python generar.py --sin-video              # solo imágenes (portadas incluidas)

Requiere en workflows/ (ver README):
  ming_t2i.json      Ming-Image-0.2-Design, texto→imagen
  ltx_i2v.json       LTX 2.5, imagen→video      (para reels con modelo_video="ltx")
  minimax_i2v.json   MiniMax H3, imagen→video   (para reels con modelo_video="minimax"; si falta, usa LTX)
Salida: output/<id>.png  y  output/<id>.mp4  (+ output/<id>_<n>.png para carruseles)
"""
from __future__ import annotations

import argparse
import json
import random
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

AQUI = Path(__file__).parent
MANIFEST = AQUI.parent / "data" / "media_manifest.json"
OUT = AQUI / "output"
WF = AQUI / "workflows"
CLIENT = uuid.uuid4().hex

ap = argparse.ArgumentParser()
ap.add_argument("--server", default="http://127.0.0.1:8188")
ap.add_argument("--solo", default="bases,perfiles,posts,stories,publicidades,albumes,reels")
ap.add_argument("--limite", type=int, default=0)
ap.add_argument("--sin-video", action="store_true")
args = ap.parse_args()
S = args.server.rstrip("/")


def http(path: str, data: bytes | None = None, headers: dict | None = None):
    req = urllib.request.Request(S + path, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def plantilla(nombre: str) -> dict | None:
    f = WF / f"{nombre}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def rellenar(wf: dict, valores: dict) -> dict:
    def sub(v):
        if isinstance(v, str) and v.startswith("%") and v.endswith("%") and v[1:-1] in valores:
            return valores[v[1:-1]]
        if isinstance(v, str):
            for k, x in valores.items():
                v = v.replace(f"%{k}%", str(x))
        return v
    return {nid: {**n, "inputs": {k: sub(v) for k, v in n.get("inputs", {}).items()}} for nid, n in json.loads(json.dumps(wf)).items()}


def subir_imagen(path: Path) -> str:
    limite = uuid.uuid4().hex
    cuerpo = (f"--{limite}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"\r\n"
              f"Content-Type: image/png\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{limite}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{limite}--\r\n".encode()
    r = json.loads(http("/upload/image", cuerpo, {"Content-Type": f"multipart/form-data; boundary={limite}"}))
    return r["name"]


def ejecutar(wf: dict, destino: Path, ext_validas: tuple[str, ...]):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": CLIENT}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http(f"/history/{pid}"))
        if pid in h:
            break
        time.sleep(1.5)
    st = h[pid].get("status", {})
    if st.get("status_str") == "error":
        raise RuntimeError(json.dumps(st.get("messages", []))[:500])
    for salida in h[pid]["outputs"].values():
        for clave in ("images", "gifs", "videos"):
            for f in salida.get(clave, []):
                if f["filename"].lower().endswith(ext_validas):
                    q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""), "type": f.get("type", "output")})
                    destino.write_bytes(http(f"/view?{q}"))
                    return
    raise RuntimeError("el workflow no devolvió ningún archivo " + "/".join(ext_validas))


def qwen_wf(prompt: str, refs: list[str], w: int, h: int, seed: int) -> dict:
    """Qwen-Image-2.1 edit (config de la plantilla oficial: 25 pasos, cfg 1, euler/simple, sin prompt enhancer). refs = ids en output/."""
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "Image/qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors", "type": "qwen_image", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "5": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["3", 0], "vae": ["4", 0], "prompt": prompt, "negative_prompt": "", "resolution": 1024}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["5", 0], "negative": ["5", 1], "latent_image": ["6", 0], "seed": seed,
                                                  "steps": 25, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["4", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "keepsy"}},
    }
    for n, r in enumerate(refs, 1):
        wf[f"r{n}"] = {"class_type": "LoadImage", "inputs": {"image": subir_imagen(OUT / f"{r}.png")}}
        wf["5"]["inputs"][f"images.image_{n}"] = [f"r{n}", 0]
    return wf


def imagen(id_: str, prompt: str, w: int, h: int, refs=(), sufijo=""):
    dst = OUT / f"{id_}{sufijo}.png"
    if dst.exists():
        return dst
    faltan = [r for r in refs if not (OUT / f"{r}.png").exists()]
    if faltan:
        raise RuntimeError(f"faltan referencias {faltan}")
    seed = random.randint(1, 2**31)
    wf = qwen_wf(prompt, list(refs), w, h, seed) if refs else rellenar(MING, dict(PROMPT=prompt, NEGATIVE="", WIDTH=w, HEIGHT=h, SEED=seed))
    ejecutar(wf, dst, (".png", ".jpg", ".webp"))
    return dst


def video(item: dict, portada: Path):
    dst = OUT / f"{item['id']}.mp4"
    if dst.exists() or args.sin_video:
        return
    wf = (MINIMAX if item.get("modelo_video") == "minimax" and MINIMAX else LTX)
    if not wf:
        raise RuntimeError("falta workflows/ltx_i2v.json")
    frames = item["duracion_seg"] * item["fps"] + 1  # LTX quiere 8n+1
    frames -= (frames - 1) % 8
    ejecutar(rellenar(wf, dict(PROMPT=item["prompt_video"], NEGATIVE=item["negative"], WIDTH=item["width"], HEIGHT=item["height"], HALFW=item["width"] // 2, HALFH=item["height"] // 2,
                               SEED=random.randint(1, 2**31), FRAMES=frames, FPS=item["fps"], IMAGE=subir_imagen(portada))), dst, (".mp4", ".webm", ".mov"))


MING, LTX, MINIMAX = plantilla("ming_t2i"), plantilla("ltx_i2v"), plantilla("minimax_i2v")
if not MING:
    raise SystemExit("Falta workflows/ming_t2i.json")
OUT.mkdir(exist_ok=True)
M = json.loads(MANIFEST.read_text(encoding="utf-8"))
# orden: bases primero (son referencia de todo lo demás)
cola = [(cat, it) for cat in args.solo.split(",") for it in M[cat]]
if args.limite:
    cola = cola[:args.limite]
errores = 0
t0 = time.time()
for i, (cat, it) in enumerate(cola, 1):
    try:
        if cat == "albumes":
            for foto in it["fotos"]:
                imagen(foto["id"], foto["prompt"], foto["width"], foto["height"], foto["refs"])
        elif "prompt_video" in it:  # reel (persona o publicidad)
            portada = imagen(it["id"], it["prompt_portada"], it["width"], it["height"], it.get("refs", []))
            video(it, portada)
        else:
            imagen(it["id"], it["prompt"], it["width"], it["height"], it.get("refs", []))
            for n, extra in enumerate(it.get("prompts_extra", []), 1):
                imagen(it["id"], extra, it["width"], it["height"], it.get("refs_extra", []), f"_{n}")
        eta = (time.time() - t0) / i * (len(cola) - i) / 60
        print(f"[{i}/{len(cola)}] {cat} {it['id']} @{it.get('usuario') or it.get('creador') or '-'} ✓  (~{eta:.0f} min restantes)", flush=True)
    except Exception as e:  # sigue con el resto; al re-ejecutar reintenta lo que falta
        errores += 1
        print(f"[{i}/{len(cola)}] {cat} {it['id']} ✗ {e}", flush=True)
print(f"Listo. {len(cola) - errores} ok, {errores} con error. Siguiente paso: python subir.py")
