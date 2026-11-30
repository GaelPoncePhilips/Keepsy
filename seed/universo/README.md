# Universo ficticio de Keepsy

Todo es determinístico (semilla fija): re-ejecutar da exactamente los mismos datos.

| Paso | Archivo | Estado |
|---|---|---|
| Backup de la base, media y API anteriores | `backups/20261129/` (local, gitignored) y `~/keepsy-backups/20261129/` en el NAS | ✅ hecho; la base y `media/` quedaron vacías (la media vieja está en `media-old/`) |
| Personas, vínculos, famosos, empresas | `gen_universo.py` → `data/personas.json`, `relaciones.json`, `famosos.json`, `empresas.json`, `clanes.json` | ✅ |
| Contenido de texto (usuarios, bios, follows, mejores amigos, bloqueos, DMs y grupos) | `gen_keepsy.py` → `data/keepsy_texto.sql` | ✅ subido al NAS |
| Imágenes y videos (perfiles, posts, carruseles, stories, reels, publicidades) | `data/media_manifest.json` (prompts + captions + comentarios + likes) | ⏳ pendiente de generar en ComfyUI |

**Cuentas:** todas las cuentas sembradas tienen la contraseña `keepsy2026` y un email `<username>@demo.gaelcloud.org` (no se manda correo). Por ejemplo: `brunoplays@demo.gaelcloud.org`.

Restaurar la base vieja: `ssh nas 'docker exec -i instragram-postgres pg_restore -U admin -d instragram --clean' < backups/20261129/instragram.dump`, y mover `~/keepsy-backups/20261129/media-old` de vuelta a `~/SmallHosting/keepsy/media`.

## Generar la media en Linux (ComfyUI)

1. Abrí ComfyUI y armá **tres workflows** con los modelos instalados:
   - **Ming-Image-0.2-Design**: texto→imagen. Tiene que tener un prompt positivo, uno negativo, seed, width y height.
   - **LTX 2.5**: imagen→video (`LoadImage` → … → guardar video MP4).
   - **MiniMax H3**: imagen→video (opcional: sin este workflow, todo va por LTX).
2. En cada uno: *Workflow → Export (API)*, y después:
   ```bash
   cd seed/universo/comfy
   python preparar_workflow.py ~/Descargas/ming.json    workflows/ming_t2i.json
   python preparar_workflow.py ~/Descargas/ltx.json     workflows/ltx_i2v.json
   python preparar_workflow.py ~/Descargas/minimax.json workflows/minimax_i2v.json
   ```
   Revisá que `%PROMPT%` quedó en el positivo y `%NEGATIVE%` en el negativo (si están al revés, cambialos a mano).
3. Prueba chica y después todo (se puede cortar y retomar, saltea lo que ya existe en `output/`):
   ```bash
   python generar.py --limite 5
   python generar.py --solo perfiles          # ~507 imágenes
   python generar.py --sin-video              # todas las imágenes y portadas
   python generar.py                          # + los ~200 videos
   ```
4. Subir al NAS (rsync a `media/seed/<username>/` + SQL con posts, hashtags, likes, comentarios, menciones, stories y vistas):
   ```bash
   python subir.py --dry-run
   python subir.py
   ```
   Se puede correr varias veces: solo agrega lo nuevo. Las stories se fechan relativas al momento de subir (duran 24 h), así que conviene subirlas al final.

Volumen: ~2.900 imágenes (507 perfiles, 1.336 posts + fotos de carrusel, 386 stories, 180 portadas de reel, 90 publicidades) y ~200 videos de 5–10 s a 768×1344.

Consejo para caras consistentes: si tu workflow de Ming acepta imagen de referencia, usá `output/<id de perfil>.png` de la persona; el prompt ya repite su descripción física en cada post.
