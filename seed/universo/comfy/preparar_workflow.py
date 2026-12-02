"""Convierte un workflow exportado de ComfyUI (Export → API) en plantilla con placeholders.

    python preparar_workflow.py mi_ming_export.json workflows/ming_t2i.json
    python preparar_workflow.py mi_ltx_export.json  workflows/ltx_i2v.json

Reemplaza heurísticamente:
  1er texto de prompt → %PROMPT%   · 2do → %NEGATIVE%
  seed / noise_seed  → %SEED%      · width / height → %WIDTH% / %HEIGHT%
  length / num_frames / frames → %FRAMES% · frame_rate / fps → %FPS%
  LoadImage.image → %IMAGE%        · SaveImage/VHS filename_prefix → keepsy
Revisá el resultado: si tu grafo tiene el negativo antes que el positivo, cambialos a mano.
"""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
wf = json.load(open(src, encoding="utf-8"))
textos = 0
for nid in sorted(wf, key=lambda k: int(k) if k.isdigit() else 0):
    nodo = wf[nid]
    ins = nodo.get("inputs", {})
    clase = nodo.get("class_type", "")
    for k, v in list(ins.items()):
        if isinstance(v, list):  # conexión a otro nodo
            continue
        if k in ("text", "prompt", "positive_prompt", "text_g") and isinstance(v, str):
            ins[k] = "%PROMPT%" if textos == 0 else "%NEGATIVE%"
            textos += 1
        elif k == "negative_prompt":
            ins[k] = "%NEGATIVE%"
        elif k in ("seed", "noise_seed"):
            ins[k] = "%SEED%"
        elif k == "width":
            ins[k] = "%WIDTH%"
        elif k == "height":
            ins[k] = "%HEIGHT%"
        elif k in ("length", "num_frames", "frames", "video_length"):
            ins[k] = "%FRAMES%"
        elif k in ("frame_rate", "fps"):
            ins[k] = "%FPS%"
        elif k == "image" and "LoadImage" in clase:
            ins[k] = "%IMAGE%"
        elif k == "filename_prefix":
            ins[k] = "keepsy"
json.dump(wf, open(dst, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"✓ {dst}  ({textos} textos de prompt encontrados)")
