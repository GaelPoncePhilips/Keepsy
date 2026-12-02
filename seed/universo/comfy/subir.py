"""Sube lo generado al NAS y lo da de alta en la base: fotos de perfil, posts (con carrusel, hashtags,
comentarios, likes y menciones), reels, stories (con vistas) y publicidades.

    python subir.py --dry-run     # solo escribe subir.sql y muestra cuántos items hay listos
    python subir.py               # rsync de archivos + ejecuta el SQL en el NAS

Solo sube items cuyo archivo existe en output/ (y su .mp4 si es reel). Es idempotente: los ids
de media quedan en la URL (seed_<id>), y lo ya subido se saltea.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
M = json.loads((AQUI.parent / "data" / "media_manifest.json").read_text(encoding="utf-8"))
OUT = AQUI / "output"
STAGE = AQUI / "stage"
ap = argparse.ArgumentParser()
ap.add_argument("--host", default="nas")
ap.add_argument("--media-dir", default="SmallHosting/keepsy/media")
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()
AHORA = datetime.now()


def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "ARRAY[" + ",".join(q(x) for x in v) + "]::varchar[]" if v else "'{}'::varchar[]"
    return "'" + str(v).replace("'", "''") + "'"


UID = "(SELECT id FROM usuario WHERE username={})"
sql = ["BEGIN;"]
if STAGE.exists():
    shutil.rmtree(STAGE)


def publicar(usuario: str, archivo: Path, nombre: str) -> str:
    """Copia a stage/<username>/ y devuelve la URL pública (/media/seed/<username>/...)."""
    d = STAGE / usuario
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(archivo, d / nombre)
    return f"/media/seed/{usuario}/{nombre}"


listos = dict(perfiles=0, posts=0, reels=0, stories=0, publicidades=0)
for it in M["perfiles"]:
    f = OUT / f"{it['id']}.png"
    if f.exists():
        url = publicar(it["usuario"], f, f"seed_{it['id']}.png")
        sql.append(f"UPDATE usuario SET foto_url={q(url)} WHERE username={q(it['usuario'])};")
        listos["perfiles"] += 1


def alta_post(it: dict, tipo: str):
    portada = OUT / f"{it['id']}.png"
    vid = OUT / f"{it['id']}.mp4"
    if not portada.exists() or (tipo == "reel" and not vid.exists()):
        return False
    url = publicar(it["usuario"], portada, f"seed_{it['id']}.png")
    url_v = publicar(it["usuario"], vid, f"seed_{it['id']}.mp4") if tipo == "reel" else None
    extras = [publicar(it["usuario"], OUT / f"{it['id']}_{n}.png", f"seed_{it['id']}_{n}.png")
              for n in range(1, len(it.get("prompts_extra", [])) + 1) if (OUT / f"{it['id']}_{n}.png").exists()]
    fecha = AHORA - timedelta(days=it["dias_atras"])
    sql.append(f"""INSERT INTO post (usuario_id, url_imagen, descripcion, fecha_publicacion, tipo, url_video, duracion_seg, imagenes_extra)
SELECT {UID.format(q(it['usuario']))}, {q(url)}, {q(it['caption'][:2200])}, {q(fecha.strftime('%Y-%m-%d %H:%M:%S'))}, {q(tipo)}, {q(url_v)}, {q(it.get('duracion_seg') if tipo == 'reel' else None)}, {q(extras)}
WHERE NOT EXISTS (SELECT 1 FROM post WHERE url_imagen={q(url)});""")
    P = f"(SELECT id FROM post WHERE url_imagen={q(url)})"
    for tag in {t.lower() for t in re.findall(r"#([\wáéíóúñ]+)", it["caption"])}:
        sql.append(f"INSERT INTO hashtag (nombre) VALUES ({q(tag)}) ON CONFLICT DO NOTHING;")
        sql.append(f"INSERT INTO hashtags_post (post_id, hashtag_id) SELECT {P}, id FROM hashtag WHERE nombre={q(tag)} ON CONFLICT DO NOTHING;")
    for n, u in enumerate(it.get("likes", [])):
        sql.append(f"INSERT INTO likes (usuario_id, post_id, fecha) SELECT {UID.format(q(u))}, {P}, {q((fecha + timedelta(minutes=5 + n * 7)).strftime('%Y-%m-%d %H:%M:%S'))} ON CONFLICT DO NOTHING;")
    for n, c in enumerate(it.get("comentarios", [])):
        f_c = (fecha + timedelta(minutes=10 + n * 23)).strftime('%Y-%m-%d %H:%M:%S')
        sql.append(f"""INSERT INTO comentario (post_id, usuario_id, texto, fecha) SELECT {P}, {UID.format(q(c['usuario']))}, {q(c['texto'][:300])}, {q(f_c)}
WHERE {UID.format(q(c['usuario']))} IS NOT NULL AND NOT EXISTS (SELECT 1 FROM comentario WHERE post_id={P} AND usuario_id={UID.format(q(c['usuario']))} AND texto={q(c['texto'][:300])});""")
        sql.append(f"""INSERT INTO notificacion (usuario_id, actor_id, tipo, post_id, fecha, leida)
SELECT {UID.format(q(it['usuario']))}, {UID.format(q(c['usuario']))}, 'comentario', {P}, {q(f_c)}, {q(it['dias_atras'] > 3)}
WHERE {UID.format(q(it['usuario']))} <> {UID.format(q(c['usuario']))};""")
    for u in it.get("menciones", []):
        sql.append(f"""INSERT INTO notificacion (usuario_id, actor_id, tipo, post_id, fecha) SELECT {UID.format(q(u))}, {UID.format(q(it['usuario']))}, 'mencion', {P}, {q(fecha.strftime('%Y-%m-%d %H:%M:%S'))}
WHERE {UID.format(q(u))} IS NOT NULL;""")
    return True


for it in M["posts"]:
    listos["posts"] += alta_post(it, "foto")
for it in M["reels"]:
    listos["reels"] += alta_post(it, "reel")
for it in M["publicidades"]:
    listos["publicidades"] += alta_post(it, it["tipo"])
for it in M["stories"]:
    f = OUT / f"{it['id']}.png"
    if not f.exists():
        continue
    url = publicar(it["usuario"], f, f"seed_{it['id']}.png")
    pub = AHORA - timedelta(hours=it["horas_atras"])  # stories: relativas al momento de subir (duran 24 h)
    sql.append(f"""INSERT INTO story (usuario_id, url_imagen, solo_mejores_amigos, fecha_publicacion, fecha_vencimiento, texto)
SELECT {UID.format(q(it['usuario']))}, {q(url)}, {q(it['solo_mejores_amigos'])}, {q(pub.strftime('%Y-%m-%d %H:%M:%S'))}, {q((pub + timedelta(hours=24)).strftime('%Y-%m-%d %H:%M:%S'))}, {q(it.get('texto'))}
WHERE NOT EXISTS (SELECT 1 FROM story WHERE url_imagen={q(url)});""")
    for u in it.get("vistas", []):
        sql.append(f"INSERT INTO vistas_story (usuario_id, story_id) SELECT {UID.format(q(u))}, (SELECT id FROM story WHERE url_imagen={q(url)}) WHERE {UID.format(q(u))} IS NOT NULL ON CONFLICT DO NOTHING;")
    listos["stories"] += 1
listos["albumes"] = 0
for al in M.get("albumes", []):
    fotos = [f for f in al["fotos"] if (OUT / f"{f['id']}.png").exists()]
    if not fotos:
        continue
    creado = AHORA - timedelta(days=al["dias_atras"])
    urls = [publicar(f["usuario"], OUT / f"{f['id']}.png", f"seed_{f['id']}.png") for f in fotos]
    A = f"(SELECT id FROM album WHERE portada_url={q(urls[0])})"
    sql.append(f"""INSERT INTO album (creador_id, titulo, descripcion, portada_url, fecha_creacion)
SELECT {UID.format(q(al['creador']))}, {q(al['titulo'][:60])}, {q(al['descripcion'][:255])}, {q(urls[0])}, {q(creado.strftime('%Y-%m-%d %H:%M:%S'))}
WHERE NOT EXISTS (SELECT 1 FROM album WHERE portada_url={q(urls[0])});""")
    for u in al["miembros"]:
        rol = "admin" if u == al["creador"] else "miembro"
        sql.append(f"INSERT INTO album_miembro (album_id, usuario_id, rol, estado, fecha) SELECT {A}, {UID.format(q(u))}, {q(rol)}, 'aceptado', {q(creado.strftime('%Y-%m-%d %H:%M:%S'))} ON CONFLICT DO NOTHING;")
    for n, (f, url) in enumerate(zip(fotos, urls)):
        sql.append(f"""INSERT INTO album_item (album_id, usuario_id, url_imagen, descripcion, fecha)
SELECT {A}, {UID.format(q(f['usuario']))}, {q(url)}, {q(f.get('descripcion'))}, {q((creado + timedelta(hours=n * 3)).strftime('%Y-%m-%d %H:%M:%S'))}
WHERE NOT EXISTS (SELECT 1 FROM album_item WHERE url_imagen={q(url)});""")
    listos["albumes"] += 1
sql.append("COMMIT;")
(AQUI / "subir.sql").write_text("\n".join(sql), encoding="utf-8")
print("Listos para subir:", listos, "→ subir.sql")
if args.dry_run or not STAGE.exists():
    raise SystemExit
subprocess.run(["rsync", "-az", f"{STAGE}/", f"{args.host}:{args.media_dir}/seed/"], check=True)
with open(AQUI / "subir.sql", "rb") as f:
    subprocess.run(["ssh", args.host, "docker exec -i instragram-postgres psql -q -U admin -d instragram -v ON_ERROR_STOP=1"], stdin=f, check=True)
print("✓ Subido. Revisá https://keepsy.gaelcloud.org")
