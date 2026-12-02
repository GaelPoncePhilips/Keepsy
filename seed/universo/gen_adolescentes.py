"""Agrega adolescentes (13-19) al universo sin tocar lo existente → data/adolescentes.json + data/relaciones_adolescentes.json.

    python gen_adolescentes.py

Determinístico (RNG propio, sin hash()). gen_keepsy los suma al final: ids después de personas+empresas, así
los ids y el SQL de lo ya generado no cambian. Se agrupan en colegios por ciudad (amigos, mejores amigos,
noviazgos, hermanos) y la mitad tiene un padre o madre entre los adultos existentes (comparten apellido).
"""
import json
import re
from datetime import date, timedelta
from pathlib import Path
import random

AQUI = Path(__file__).parent
DATA = AQUI / "data"
RT = random.Random(1317)
N = 160
src = (AQUI / "gen_universo.py").read_text(encoding="utf-8")
lista = lambda nombre: re.search(nombre + r' = """(.*?)"""', src, re.S).group(1).split()
NOM = {"m": lista("NOM_M"), "f": lista("NOM_F")}
P = json.loads((DATA / "personas.json").read_text(encoding="utf-8"))
EMPRESAS = json.loads((DATA / "empresas.json").read_text(encoding="utf-8"))
USADOS = {p["username"] for p in P} | {e["username"] for e in EMPRESAS} | set(['sardiii', 'admin', 'sardiiii', 'palabra_198', 'felipe_bolot', 'kiashih', 'sardii', 'augus.poblete', 'juanchi', 'milol_1210', 'moli', 'bautistaolivera', 'simobocco', 'santoss'])  # usernames reales ya en el NAS
INTERESES = ["fútbol", "videojuegos", "anime", "k-pop", "trap argentino", "skate", "memes", "maquillaje", "Minecraft", "básquet",
             "esports", "moda vintage", "thrifting", "ilustración", "fotografía analógica", "perros", "gatos", "rock nacional", "cumbia",
             "Fórmula 1", "pádel", "running", "series", "tenis", "lectura", "teatro", "plantas", "skincare", "podcasts"]
INTERESES = [i for i in INTERESES if i != "series"]
CONTEXTURA = {"m": ["delgado", "atlético", "de contextura media", "alto y flaco", "robusto"], "f": ["delgada", "atlética", "de contextura media", "alta y flaca", "robusta"]}
BIOS = ["{e} · {c}", "{e}{e} | {i1}", "no sé qué poner", "{c} 📍", "{i1} y {i2} {e}", "bio en construcción 🚧", "{e} {a} años y contando",
        "fan de {i1} hasta la muerte", "prom '{y} ✨", "si no contesto es porque me sacaron el celu", "{i1} · {i2} · {i3}"]
EMOJIS = "✨🔥🎮🖤💫🌙🎧📷⚽🐾🎨🧉🎸💜🌸"
HOY = date(2026, 11, 29)

# padres posibles: adultos 36-58 sin restricción; el hijo/a hereda el apellido
padres = [p for p in P if 36 <= p["edad"] <= 58]
ciudades = [p["ciudad"] for p in P]
teens, rels = [], []
next_id = 1000  # ids 508-521 los usan cuentas reales del NAS; empezar alto evita choques


def username(nombre, apellido, nac):
    base = [f"{nombre}{apellido}", f"{nombre}.{apellido}", f"{nombre}_{nac % 100:02d}", f"its{nombre}", f"{nombre}{apellido[:3]}",
            f"{apellido}.{nombre}", f"x{nombre}x", f"{nombre}{RT.randint(1, 999)}"]
    for u in RT.sample(base, len(base)) + [f"{nombre}{apellido}{i}" for i in range(2, 99)]:
        u = re.sub(r"[^a-z0-9._]", "", u.lower().translate(str.maketrans("áéíóúñü", "aeiounu")))
        if u not in USADOS:
            USADOS.add(u)
            return u


for i in range(N):
    g = RT.choice("mf")
    edad = RT.choices(range(13, 20), [5, 9, 13, 15, 15, 13, 10])[0]
    padre = RT.choice(padres) if RT.random() < 0.5 else None
    apellido = padre["apellido"] if padre else RT.choice(lista("APELLIDOS"))
    nombre = RT.choice(NOM[g])
    nac = HOY.year - edad
    ints = RT.sample(INTERESES, 3)
    fmt = dict(e=RT.choice(EMOJIS), c=(padre or RT.choice(P))["ciudad"].split(",")[0], y=str(nac + 18)[2:], a=edad, i1=ints[0], i2=ints[1], i3=ints[2])
    u = username(nombre, apellido, nac)
    p = dict(id=next_id, nombre=nombre, apellido=apellido, genero=g, edad=edad,
             fecha_nacimiento=str(date(nac, RT.randint(1, 12), RT.randint(1, 28))), ciudad=(padre or RT.choice(P))["ciudad"],
             intereses=ints, apariencia=dict(contextura=RT.choice(CONTEXTURA[g])), ocupacion="estudiante secundario" if edad < 18 else "estudiante",
             username=u, email=f"{u}@demo.gaelcloud.org", es_privada=RT.random() < 0.55, famoso=None, bio=RT.choice(BIOS).format(**fmt),
             estilo=dict(emojis=RT.random() < 0.8, minusculas=RT.random() < 0.85, abrevia=RT.random() < 0.8, risa=RT.choice(["jajaja", "jsjsjs", "JAJAJA", "jajsjajs", "jaja", "kjkjkj"]),
                         formal=False, mayus=RT.random() < 0.1, audios=False, tics=RT.sample(["boludo", "posta", "literal", "tipo", "re", "mal", "nada", "bro", "obvio", "ni idea", "bueno", "dale"], 3)))
    next_id += 1
    teens.append(p)
    if padre:
        rels.append(dict(a=padre["id"], b=p["id"], tipo="madre" if padre["genero"] == "f" else "padre", dirigido=True, intensidad=4, historia=""))

# colegios: grupos de 8-16 por ciudad → amigos; dentro, pares de mejores amigos y algún noviazgo
por_ciudad = {}
for t in teens:
    por_ciudad.setdefault(t["ciudad"], []).append(t)
grupos = []
for c, ts in por_ciudad.items():
    RT.shuffle(ts)
    for k in range(0, len(ts), 12):
        grupos.append(ts[k:k + 12])
sueltos = [g[0] for g in grupos if len(g) == 1]
grupos = [g for g in grupos if len(g) > 1] + ([sueltos] if len(sueltos) > 1 else [])
for g in grupos:
    for x in range(len(g)):
        for y in range(x + 1, len(g)):
            a, b = g[x], g[y]
            if abs(a["edad"] - b["edad"]) <= 2 and RT.random() < 0.6:
                rels.append(dict(a=a["id"], b=b["id"], tipo="amigos", dirigido=False, intensidad=RT.randint(2, 4), historia="van al mismo colegio"))
    for a, b in zip(g[::2], g[1::2]):
        if abs(a["edad"] - b["edad"]) <= 2:
            rels.append(dict(a=a["id"], b=b["id"], tipo="mejores_amigos", dirigido=False, intensidad=5, historia="inseparables desde primer año"))
    mayores = [t for t in g if t["edad"] >= 15]
    if len(mayores) >= 2 and RT.random() < 0.5:
        a, b = RT.sample(mayores, 2)
        rels.append(dict(a=a["id"], b=b["id"], tipo=RT.choice(["novios", "crush"]), dirigido=False, intensidad=4, historia=""))
# hermanos: adolescentes con el mismo padre/madre
hijos = {}
for r in rels:
    if r["tipo"] in ("padre", "madre"):
        hijos.setdefault(r["a"], []).append(r["b"])
for hs in hijos.values():
    for a, b in zip(hs, hs[1:]):
        rels.append(dict(a=a, b=b, tipo="hermanos", dirigido=False, intensidad=3, historia=""))

assert len({t["username"] for t in teens}) == N and all(13 <= t["edad"] <= 19 for t in teens)
(DATA / "adolescentes.json").write_text(json.dumps(teens, ensure_ascii=False, indent=1), encoding="utf-8")
(DATA / "relaciones_adolescentes.json").write_text(json.dumps(rels, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{N} adolescentes · {len(rels)} relaciones · {sum(r['tipo'] in ('padre', 'madre') for r in rels)} con padre/madre en el universo")
