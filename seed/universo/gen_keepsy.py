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

# Apariencia visible (v2). gen_universo sorteaba rasgos uniformes y pocos (caras repetidas, bigotes en mujeres, "olive" = piel verdosa).
# Se recalcula acá y no en gen_universo porque este no es reproducible y el SQL ya subido depende de sus datos.
# RNG propio por username: no toca a R, así el SQL sigue idéntico.
def _w(d, rng):
    return rng.choices(list(d), list(d.values()))[0]

def apariencia_v2(p):
    ra = random.Random("apariencia-v2:" + p["username"])
    g, edad = p["genero"], p["edad"]
    asc = ra.choices(list(T.ASCENDENCIA), [v[0] for v in T.ASCENDENCIA.values()])[0]
    _, pieles, pelos = T.ASCENDENCIA[asc]
    color = _w(pelos, ra)
    if edad > 62:
        color = ra.choice(["gray", "white", "salt-and-pepper", "silver gray"])
    elif edad > 45 and ra.random() < 0.5:
        color = "graying " + color
    estilo = _w(T.PELO_F if g == "f" else T.PELO_M if g == "m" else {**T.PELO_F, **T.PELO_M}, ra)
    pelo = estilo.format(c=color)
    if edad < 40 and ra.random() < 0.025:
        pelo = _w(T.PELO_RARO, ra)
    cara = ", ".join(ra.choice(T.CARA[k]) for k in ra.sample(list(T.CARA), 3))
    dist = _w(T.DISTINTIVO_V2, ra)
    if g == "m" and dist in T.SOLO_F_DIST:
        dist = ""
    barba = _w(T.BARBA, ra) if g == "m" and edad >= 17 else ""
    col = ra.sample(T.COLORES, 2)
    ropa = (f"a {col[0]} {ra.choice(T.ARRIBA_F if g == 'f' else T.ARRIBA_M)}, {ra.choice(T.ABAJO if g != 'm' else [x for x in T.ABAJO if 'skirt' not in x and 'leggings' not in x])} "
            f"in {col[1]}, {ra.choice(T.CALZADO)}")
    return dict(ascendencia=asc, piel=T.PIEL_TXT[_w(pieles, ra)], ojos=_w(T.OJOS_V2, ra) + " eyes", pelo=pelo, cara=cara,
                barba=barba, distintivo=dist, ropa=ropa, altura=ra.choice(["short", "average height", "average height", "tall"]),
                contextura=T.EN.get(p["apariencia"]["contextura"], p["apariencia"]["contextura"]))

for p in P:
    p["ap2"] = apariencia_v2(p)
# adolescentes agregados después (gen_adolescentes.py): fuera de P hasta el final para no cambiar ids ni sorteos de lo existente
TEENS = json.loads((DATA / "adolescentes.json").read_text(encoding="utf-8")) if (DATA / "adolescentes.json").exists() else []
RELS_TEEN = json.loads((DATA / "relaciones_adolescentes.json").read_text(encoding="utf-8")) if TEENS else []
for p in TEENS:
    p["ap2"] = apariencia_v2(p)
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

MATERIA = "matemática"  # lo cambian los chats de adolescentes; no consume R

def ctx_para(a: dict, b: dict, r: dict | None = None) -> dict:
    fam = R.choice(FAMOSOS)
    emp = EMP.get(a.get("empresa_id") or "") or R.choice(EMPRESAS)
    return dict(a=a["nombre"], b=b["nombre"], c=R.choice(P)["nombre"], lugar=R.choice(LUGARES), comida=R.choice(COMIDAS),
                interes=R.choice(a["intereses"]), objeto=R.choice(OBJETOS), lejos=R.choice(LEJOS), famoso=f"{fam['nombre']} {fam['apellido']}",
                polemica=(b.get("famoso") or fam["famoso"])["polemica"].rstrip(".").lower(), empresa=emp["nombre"], mascota=R.choice(["Toto", "Pancho", "Luna"]),
                edad=b["edad"], anios=R.randint(2, 30), ciudad=a["ciudad"].split(",")[0], motivo=(r or {}).get("historia") or "lo que hiciste",
                cancion=R.choice(CANCIONES), nombre=R.choice(P)["nombre"], producto=R.choice(emp["productos"]), materia=MATERIA)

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
CID_OFFSET = 0  # los chats de adolescentes usan ids desde 5001: el NAS ya tiene conversaciones reales en 1824-1831
def nueva_conv(miembros: list[dict], nombre=None, inicio=None, estados=None):
    cid = len(convs) + 1 + CID_OFFSET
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
N_SQL_BASE = len(SQL)  # todo lo que se agregue desde acá va a keepsy_adolescentes.sql (para cargarlo aparte sin duplicar lo ya subido)
RT = random.Random(13170)
TEEN_BY_ID = {p["id"]: p for p in TEENS}
for p in TEENS:
    p["registro"] = AHORA - timedelta(days=RT.randint(5, 700), minutes=RT.randint(0, 1440))
if TEENS:
    insert("usuario", ["id", "username", "email", "password_hash", "nombre", "bio", "es_privada", "fecha_registro"],
           [(p["id"], p["username"], p["email"], PASSWORD_HASH, f"{p['nombre']} {p['apellido']}", p["bio"], p["es_privada"], p["registro"]) for p in TEENS])
    seg_t = {}
    TODOS = {**BY_ID, **TEEN_BY_ID}
    BY_ID.update(TEEN_BY_ID)  # los chats de abajo resuelven ids de adolescentes con BY_ID
    cercanos = {(r["a"], r["b"]) for r in RELS_TEEN} | {(r["b"], r["a"]) for r in RELS_TEEN}
    def seguir_t(a, b, prob):
        if a["id"] != b["id"] and RT.random() < prob:
            privada = TODOS.get(b["id"], {}).get("es_privada")
            seg_t[(a["id"], b["id"])] = "pendiente" if privada and (a["id"], b["id"]) not in cercanos and RT.random() < 0.4 else "aceptado"
    for r in RELS_TEEN:
        a, b = TODOS[r["a"]], TODOS[r["b"]]
        if r["tipo"] in ("padre", "madre"):
            seguir_t(a, b, 0.9); seguir_t(b, a, 0.7)
        else:
            seguir_t(a, b, 0.95); seguir_t(b, a, 0.95)
    jovenes_fam = [f for f in FAMOSOS if f["edad"] < 35]
    for p in TEENS:
        for o in RT.sample(TEENS, RT.randint(3, 15)):  # otros colegios, amigos de amigos
            seguir_t(p, o, 0.7)
        for o in RT.sample([x for x in P if 16 <= x["edad"] <= 30], RT.randint(0, 6)):
            seguir_t(p, o, 0.6)
        for fa in FAMOSOS:
            seguir_t(p, fa, 0.55 if fa in jovenes_fam else 0.08)
        for e in EMPRESAS:
            if e["rubro"] in ("esports", "moda", "app de delivery", "estudio de videojuegos", "sello discográfico", "club de fútbol", "cosmética"):
                seguir_t(p, dict(id=e["uid"]), 0.25)
    insert("seguidores", ["seguidor_id", "seguido_id", "estado", "fecha"],
           [(a, b, est, max(TODOS.get(a, {}).get("registro", AHORA - timedelta(days=300)), TODOS.get(b, {}).get("registro", AHORA - timedelta(days=300))) + timedelta(days=RT.randint(0, 4)))
            for (a, b), est in seg_t.items()])
    mej_t = sorted({(r["a"], r["b"]) for r in RELS_TEEN if r["tipo"] in ("mejores_amigos", "novios") and (r["a"], r["b"]) in seg_t} |
                   {(r["b"], r["a"]) for r in RELS_TEEN if r["tipo"] in ("mejores_amigos", "novios") and (r["b"], r["a"]) in seg_t})
    insert("mejores_amigos", ["usuario_id", "amigo_id"], mej_t)
    seg.update(seg_t)
    # chats de adolescentes: RNG propio (R global se restaura al final) para no mover nada de lo ya generado
    R_main, R = R, random.Random(13171)
    n_c, n_p, n_m = len(convs), len(parts), len(msgs)
    CID_OFFSET = 5001 - (len(convs) + 1)
    for r in RELS_TEEN:
        if r["tipo"] not in T.DM_TEEN or R.random() > {"mejores_amigos": 0.95, "novios": 1, "crush": 0.8, "amigos": 0.2, "hermanos": 0.7, "padre": 0.6, "madre": 0.75}[r["tipo"]]:
            continue
        a, b = BY_ID[r["a"]], BY_ID[r["b"]]
        cid, inicio = nueva_conv([a, b])
        MATERIA = R.choice(T.MATERIAS)
        ctx_cache[cid] = ctx_para(a, b, r)
        guion = R.choice(T.DM_TEEN[r["tipo"]])
        volcar(cid, inicio, [({"A": a, "B": b}[w], txt) for w, txt in guion], lambda autor, a=a, b=b: b if autor is a else a)
    por_colegio = defaultdict(list)  # grupos de colegio: componentes conectados por amistad
    for r in RELS_TEEN:
        if r["tipo"] in ("amigos", "mejores_amigos"):
            por_colegio[r["a"]].append(r["b"]); por_colegio[r["b"]].append(r["a"])
    vistos = set()
    for ini in sorted(por_colegio):
        if ini in vistos:
            continue
        comp, pila = set(), [ini]
        while pila:
            x = pila.pop()
            if x not in comp:
                comp.add(x); pila += por_colegio[x]
        vistos |= comp
        miembros = [BY_ID[i] for i in sorted(comp)]
        for sub in (miembros[k:k + 8] for k in range(0, len(miembros), 8)):
            if len(sub) >= 4:
                MATERIA = R.choice(T.MATERIAS)
                grupo(sub, R.choice(T.NOMBRES_GRUPO_TEEN).replace("{materia}", MATERIA), T.GRUPO_TEEN[:R.randint(8, len(T.GRUPO_TEEN))])
    for pid, hijos_ in {x["a"]: [] for x in RELS_TEEN if x["tipo"] in ("padre", "madre")}.items():
        hs = [BY_ID[x["b"]] for x in RELS_TEEN if x["a"] == pid and x["tipo"] in ("padre", "madre")]
        pareja = [o for _, o in vecinos(pid, {"casados"})]
        if len(hs) + 1 + len(pareja) >= 3:
            grupo([BY_ID[pid]] + pareja + hs, f"Flia {BY_ID[pid]['apellido']} 🏠", T.GRUPO_FAMILIA[:R.randint(6, len(T.GRUPO_FAMILIA))])
    MATERIA = "matemática"
    CID_OFFSET = 0
    nuevos = sorted(msgs[n_m:], key=lambda m: m[3])
    insert("conversacion", ["id", "es_grupal", "nombre", "fecha_creacion"], convs[n_c:])
    insert("conversacion_participante", ["conversacion_id", "usuario_id", "estado", "ultima_lectura", "fecha_ingreso"], [tuple(x) for x in parts[n_p:]])
    insert("mensaje", ["conversacion_id", "emisor_id", "texto", "fecha"], nuevos)
    R = R_main
    print(f"adolescentes: {len(convs) - n_c} conversaciones · {len(nuevos)} mensajes · {sum(e == 'pendiente' for e in seg_t.values())} solicitudes pendientes")
SQL_TEEN = SQL[N_SQL_BASE:]
del SQL[N_SQL_BASE:]
SETVAL = [f"SELECT setval('{tabla}_id_seq', COALESCE((SELECT MAX(id) FROM {tabla}), 1));" for tabla in ("usuario", "conversacion", "mensaje", "bloqueo")]
(DATA / "keepsy_texto.sql").write_text("BEGIN;\n" + "\n".join(SQL + SETVAL) + "\nCOMMIT;\n", encoding="utf-8")
# aparte: lo de adolescentes se carga UNA vez (los inserts de mensajes no son idempotentes), después de keepsy_texto.sql
(DATA / "keepsy_adolescentes.sql").write_text("BEGIN;\n" + "\n".join(SQL_TEEN + SETVAL) + "\nCOMMIT;\n", encoding="utf-8")

# ---------------------------------------------------------------- manifest de media
NEG = "blurry, deformed hands, extra fingers, watermark, distorted face, lowres, jpeg artifacts, text artifacts, oversaturated, plastic skin"

def descr(p: dict) -> str:
    a = p["ap2"]
    gen = {"m": "man", "f": "woman", "nb": "person with an androgynous look"}[p["genero"]]
    if p["edad"] < 18:
        gen = {"m": "teenage boy", "f": "teenage girl", "nb": "teenager with an androgynous look"}[p["genero"]]
    partes = [a["piel"], a["pelo"], a["ojos"], a["cara"], a["barba"], a["distintivo"], f"{a['altura']}, {a['contextura']} build"]
    return f"a {p['edad']}-year-old {a['ascendencia']} {gen}, " + ", ".join(x for x in partes if x)

def ref_txt(n=1, p=None):
    """Cómo nombrar a la persona de la imagen de referencia n en un prompt de Qwen-Image-2.1.
    Con p: suma un descriptor corto (sexo, pelo, barba) para que el modelo no fusione identidades cuando hay varias referencias."""
    if p is None:
        return f"the person from image {n}"
    a = p["ap2"]
    sexo = {"m": "man", "f": "woman", "nb": "person"}[p["genero"]] if p["edad"] >= 18 else {"m": "boy", "f": "girl", "nb": "teenager"}[p["genero"]]
    return f"the {sexo} with {a['pelo']}{' and ' + a['barba'] if a['barba'] else ''} from image {n}"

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

MEDIA: dict[str, list] = {"bases": [], "perfiles": [], "posts": [], "stories": [], "albumes": [], "reels": [], "publicidades": []}
contador = 0
def mid(pref):
    global contador
    contador += 1
    return f"{pref}{contador:05d}"

# Imagen base de cuerpo entero por persona (Ming). Todo lo que muestre a la persona sale de acá con Qwen-Image-2.1 (refs).
BASE = {}
def media_bases(gente):
    for p in gente:
        BASE[p["username"]] = mid("bs")
        MEDIA["bases"].append(dict(id=BASE[p["username"]], usuario=p["username"], modelo="ming", width=832, height=1472, refs=[],
            prompt=f"Full-body reference photo of {descr(p)}, wearing {p['ap2']['ropa']}. Standing relaxed, facing the camera, calm neutral expression with a slight natural smile, "
                   "entire body visible from head to shoes, plain light gray studio backdrop, even soft lighting, sharp focus, natural unretouched realistic photo"))

media_bases(P)

KEEP = ("Keep each person's face, hairstyle, skin tone, body shape and identity exactly as in their reference image. "
        "Natural realistic photo, no text, no phone or app interface visible.")

def outfit(p):
    g = p["genero"]
    c = R.sample(T.COLORES, 2)
    abajo = [x for x in T.ABAJO if g != "m" or ("skirt" not in x and "leggings" not in x)]
    return f"a {c[0]} {R.choice(T.ARRIBA_F if g == 'f' else T.ARRIBA_M)} and {c[1]} {R.choice(abajo)}"

def con_persona(p, texto, otros=(), ropa_nueva=True):
    """Prompt + refs para Qwen: image 1 = p, image 2.. = otros. Ropa y expresión explícitas para que no copie las de la base."""
    gente = [p, *otros]
    quien = " and ".join(ref_txt(i, x if len(gente) > 1 else None) for i, x in enumerate(gente, 1))
    ropa = (" " + " ".join(f"{ref_txt(i, x if len(gente) > 1 else None).capitalize()} wears {outfit(x)} (not the clothes from the reference), expression: {R.choice(T.EXPRESION)}."
                           for i, x in enumerate(gente, 1))) if ropa_nueva else ""
    return f"{texto.replace('{quien}', quien)}.{ropa} {KEEP}", [BASE[x["username"]] for x in gente]

def media_perfiles(gente):
    for p in gente:
        pr, refs = con_persona(p, f"Head and shoulders portrait photo of {{quien}} in front of {R.choice(T.FONDO_PERFIL)}, "
                                  f"{R.choice(T.LUZ)}, shallow depth of field, square photo")
        MEDIA["perfiles"].append(dict(id=mid("pf"), usuario=p["username"], modelo="qwen", width=1024, height=1024, prompt=pr, refs=refs))

media_perfiles(P)
for e in EMPRESAS:
    MEDIA["perfiles"].append(dict(id=mid("pf"), usuario=e["username"], modelo="ming", width=1024, height=1024, refs=[],
        prompt=f"Minimal flat vector logo for a {e['rubro']} brand called \"{e['nombre']}\", centered on solid background, {T.AD_ESTILO.get(e['rubro'], 'clean modern style')}, crisp typography, app icon style",
        negative="photo, clutter, misspelled text, gradient noise"))

def actividad(p):
    if p["famoso"]:
        return R.randint(8, 12), R.randint(3, 5), R.randint(2, 4)
    if p["edad"] > 70:
        return R.randint(0, 2), 0, R.choice([0, 0, 1])
    return R.choices([0, 1, 2, 3, 4, 6], [8, 20, 25, 20, 15, 12])[0], (1 if R.random() < 0.22 else 0), R.choices([0, 1, 2, 3], [55, 25, 12, 8])[0]

def sin_persona(p, interes):
    """~60% de los posts no muestran a la persona: memes, comida, lugares, objetos, mascotas, texto. None = foto con persona."""
    tipo = R.choices(["persona", "meme", "comida", "lugar", "objeto", "mascota", "texto"], [40, 14, 13, 14, 9, 6, 4])[0]
    if tipo == "meme":
        escena, arriba, abajo = R.choice(T.MEMES)
        return (f"Internet meme image: photo of {escena}, bold white Impact font with black outline, top text \"{arriba}\", bottom text \"{abajo}\", "
                "slightly low quality reposted meme look, square crop", R.choice(["JAJAJA", "literal yo", "no puedo 😂", "me siento atacado/a", "😭😭", "posta"]))
    if tipo == "texto":
        t = R.choice(T.TEXTO_POST)
        return f"Instagram text-only post: the phrase \"{t}\" in clean centered lowercase typography on a soft pastel gradient background, minimal, 4:5", t
    if tipo == "objeto" and interes in T.OBJETOS:
        return (f"Aesthetic smartphone photo of {T.OBJETOS[interes]}, no people, natural window light, {ciudad_en(p)}, realistic, 4:5",
                R.choice(T.ESCENA.get(interes, ("", T.CAPTIONS_GEN))[1] + T.CAPTIONS_GEN))
    pool = {"comida": T.COMIDA, "lugar": T.LUGAR, "mascota": T.MASCOTA}.get(tipo)
    if pool:
        escena, caps = R.choice(pool)
        return f"Amateur photo taken with a phone camera, no people, no phone visible in frame: {escena}, realistic, natural colors, authentic amateur composition, 4:5", R.choice(caps)
    return None

def media_personas(gente):
    for p in gente:
        n_posts, n_reels, n_stories = actividad(p)
        acomp = [o for r, o in vecinos(p["id"], {"mejores_amigos", "novios", "casados", "hermanos", "amigos"})]
        for _ in range(n_posts):
            interes = R.choice(p["intereses"])
            escena, caps = T.ESCENA.get(interes, ("in their neighborhood on a sunny afternoon", T.CAPTIONS_GEN))
            con = R.choice(acomp) if acomp and R.random() < 0.3 else None
            caption = R.choice(caps + T.CAPTIONS_GEN)
            if con:
                caption += f" con @{con['username']}"
            tags = [interes.replace(" ", "").lower()] + R.sample(["domingo", "argentina", "vida", "amigos", "finde", ciudad_en(p).replace(" ", "").lower()], 2)
            caption += "\n" + " ".join("#" + re.sub(r"[^\wáéíóúñ]", "", t) for t in tags)
            coms, likes = comentarios_para(p)
            carrusel = R.random() < 0.15
            prompt, refs = con_persona(p, f"Candid amateur photo of {{quien}} {escena}, {ciudad_en(p)}, Argentina, {R.choice(T.LUZ)}, {R.choice(T.VISTAS)}, 4:5", [con] if con else [])
            alt = sin_persona(p, interes)
            if alt:  # sin persona: Ming, sin carrusel ni mención
                prompt, caption, refs = alt[0], alt[1] + "\n" + caption.rsplit("\n", 1)[-1], []
                carrusel, con = False, None
            id_ = mid("po")
            MEDIA["posts"].append(dict(id=id_, usuario=p["username"], modelo="qwen" if refs else "ming", width=1024, height=1280,
                prompt=prompt, refs=refs,
                # carrusel: la foto principal es la única referencia (con las bases de estudio copiaba el fondo gris y duplicaba personas)
            prompts_extra=[f"Re-photograph the exact same scene as image 1 (same people, clothes, place and lighting) with the camera moved to a clearly different position and framing: {v}. "
                           "Keep every person's face, hair, skin tone, clothes and body exactly as in image 1. Do not add, remove or duplicate people. "
                           "Natural realistic photo, no text, no phone or app interface visible."
                           for v in R.sample(T.VISTAS, R.randint(1, 3))] if carrusel else [],
            refs_extra=[id_],
            caption=caption, menciones=[con["username"]] if con else [], comentarios=coms, likes=likes,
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
            portada, refs = con_persona(p, f"Vertical 9:16 still frame of {{quien}} {escena}, {ciudad_en(p)}, vivid, handheld phone video look")
            MEDIA["reels"].append(dict(id=mid("re"), usuario=p["username"], modelo_portada="qwen", modelo_video=R.choice(["ltx", "minimax"]),
                width=768, height=1344, duracion_seg=dur, fps=24, prompt_portada=portada, refs=refs,
                prompt_video=f"Vertical handheld phone video. The person is {escena}. The camera slowly pushes in and sways naturally as they move; "
                             f"{R.choice(['they laugh and look at the camera', 'they gesture energetically', 'they turn around and wave', 'they focus intensely'])}. "
                             f"Realistic motion, natural lighting, {dur} seconds.",
                negative=NEG + ", static, morphing, flicker",
                caption=R.choice(caps + T.CAPTIONS_GEN) + " 🎬", comentarios=coms, likes=likes, dias_atras=round(R.uniform(0.2, 120), 2)))
        besties = {o["username"] for r, o in vecinos(p["id"], {"mejores_amigos", "novios", "casados"})}
        for _ in range(n_stories):
            interes = R.choice(p["intereses"])
            escena, caps = T.ESCENA.get(interes, ("at home", T.CAPTIONS_GEN))
            selfie = R.random() < 0.3
            meme = not selfie and R.random() < 0.25
            refs = []
            if meme:
                m_esc, arriba, abajo = R.choice(T.MEMES)
                prompt = f"Vertical 9:16 image resharing a meme: photo of {m_esc} with bold Impact text \"{arriba}\" and \"{abajo}\", centered on a dark background"
            elif selfie:
                prompt, refs = con_persona(p, f"Vertical 9:16 front-camera selfie of {{quien}} {escena}, {ciudad_en(p)}, arm's length, {R.choice(T.LUZ)}")
            else:
                prompt = (f"Vertical 9:16 point-of-view phone photo, no people visible, {escena.split(',')[0].replace('playing', 'scene of').replace('doing', 'scene of')}, "
                          f"{ciudad_en(p)}, casual snapshot, realistic, no phone or app interface visible")
            MEDIA["stories"].append(dict(id=mid("st"), usuario=p["username"], modelo="qwen" if refs else "ming", width=768, height=1344, prompt=prompt, refs=refs,
                texto=R.choice([None, None, R.choice(caps), R.choice(["buen día ☀️", "😴", "otro día más", "adivinen dónde estoy", "no puedo más 😂"])]),
                solo_mejores_amigos=bool(besties) and R.random() < 0.2, horas_atras=round(R.uniform(0.2, 20), 2),
                vistas=(lambda pool: sorted(R.sample(pool, k=min(15, len(pool)))))(sorted(besties | {o["username"] for r, o in vecinos(p["id"], {"amigos", "crush", "fan", "ex_pareja"})}))))

media_personas(P)

# álbumes de viaje: grupos de 3-5 amigos, un lugar base (Ming) y varias fotos con distintos ángulos y combinaciones (Qwen)
usados = set()
LUZ_AFUERA = [x for x in T.LUZ if not any(w in x for w in ('indoor', 'window', 'night', 'neon'))]
def media_albumes(gente, tope, viajes=T.VIAJES):
    for p in R.sample(gente, len(gente)):
        if len(MEDIA["albumes"]) >= tope or p["username"] in usados or p["edad"] > 70:
            continue
        amigos = [o for r, o in vecinos(p["id"], {"mejores_amigos", "amigos"}) if o["username"] not in usados and o["edad"] <= 70]
        if len(amigos) < 2:
            continue
        grupo = [p] + R.sample(amigos, min(len(amigos), R.randint(2, 4)))
        usados.update(x["username"] for x in grupo)
        lugar, titulo, acciones = R.choice(viajes)
        id_lugar = mid("lu")
        MEDIA["bases"].append(dict(id=id_lugar, usuario=None, modelo="ming", width=1280, height=960, refs=[],
            prompt=f"Wide travel photo of {lugar}, no people, {'night' if 'night' in lugar else R.choice(LUZ_AFUERA)}, realistic, natural colors, taken with a phone"))
        fotos = []
        for n in range(R.randint(5, 8)):
            sub = grupo if n % 3 == 0 else R.sample(grupo, R.randint(1, len(grupo)))
            quien = ", ".join(ref_txt(i + 2, x) for i, x in enumerate(sub))
            fotos.append(dict(id=mid("ai"), usuario=R.choice([x for x in grupo if x not in sub] or grupo)["username"], modelo="qwen", width=1024, height=1280,
                refs=[id_lugar] + [BASE[x["username"]] for x in sub],
                prompt=f"Candid vacation photo at the place shown in image 1 ({lugar}), seen from a different viewpoint. {quien} {R.choice(acciones)}. "
                       f"{R.choice(T.VISTAS)}, {'night lighting' if 'night' in lugar else R.choice(LUZ_AFUERA)}. "
                       + " ".join(f"{ref_txt(i + 2, x).capitalize()} wears {outfit(x)}, expression: {R.choice(T.EXPRESION)}." for i, x in enumerate(sub)) + f" {KEEP}",
                descripcion=R.choice([None, None, "jajaja", "😍", "qué día", "esta es la mejor", "la foto del año", "no se suben sin mi permiso"])))
        MEDIA["albumes"].append(dict(id=mid("al"), creador=p["username"], miembros=[x["username"] for x in grupo], titulo=titulo,
            descripcion=f"{titulo} con {', '.join(x['nombre'].split()[0] for x in grupo[1:])}", dias_atras=round(R.uniform(5, 200), 2), fotos=fotos))

media_albumes(P, 40)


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
    prompt, refs = con_persona(p, f"Sponsored lifestyle photo of {{quien}} posing with \"{prod}\" by {e['nombre']}, product clearly visible, {T.AD_ESTILO.get(e['rubro'], '')}, glossy, 4:5")
    MEDIA["publicidades"].append(dict(id=mid("ad"), usuario=u, tipo="foto", modelo="qwen", width=1024, height=1280, patrocinador=e["username"],
        prompt=prompt, refs=refs,
        caption=f"{R.choice(['Les presento mi nuevo favorito', 'No saben lo que es esto', 'Por fin puedo contarles', 'Mi secreto revelado'])}: {prod} 🤍 gracias @{e['username']} #publicidad #ad",
        menciones=[e["username"]], comentarios=coms + [dict(usuario=R.choice(P)["username"], texto=R.choice(['es canje 🙄', 'cuánto te pagaron?', 'lo quiero!!']))],
        likes=likes, dias_atras=round(R.uniform(0.5, 40), 2)))

# adolescentes al final: ids nuevos después de todo lo existente
if TEENS:
    P.extend(TEENS)
    BY_ID.update(TEEN_BY_ID)
    BY_USER.update({p["username"]: p for p in TEENS})
    for r in RELS_TEEN:
        RELS.append(r)
        REL_IDX.setdefault(r["a"], []).append(r)
        REL_IDX.setdefault(r["b"], []).append(r)
    media_bases(TEENS)
    media_perfiles(TEENS)
    media_personas(TEENS)
    media_albumes(TEENS, len(MEDIA["albumes"]) + 15, T.VIAJES_TEEN)

(DATA / "media_manifest.json").write_text(json.dumps(MEDIA, ensure_ascii=False, indent=1), encoding="utf-8")
tot = {k: len(v) for k, v in MEDIA.items()}
print(f"SQL: {len(P) + len(EMPRESAS)} usuarios · {len(filas_seg)} follows · {len(mejores)} mejores amigos · {len(BLOQUEOS)} bloqueos · "
      f"{len(convs)} conversaciones · {len(msgs)} mensajes")
print("media:", tot, "· imágenes a generar ≈", tot["bases"] + tot["perfiles"] + tot["posts"] + sum(len(x["prompts_extra"]) for x in MEDIA["posts"]) + tot["stories"] + tot["reels"] + tot["publicidades"] + sum(len(a["fotos"]) for a in MEDIA["albumes"]),
      "· videos ≈", tot["reels"] + sum(1 for x in MEDIA["publicidades"] if x["tipo"] == "reel"))
