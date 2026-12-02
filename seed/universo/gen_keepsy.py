"""Convierte el universo en contenido de Keepsy.

Salida en seed/universo/data/:
  keepsy_texto.sql     – SOLO texto: usuarios (+ cuentas de empresas), seguidores, mejores amigos,
                         bloqueos, conversaciones y mensajes (DMs y grupos). Se sube ya.
  media_manifest.json  – todo lo que necesita imagen o video (fotos de perfil, posts, carruseles,
                         stories, reels, publicidades) con su prompt, caption, comentarios y likes
                         planificados. Lo consume comfy/generar.py y después comfy/subir.py.

    python seed/universo/gen_keepsy.py
"""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import textos as T

R = random.Random(777)
DATA = Path(__file__).parent / "data"
AHORA = datetime(2026, 11, 29, 12, 0)
PASSWORD_HASH = "$2b$10$Qlt1fgM.dtOo7GYfPy7HUe6HHGvmiC1kzXnBpJkYn8.WSRcnlsjry"  # = keepsy2026 (cuentas de prueba)

P = json.loads((DATA / "personas.json").read_text(encoding="utf-8"))
RELS = json.loads((DATA / "relaciones.json").read_text(encoding="utf-8"))
EMPRESAS = json.loads((DATA / "empresas.json").read_text(encoding="utf-8"))
CLANES = json.loads((DATA / "clanes.json").read_text(encoding="utf-8"))
BY_ID = {p["id"]: p for p in P}
BY_USER = {p["username"]: p for p in P}
EMP = {e["id"]: e for e in EMPRESAS}

# Las cuentas de empresa van después de las personas
for i, e in enumerate(EMPRESAS):
    e["uid"] = len(P) + 1 + i

def vecinos(pid: int, tipos: set[str] | None = None):
    for r in RELS:
        if tipos and r["tipo"] not in tipos:
            continue
        if r["a"] == pid:
            yield r, BY_ID[r["b"]]
        elif r["b"] == pid:
            yield r, BY_ID[r["a"]]

REL_IDX = defaultdict(list)
for r in RELS:
    REL_IDX[r["a"]].append(r)
    REL_IDX[r["b"]].append(r)

# ---------------------------------------------------------------- estilo de escritura
def resolver_genero(t: str, g: str) -> str:
    def rep(m):
        a, b = m.group(1), m.group(2)
        if len(b) == 1:
            up = b.isupper()
            fem_letter = "A" if up else "a"
            if a[-1] in "oO" and b.lower() == "a":
                m_, f_ = a, a[:-1] + fem_letter
            elif a[-1] in "aA" and b.lower() == "o":
                f_, m_ = a, a[:-1] + ("O" if up else "o")
            else:
                m_, f_ = a, a + fem_letter
            nb = m_[:-1] + ("E" if up else "e") if m_[-1] in "oO" else m_
        else:
            m_, f_, nb = a, b, a
        return {"m": m_, "f": f_, "nb": nb}[g]
    return re.sub(r"\b([\wáéíóúñÁÉÍÓÚÑ]+)/([\wáéíóúñÁÉÍÓÚÑ]+)\b", rep, t)

ABREV = [(r"\bque\b", "q"), (r"\bporque\b", "xq"), (r"\btambién\b", "tmb"), (r"\bpor favor\b", "porfa"), (r"\bbeso\b", "bso"),
         (r"\bnada\b", "nd"), (r"\bmañana\b", "mñn"), (r"\bdespués\b", "dsp"), (r"\btodo\b", "tdo")]
EMOJI_FIN = ["😂", "🥲", "❤️", "🙃", "😭", "🔥", "👀", "🙏", "✨", "😅", "🤌", "💀"]

def estilizar(texto: str, autor: dict, para: dict, ctx: dict) -> str:
    t = texto
    for k, v in ctx.items():
        t = t.replace("{" + k + "}", str(v))
    t = t.replace("{risa}", autor["estilo"]["risa"])
    t = resolver_genero(t, para["genero"])
    e = autor["estilo"]
    if t.startswith("["):
        return t
    if e["abrevia"] and R.random() < 0.6:
        for a, b in ABREV:
            if R.random() < 0.5:
                t = re.sub(a, b, t)
    if e["minusculas"] and not e["formal"]:
        t = t.lower().replace("¿", "").replace("¡", "")
    if e["formal"] and t and t[0].islower():
        t = t[0].upper() + t[1:]
    if e["mayus"] and R.random() < 0.12:
        t = t.upper()
    if e["emojis"] and R.random() < 0.25 and not any(ord(c) > 0x2600 for c in t[-2:]):
        t += " " + R.choice(EMOJI_FIN)
    if R.random() < 0.07 and not e["formal"]:
        t = R.choice(e["tics"]) + ", " + t
    return t[:1000]

LUGARES = ["el chino de la esquina", "Parque Centenario", "la feria de San Telmo", "el Rosedal", "un bar de Palermo", "la costanera",
           "el shopping", "el Teatro Colón", "un bodegón de Boedo", "la cancha", "el Cerro Champaquí", "la Bristol", "Plaza Serrano"]
COMIDAS = ["pizza de la esquina", "unas empanadas", "sushi", "milanesa con papas", "un guiso", "asado", "fideos con manteca", "un choripán", "helado"]
OBJETOS = ["taladro", "carpa", "secador de pelo", "termo", "parlante", "libro de cocina", "cortadora de pasto", "proyector"]
LEJOS = ["Cusco", "Florianópolis", "Bariloche", "Jujuy", "Madrid", "Lisboa", "Ushuaia", "El Chaltén"]
CANCIONES = ["Fernet y Lágrimas", "La Bachata del Ascensor", "Flaca", "Muchachos", "Rodando"]
FAMOSOS = [p for p in P if p["famoso"]]

def ctx_para(a: dict, b: dict, r: dict | None = None) -> dict:
    fam = R.choice(FAMOSOS)
    emp = EMP.get(a.get("empresa_id") or "") or R.choice(EMPRESAS)
    return dict(a=a["nombre"], b=b["nombre"], c=R.choice(P)["nombre"], lugar=R.choice(LUGARES), comida=R.choice(COMIDAS),
                interes=R.choice(a["intereses"]), objeto=R.choice(OBJETOS), lejos=R.choice(LEJOS), famoso=f"{fam['nombre']} {fam['apellido']}",
                polemica=(b.get("famoso") or fam["famoso"])["polemica"].rstrip(".").lower(), empresa=emp["nombre"], mascota=R.choice(["Toto", "Pancho", "Luna"]),
                edad=b["edad"], anios=R.randint(2, 30), ciudad=a["ciudad"].split(",")[0], motivo=(r or {}).get("historia") or "lo que hiciste",
                cancion=R.choice(CANCIONES), nombre=R.choice(P)["nombre"], producto=R.choice(emp["productos"]))

# ---------------------------------------------------------------- SQL helpers
def q(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return f"'{v:%Y-%m-%d %H:%M:%S}'"
    return "'" + str(v).replace("'", "''") + "'"

SQL: list[str] = []
def insert(tabla: str, cols: list[str], filas: list[tuple]):
    for i in range(0, len(filas), 500):
        chunk = filas[i:i + 500]
        SQL.append(f"INSERT INTO {tabla} ({', '.join(cols)}) VALUES\n" + ",\n".join("(" + ", ".join(q(v) for v in f) + ")" for f in chunk) + "\nON CONFLICT DO NOTHING;")

# ---------------------------------------------------------------- usuarios
for p in P:
    dias = R.randint(5, 900) if not p["famoso"] else R.randint(600, 1000)
    p["registro"] = AHORA - timedelta(days=dias, minutes=R.randint(0, 1440))
insert("usuario", ["id", "username", "email", "password_hash", "nombre", "bio", "es_privada", "fecha_registro"],
       [(p["id"], p["username"], p["email"], PASSWORD_HASH, f"{p['nombre']} {p['apellido']}", p["bio"], p["es_privada"], p["registro"]) for p in P] +
       [(e["uid"], e["username"], f"{e['username']}@demo.gaelcloud.org", PASSWORD_HASH, e["nombre"], e["descripcion"][:255], False,
         AHORA - timedelta(days=R.randint(300, 1000))) for e in EMPRESAS])

# ---------------------------------------------------------------- seguidores
seg: dict[tuple, str] = {}
CERCANOS = {"casados", "novios", "mejores_amigos", "amigos", "hermanos", "padre", "madre", "primos", "abuela", "abuelo", "tio",
            "compañeros_trabajo", "jefe", "amantes", "mentor", "suegra", "vecinos"}
def seguir(a: dict, b: dict, prob=1.0, cercano=True):
    if a["id"] == b["id"] or R.random() > prob:
        return
    if b.get("es_privada") and not cercano and R.random() < 0.6:
        seg[(a["id"], b["id"])] = "pendiente"
    else:
        seg[(a["id"], b["id"])] = "aceptado"
BLOQUEOS = set()
for r in RELS:
    a, b = BY_ID[r["a"]], BY_ID[r["b"]]
    t = r["tipo"]
    if t in CERCANOS:
        p_ = 0.95 if t not in ("vecinos", "compañeros_trabajo", "jefe", "suegra") else 0.55
        if a["edad"] > 72 or b["edad"] > 72:
            p_ *= 0.7
        seguir(a, b, p_)
        seguir(b, a, p_ if not b["famoso"] or t in ("casados", "mejores_amigos", "hermanos", "padre", "madre", "novios", "amantes") else 0.25)
    elif t in ("fan", "crush"):
        seguir(a, b, 0.97, cercano=False)
        if t == "crush":
            seguir(b, a, 0.5, cercano=False)
    elif t == "hater":
        seguir(a, b, 0.6, cercano=False)
    elif t == "ex_pareja":
        seguir(a, b, 0.5); seguir(b, a, 0.5)
    elif t in ("enemigos", "se_odian", "rivales", "sospecha"):
        seguir(a, b, 0.45, cercano=False); seguir(b, a, 0.35, cercano=False)
        if t != "rivales" and R.random() < 0.25:
            BLOQUEOS.add((b["id"], a["id"]) if R.random() < 0.5 else (a["id"], b["id"]))
for p in P:  # descubrimiento: algunos desconocidos + famosos populares
    for o in R.sample(P, R.randint(0, 8)):
        seguir(p, o, 0.6, cercano=False)
    for f in FAMOSOS:
        if R.random() < f["famoso"]["seguidores_reales"] / 25_000_000:
            seguir(p, f, cercano=False)
# empresas
for e in EMPRESAS:
    cuenta = dict(id=e["uid"], es_privada=False, famoso=True)
    for i in e["empleados"] + ([e["ceo"]] if e["ceo"] else []):
        seguir(BY_ID[i], cuenta, 0.9)
    for p in P:
        if R.random() < 0.12:
            seguir(p, cuenta, cercano=False)
for (a, b) in list(BLOQUEOS):
    seg.pop((a, b), None); seg.pop((b, a), None)
filas_seg = []
for (a, b), estado in seg.items():
    pa, pb = BY_ID.get(a), BY_ID.get(b)
    desde = max((pa or {}).get("registro", AHORA - timedelta(days=900)), (pb or {}).get("registro", AHORA - timedelta(days=900)))
    fecha = desde + (AHORA - desde) * R.random()
    filas_seg.append((a, b, estado, fecha))
insert("seguidores", ["seguidor_id", "seguido_id", "estado", "fecha"], filas_seg)

mejores = set()
for r in RELS:
    if r["tipo"] in ("mejores_amigos", "casados", "novios"):
        if (r["a"], r["b"]) in seg: mejores.add((r["a"], r["b"]))
        if (r["b"], r["a"]) in seg: mejores.add((r["b"], r["a"]))
insert("mejores_amigos", ["usuario_id", "amigo_id"], sorted(mejores))
insert("bloqueo", ["bloqueador_id", "bloqueado_id", "fecha"], [(a, b, AHORA - timedelta(days=R.randint(1, 300))) for a, b in sorted(BLOQUEOS)])

# ---------------------------------------------------------------- conversaciones
convs, parts, msgs = [], [], []
def nueva_conv(miembros: list[dict], nombre=None, inicio=None, estados=None):
    cid = len(convs) + 1
    inicio = inicio or AHORA - timedelta(days=R.randint(1, 120), minutes=R.randint(0, 1440))
    convs.append((cid, len(miembros) > 2, nombre if len(miembros) > 2 else None, inicio))
    for i, m in enumerate(miembros):
        parts.append([cid, m["id"], (estados or {}).get(m["id"], "aceptada"), None, inicio])
    return cid, inicio

def volcar(cid: int, inicio: datetime, lineas: list[tuple[dict, str]], para_de):
    t = inicio
    for autor, texto in lineas:
        t += timedelta(seconds=R.choice([20, 45, 90, 180, 600, 3600, 4 * 3600]) * R.uniform(0.5, 1.5))
        if t > AHORA:
            t = AHORA - timedelta(minutes=R.randint(1, 60))
        msgs.append((cid, autor["id"], estilizar(texto, autor, para_de(autor), ctx_cache[cid]), t))
    # última lectura: todos leyeron salvo, a veces, el último destinatario
    for p_ in parts:
        if p_[0] == cid:
            p_[3] = t if R.random() < 0.8 else t - timedelta(hours=2)

ctx_cache = {}
def dm_rel(r: dict, guion=None):
    a, b = BY_ID[r["a"]], BY_ID[r["b"]]
    if (a["id"], b["id"]) in BLOQUEOS or (b["id"], a["id"]) in BLOQUEOS:
        return
    guion = guion or R.choice(T.DM[r["tipo"]])
    estados = {}
    if r["tipo"] in ("fan", "hater") or (r["tipo"] == "crush" and (b["id"], a["id"]) not in seg):
        estados[b["id"]] = "solicitud"
    cid, inicio = nueva_conv([a, b], estados=estados)
    ctx_cache[cid] = ctx_para(a, b, r)
    lado = {"A": a, "B": b}
    volcar(cid, inicio, [(lado[w], txt) for w, txt in guion], lambda autor: b if autor is a else a)

PROB_DM = {"mejores_amigos": 0.9, "novios": 1, "casados": 0.85, "amantes": 1, "padre": 0.6, "madre": 0.7, "hermanos": 0.6, "amigos": 0.25,
           "ex_pareja": 0.55, "enemigos": 0.5, "se_odian": 0.6, "rivales": 0.5, "crush": 0.6, "compañeros_trabajo": 0.15, "jefe": 0.25,
           "abuela": 0.5, "abuelo": 0.4, "tio": 0.25, "primos": 0.3, "vecinos": 0.4, "suegra": 0.4, "mentor": 0.5, "fan": 0.12, "hater": 0.15,
           "sospecha": 0.6}
for r in RELS:
    if r["tipo"] in T.DM and R.random() < PROB_DM.get(r["tipo"], 0):
        a, b = BY_ID[r["a"]], BY_ID[r["b"]]
        if r["tipo"] in ("padre", "madre", "abuela", "abuelo", "tio") and b["edad"] < 13:
            continue
        dm_rel(r)
        if r["tipo"] in ("mejores_amigos", "novios", "amantes") and R.random() < 0.5:  # segunda charla en la misma conversación
            cid = len(convs)
            volcar(cid, msgs[-1][3] + timedelta(days=R.randint(1, 10)), [({"A": a, "B": b}[w], t) for w, t in R.choice(T.DM[r["tipo"]])],
                   lambda autor: b if autor is a else a)
for ua, ub, guion in T.DM_FAMOSOS:
    a, b = BY_USER[ua], BY_USER[ub]
    cid, inicio = nueva_conv([a, b], inicio=AHORA - timedelta(days=R.randint(1, 20)))
    ctx_cache[cid] = ctx_para(a, b)
    volcar(cid, inicio, [({"A": a, "B": b}[w], t) for w, t in guion], lambda autor: b if autor is a else a)

def grupo(miembros: list[dict], nombre: str, guion: list, rol_especial: dict | None = None):
    if len(miembros) < 3:
        return
    cid, inicio = nueva_conv(miembros, nombre=nombre)
    ctx_cache[cid] = ctx_para(miembros[0], miembros[1])
    lineas = []
    for who, txt in guion:
        autor = (rol_especial or {}).get(who) or R.choice(miembros)
        lineas.append((autor, txt))
    volcar(cid, inicio, lineas, lambda autor: R.choice([m for m in miembros if m is not autor]))

for clan in CLANES:
    ids = clan["abuelos"] + [x for rama in clan["ramas"] for x in [rama["hijo"], rama["pareja"], *rama["nietos"]] if x]
    miembros = [BY_ID[i] for i in ids]
    abuela = BY_ID[clan["abuelos"][1]]
    grupo(miembros, f"Familia {clan['apellido']} 🏠", T.GRUPO_FAMILIA[:R.randint(10, len(T.GRUPO_FAMILIA))], {"abuela": abuela})
for p in R.sample(P, 70):
    amigos = [o for r, o in vecinos(p["id"], {"amigos", "mejores_amigos"})]
    if len(amigos) >= 3:
        grupo([p] + R.sample(amigos, min(len(amigos), R.randint(3, 7))), R.choice(T.NOMBRES_GRUPO_AMIGOS),
              T.GRUPO_AMIGOS[:R.randint(8, len(T.GRUPO_AMIGOS))])
for e in EMPRESAS:
    if e["ceo"] and len(e["empleados"]) >= 2:
        miembros = [BY_ID[e["ceo"]]] + [BY_ID[i] for i in R.sample(e["empleados"], min(9, len(e["empleados"])))]
        grupo(miembros, f"Equipo {e['nombre']}"[:60], T.GRUPO_TRABAJO, {"jefe": BY_ID[e["ceo"]]})
        ctx_cache[len(convs)]["producto"] = R.choice(e["productos"])

insert("conversacion", ["id", "es_grupal", "nombre", "fecha_creacion"], convs)
insert("conversacion_participante", ["conversacion_id", "usuario_id", "estado", "ultima_lectura", "fecha_ingreso"], [tuple(x) for x in parts])
msgs.sort(key=lambda m: m[3])
insert("mensaje", ["conversacion_id", "emisor_id", "texto", "fecha"], msgs)
for tabla in ("usuario", "conversacion", "mensaje", "bloqueo"):
    SQL.append(f"SELECT setval('{tabla}_id_seq', COALESCE((SELECT MAX(id) FROM {tabla}), 1));")
(DATA / "keepsy_texto.sql").write_text("BEGIN;\n" + "\n".join(SQL) + "\nCOMMIT;\n", encoding="utf-8")

# ---------------------------------------------------------------- manifest de media
NEG = "blurry, deformed hands, extra fingers, watermark, distorted face, lowres, jpeg artifacts, text artifacts, oversaturated, plastic skin"

def descr(p: dict) -> str:
    a = p["apariencia"]
    partes = [T.EN.get(a["pelo"], a["pelo"]), T.EN.get(a["ojos"], a["ojos"]), T.EN.get(a["piel"], a["piel"]), T.EN.get(a["contextura"], a["contextura"])]
    d = T.EN.get(a["distintivo"], "")
    return f"a {p['edad']}-year-old Argentine {T.GENERO_EN[p['genero']]}, " + ", ".join(partes) + (f", {d}" if d else "") + f", wearing {T.EN.get(a['ropa'], a['ropa'])}"

def ciudad_en(p):
    c = p["ciudad"]
    return "Buenos Aires" if "CABA" in c else c

def comentarios_para(autor: dict, n_max=6, marca=False) -> tuple[list, list]:
    coms, likes = [], set()
    rels = REL_IDX.get(autor["id"], [])
    for r in R.sample(rels, min(len(rels), 40)):
        o = BY_ID[r["b"] if r["a"] == autor["id"] else r["a"]]
        t = r["tipo"]
        if (o["id"], autor["id"]) not in seg and not marca:
            continue
        if t in ("enemigos", "se_odian", "rivales", "hater", "sospecha"):
            if R.random() < 0.18:
                coms.append(dict(usuario=o["username"], texto=R.choice(T.COMENTARIOS["hater" if t == "hater" else "veneno"])))
            continue
        likes.add(o["username"])
        if len(coms) >= n_max or R.random() > 0.25:
            continue
        grupo_ = ("familia" if t in ("padre", "madre", "abuela", "abuelo", "tio", "suegra", "hermanos", "primos") else
                  "pareja" if t in ("casados", "novios") else "fan" if t in ("fan", "crush") else "afecto")
        coms.append(dict(usuario=o["username"], texto=resolver_genero(R.choice(T.COMENTARIOS[grupo_]), autor["genero"])))
    return coms, sorted(likes)

MEDIA: dict[str, list] = {"perfiles": [], "posts": [], "stories": [], "reels": [], "publicidades": []}
contador = 0
def mid(pref):
    global contador
    contador += 1
    return f"{pref}{contador:05d}"

for p in P:
    MEDIA["perfiles"].append(dict(id=mid("pf"), usuario=p["username"], modelo="ming", width=1024, height=1024,
        prompt=f"Social media profile picture, head and shoulders portrait of {descr(p)}, {R.choice(['soft smile', 'confident look', 'laughing', 'serious expression', 'playful grin'])}, "
               f"{R.choice(['outdoor natural light', 'warm indoor light', 'golden hour', 'cafe background bokeh', 'plain colored wall'])}, realistic smartphone photo, shallow depth of field",
        negative=NEG))
for e in EMPRESAS:
    MEDIA["perfiles"].append(dict(id=mid("pf"), usuario=e["username"], modelo="ming", width=1024, height=1024,
        prompt=f"Minimal flat vector logo for a {e['rubro']} brand called \"{e['nombre']}\", centered on solid background, {T.AD_ESTILO.get(e['rubro'], 'clean modern style')}, crisp typography, app icon style",
        negative="photo, clutter, misspelled text, gradient noise"))

def actividad(p):
    if p["famoso"]:
        return R.randint(8, 12), R.randint(3, 5), R.randint(2, 4)
    if p["edad"] > 70:
        return R.randint(0, 2), 0, R.choice([0, 0, 1])
    return R.choices([0, 1, 2, 3, 4, 6], [8, 20, 25, 20, 15, 12])[0], (1 if R.random() < 0.22 else 0), R.choices([0, 1, 2, 3], [55, 25, 12, 8])[0]

for p in P:
    n_posts, n_reels, n_stories = actividad(p)
    acomp = [o for r, o in vecinos(p["id"], {"mejores_amigos", "novios", "casados", "hermanos", "amigos"})]
    for _ in range(n_posts):
        interes = R.choice(p["intereses"])
        escena, caps = T.ESCENA.get(interes, ("in their neighborhood on a sunny afternoon", T.CAPTIONS_GEN))
        con = R.choice(acomp) if acomp and R.random() < 0.3 else None
        caption = R.choice(caps + T.CAPTIONS_GEN)
        sujeto = descr(p) + (f", together with {descr(con)}" if con else "")
        if con:
            caption += f" con @{con['username']}"
        tags = [interes.replace(" ", "").lower()] + R.sample(["domingo", "argentina", "vida", "amigos", "finde", ciudad_en(p).replace(" ", "").lower()], 2)
        caption += "\n" + " ".join("#" + re.sub(r"[^\wáéíóúñ]", "", t) for t in tags)
        coms, likes = comentarios_para(p)
        carrusel = R.random() < 0.15
        MEDIA["posts"].append(dict(id=mid("po"), usuario=p["username"], modelo="ming", width=1024, height=1280,
            prompt=f"Candid smartphone photo posted on social media: {sujeto}, {escena}, {ciudad_en(p)}, Argentina. Natural light, realistic skin texture, authentic amateur composition, 4:5",
            prompts_extra=[f"Another candid photo from the same moment, different angle: {escena}, {ciudad_en(p)}, realistic, 4:5" for _ in range(R.randint(1, 3))] if carrusel else [],
            negative=NEG, caption=caption, menciones=[con["username"]] if con else [], comentarios=coms, likes=likes,
            dias_atras=round(R.uniform(0.2, min(300, (AHORA - p["registro"]).days or 1)), 2)))
    for _ in range(n_reels):
        interes = R.choice(p["intereses"])
        escena, caps = T.ESCENA.get(interes, ("walking through the city", T.CAPTIONS_GEN))
        if p["famoso"]:
            cat = p["famoso"]["categoria"]
            escena = {"streamer": "reacting loudly in front of a streaming setup with a microphone and RGB lights",
                      "actriz": "behind the scenes on a TV set, makeup artist touching up", "actor": "rehearsing lines on a film set",
                      "chef": "flipping meat on a huge open-fire grill, sparks flying", "cantante": "singing on stage to a huge crowd with confetti",
                      "futbolista": "doing football freestyle tricks in a stadium", "fitness": "doing an intense workout on the beach at 5 AM",
                      "comediante": "doing stand-up on a stage with a single spotlight", "DJ": "DJing in a dark club, hands on the mixer, lasers",
                      "polémico": "ranting angrily straight to camera in a car", "influencer": "showing a morning routine in a bright luxury kitchen",
                      "artista": "spray painting a colorful mural on a brick wall", "periodista": "talking to camera in a newsroom",
                      "política": "walking through a neighborhood greeting neighbors", "empresario": "giving a speech at a business event",
                      "empresaria": "on stage at a tech conference with a big screen", "modelo": "walking a runway with flashes",
                      "tech influencer": "explaining code on a laptop to camera, desk setup"}.get(cat, escena)
        coms, likes = comentarios_para(p, 8)
        dur = R.choice([5, 6, 8, 10])
        MEDIA["reels"].append(dict(id=mid("re"), usuario=p["username"], modelo_portada="ming", modelo_video=R.choice(["ltx", "minimax"]),
            width=768, height=1344, duracion_seg=dur, fps=24,
            prompt_portada=f"Vertical 9:16 frame from a social media reel: {descr(p)}, {escena}, {ciudad_en(p)}, realistic, vivid, phone camera",
            prompt_video=f"Vertical handheld phone video. {descr(p)} is {escena}. The camera slowly pushes in and sways naturally as they move; "
                         f"{R.choice(['they laugh and look at the camera', 'they gesture energetically', 'they turn around and wave', 'they focus intensely'])}. "
                         f"Realistic motion, natural lighting, {dur} seconds, social media reel style.",
            negative=NEG + ", static, morphing, flicker",
            caption=R.choice(caps + T.CAPTIONS_GEN) + " 🎬", comentarios=coms, likes=likes, dias_atras=round(R.uniform(0.2, 120), 2)))
    besties = {o["username"] for r, o in vecinos(p["id"], {"mejores_amigos", "novios", "casados"})}
    for _ in range(n_stories):
        interes = R.choice(p["intereses"])
        escena, caps = T.ESCENA.get(interes, ("at home", T.CAPTIONS_GEN))
        selfie = R.random() < 0.4
        MEDIA["stories"].append(dict(id=mid("st"), usuario=p["username"], modelo="ming", width=768, height=1344,
            prompt=(f"Vertical 9:16 front-camera selfie of {descr(p)}, {escena}" if selfie else
                    f"Vertical 9:16 point-of-view phone photo, no people visible, {escena.split(',')[0].replace('playing', 'scene of').replace('doing', 'scene of')}") + f", {ciudad_en(p)}, casual story snapshot, realistic",
            negative=NEG, texto=R.choice([None, None, R.choice(caps), R.choice(["buen día ☀️", "😴", "otro día más", "adivinen dónde estoy", "no puedo más 😂"])]),
            solo_mejores_amigos=bool(besties) and R.random() < 0.2, horas_atras=round(R.uniform(0.2, 20), 2),
            vistas=(lambda pool: sorted(R.sample(pool, k=min(15, len(pool)))))(sorted(besties | {o["username"] for r, o in vecinos(p["id"], {"amigos", "crush", "fan", "ex_pareja"})}))))

# publicidades de empresas + canjes de famosos
CANJE = {"abrilrossi.moda": "trama", "ezeweber.fit": "forja", "palomalombardi": "glow", "renatasosa": "noctambulo", "lubianchi.cocina": "brasabianchi",
         "valeferraro": "canal9", "lichapaz10": "ribera", "ambarkim": "nebula", "martinkowalski.dev": "pampapay", "abuela.norma": "vialactea",
         "brunoplays": "rayo", "fedehaddad": "andes"}
for e in EMPRESAS:
    estilo = T.AD_ESTILO.get(e["rubro"], "clean modern advertising")
    cuenta = dict(id=e["uid"], username=e["username"], genero="nb")
    for prod in e["productos"]:
        coms, _ = comentarios_para(BY_ID[e["ceo"]] if e["ceo"] else R.choice(P), 4, marca=True)
        coms += [dict(usuario=R.choice(P)["username"], texto=R.choice(T.COMENTARIOS["marca"])) for _ in range(R.randint(2, 6))]
        likes = sorted({R.choice(P)["username"] for _ in range(R.randint(10, 80))})
        MEDIA["publicidades"].append(dict(id=mid("ad"), usuario=e["username"], tipo="foto", modelo="ming", width=1024, height=1280,
            prompt=f"Professional advertising poster for {e['nombre']} ({e['rubro']}), launching \"{prod}\". {estilo}. "
                   f"Headline text in Spanish: \"{prod}\". Small brand logo text \"{e['nombre']}\" in a corner. High-end commercial design, 4:5",
            negative="misspelled text, gibberish letters, watermark, cluttered layout, lowres",
            caption=f"✨ {prod} ✨\n{e['descripcion']}\n{R.choice(['Ya disponible.', 'Conocelo hoy.', 'Link en la bio.', 'Por tiempo limitado.', 'Contanos qué te parece 👇'])}\n#{e['username'].replace('.', '')} #nuevo",
            comentarios=coms, likes=likes, dias_atras=round(R.uniform(0.5, 60), 2)))
        if R.random() < 0.5:
            MEDIA["publicidades"].append(dict(id=mid("ad"), usuario=e["username"], tipo="reel", modelo_portada="ming", modelo_video=R.choice(["ltx", "minimax"]),
                width=768, height=1344, duracion_seg=8, fps=24,
                prompt_portada=f"Vertical 9:16 commercial key frame for \"{prod}\" by {e['nombre']}. {estilo}. Headline \"{prod}\"",
                prompt_video=f"Vertical 9:16 commercial spot for {e['nombre']}'s \"{prod}\". {estilo}. Smooth cinematic camera orbit around the product, "
                             f"dynamic light sweep, particles, ends on the logo \"{e['nombre']}\". 8 seconds, high production value.",
                negative="misspelled text, flicker, morphing, lowres", caption=f"{prod} 🎬 #{e['username'].replace('.', '')}",
                comentarios=coms[:3], likes=likes, dias_atras=round(R.uniform(0.5, 60), 2)))
for u, eid in CANJE.items():
    p, e = BY_USER[u], EMP[eid]
    prod = R.choice(e["productos"])
    coms, likes = comentarios_para(p, 8)
    MEDIA["publicidades"].append(dict(id=mid("ad"), usuario=u, tipo="foto", modelo="ming", width=1024, height=1280, patrocinador=e["username"],
        prompt=f"Sponsored influencer photo: {descr(p)}, posing with \"{prod}\" by {e['nombre']}, product clearly visible, {T.AD_ESTILO.get(e['rubro'], '')}, glossy lifestyle photo, 4:5",
        negative=NEG, caption=f"{R.choice(['Les presento mi nuevo favorito', 'No saben lo que es esto', 'Por fin puedo contarles', 'Mi secreto revelado'])}: {prod} 🤍 gracias @{e['username']} #publicidad #ad",
        menciones=[e["username"]], comentarios=coms + [dict(usuario=R.choice(P)["username"], texto=R.choice(['es canje 🙄', 'cuánto te pagaron?', 'lo quiero!!']))],
        likes=likes, dias_atras=round(R.uniform(0.5, 40), 2)))

(DATA / "media_manifest.json").write_text(json.dumps(MEDIA, ensure_ascii=False, indent=1), encoding="utf-8")
tot = {k: len(v) for k, v in MEDIA.items()}
print(f"SQL: {len(P) + len(EMPRESAS)} usuarios · {len(filas_seg)} follows · {len(mejores)} mejores amigos · {len(BLOQUEOS)} bloqueos · "
      f"{len(convs)} conversaciones · {len(msgs)} mensajes")
print("media:", tot, "· imágenes a generar ≈", tot["perfiles"] + tot["posts"] + sum(len(x["prompts_extra"]) for x in MEDIA["posts"]) + tot["stories"] + tot["reels"] + tot["publicidades"],
      "· videos ≈", tot["reels"] + sum(1 for x in MEDIA["publicidades"] if x["tipo"] == "reel"))
