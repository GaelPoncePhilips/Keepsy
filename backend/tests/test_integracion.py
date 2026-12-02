"""Guardados, respuestas y adjuntos en comentarios y mensajes, invitación a álbum por DM,
GET /conversaciones/{id}, anuncios, relación en listas, sesión en cookies y GIFs."""
from fastapi.testclient import TestClient

from src.app import app
from tests.conftest import sql


def test_guardados(usuarios):
    ana, beto, *_ = usuarios
    p1 = beto.publicar("uno")
    p2 = beto.publicar("dos")
    assert ana.post(f"/posts/{p1}/guardado").status_code == 204
    assert ana.post(f"/posts/{p1}/guardado").status_code == 204  # idempotente
    assert ana.post(f"/posts/{p2}/guardado").status_code == 204
    assert ana.get(f"/posts/{p1}").json()["guardado"] is True
    assert beto.get(f"/posts/{p1}").json()["guardado"] is False
    assert [p["id"] for p in ana.get(f"/usuarios/{ana.id}/guardados").json()] == [p2, p1]
    assert beto.get(f"/usuarios/{ana.id}/guardados").status_code == 403
    assert ana.delete(f"/posts/{p2}/guardado").status_code == 204
    assert [p["id"] for p in ana.get(f"/usuarios/{ana.id}/guardados").json()] == [p1]
    # deja de verse si la cuenta pasa a privada
    beto.patch(f"/usuarios/{beto.id}", {"es_privada": True})
    assert ana.get(f"/usuarios/{ana.id}/guardados").json() == []
    assert ana.post(f"/posts/{p1}/guardado").status_code == 403
    assert ana.post("/posts/999999/guardado").status_code == 404


def test_comentarios_respuestas_y_adjuntos(usuarios):
    ana, beto, caro, _ = usuarios
    p = ana.publicar("post")
    otro = ana.publicar("otro")
    assert beto.post(f"/posts/{p}/comentarios", {}).status_code == 422
    assert beto.post(f"/posts/{p}/comentarios", {"texto": "  "}).status_code == 422
    assert beto.post(f"/posts/{p}/comentarios", {"media_url": "x.gif"}).status_code == 422  # falta media_tipo
    assert beto.post(f"/posts/{p}/comentarios", {"media_url": "javascript:alert(1)", "media_tipo": "gif"}).status_code == 422
    c1 = beto.post(f"/posts/{p}/comentarios", {"texto": "hola"}).json()
    assert c1["respuesta_a"] is None and c1["media_url"] is None
    r = caro.post(f"/posts/{p}/comentarios", {"respuesta_a": c1["id"], "media_url": "😀", "media_tipo": "sticker"})
    assert r.status_code == 201, r.text
    assert r.json()["texto"] == "" and r.json()["respuesta_a"] == c1["id"] and r.json()["media_tipo"] == "sticker"
    assert ana.post(f"/posts/{otro}/comentarios", {"texto": "x", "respuesta_a": c1["id"]}).status_code == 400
    lista = ana.get(f"/posts/{p}/comentarios").json()
    assert lista[1]["media_url"] == "😀" and lista[1]["respuesta_a"] == c1["id"]
    # a beto le llega 'respuesta'; a ana (dueña del post) solo 'comentario'
    assert [n["tipo"] for n in beto.get("/notificaciones").json()] == ["respuesta"]
    assert {n["tipo"] for n in ana.get("/notificaciones").json()} == {"comentario"}
    r = beto.patch(f"/comentarios/{c1['id']}", {"texto": "editado"})
    assert r.status_code == 200 and r.json()["texto"] == "editado"
    assert beto.patch(f"/comentarios/{c1['id']}", {"texto": " "}).status_code == 422
    # borrar el padre borra las respuestas
    beto.delete(f"/comentarios/{c1['id']}")
    assert ana.get(f"/posts/{p}/comentarios").json() == []


def test_mensajes_con_adjuntos_y_conversacion_por_id(usuarios):
    ana, beto, caro, _ = usuarios
    beto.seguir(ana)
    conv = ana.post("/conversaciones", {"participantes": [beto.id]}).json()
    m1 = ana.post(f"/conversaciones/{conv['id']}/mensajes", {"texto": "hola"}).json()
    assert m1["media_url"] is None and m1["album_id"] is None
    r = beto.post(f"/conversaciones/{conv['id']}/mensajes",
                  {"respuesta_a_id": m1["id"], "media_url": "https://g/x.gif", "media_tipo": "gif"})
    assert r.status_code == 201, r.text
    j = r.json()
    assert j["texto"] is None and j["media_tipo"] == "gif" and j["respuesta_a"]["id"] == m1["id"]
    # citar un mensaje con adjunto lo indica
    r = ana.post(f"/conversaciones/{conv['id']}/mensajes", {"texto": "jaja", "respuesta_a_id": j["id"]}).json()
    assert r["respuesta_a"]["media_tipo"] == "gif"
    assert ana.post(f"/conversaciones/{conv['id']}/mensajes", {"media_tipo": "gif"}).status_code == 422
    assert ana.post(f"/conversaciones/{conv['id']}/mensajes", {"texto": "  "}).status_code == 422
    assert ana.post(f"/conversaciones/{conv['id']}/mensajes",
                    {"media_url": "data:text/html,x", "media_tipo": "imagen"}).status_code == 422
    assert ana.post(f"/conversaciones/{conv['id']}/mensajes",
                    {"media_url": "😀", "media_tipo": "sticker"}).status_code == 201
    # GET de una conversación
    r = ana.get(f"/conversaciones/{conv['id']}")
    assert r.status_code == 200 and r.json()["ultimo_mensaje"]["media_url"] == "😀"
    assert r.json()["id"] == conv["id"] and {p["username"] for p in r.json()["participantes"]} == {"ana", "beto"}
    assert caro.get(f"/conversaciones/{conv['id']}").status_code == 404
    assert ana.get("/conversaciones/999999").status_code == 404
    assert ana.get("/conversaciones/solicitudes").status_code == 200
    # un mensaje con adjunto no se edita (no tiene texto)
    assert beto.patch(f"/mensajes/{j['id']}", {"texto": "x"}).status_code == 400


def test_invitacion_album_por_dm(usuarios):
    ana, beto, *_ = usuarios
    beto.seguir(ana)
    album = ana.post("/albums", {"titulo": "Viaje"}).json()
    assert ana.post(f"/albums/{album['id']}/invitaciones", {"usuario_id": beto.id}).status_code == 200
    convs = beto.get("/conversaciones/solicitudes").json() + beto.get("/conversaciones").json()
    assert len(convs) == 1
    msgs = beto.get(f"/conversaciones/{convs[0]['id']}/mensajes").json()
    assert msgs[0]["album_id"] == album["id"] and msgs[0]["texto"] is None and msgs[0]["emisor_id"] == ana.id
    # borrar el álbum borra el mensaje de invitación
    ana.delete(f"/albums/{album['id']}")
    assert beto.get(f"/conversaciones/{convs[0]['id']}/mensajes").json() == []


def test_anuncios(usuarios):
    ana, beto, *_ = usuarios
    ads = ana.get("/anuncios").json()
    assert len(ads) == 4 and set(ads[0]) == {"id", "anunciante", "logo", "url_imagen", "titulo", "texto",
                                              "cta", "url_destino"}
    assert len(ana.get("/anuncios?limit=2").json()) == 2
    assert ana.get("/anuncios?limit=51").status_code == 422
    assert ana.post(f"/anuncios/{ads[0]['id']}/ocultar").status_code == 204
    assert ads[0]["id"] not in [a["id"] for a in ana.get("/anuncios").json()]
    assert len(beto.get("/anuncios").json()) == 4
    assert ana.post("/anuncios/99999/ocultar").status_code == 404
    sql("UPDATE anuncio SET activo = false")
    assert beto.get("/anuncios").json() == []


def test_relacion_en_listas(usuarios):
    ana, beto, caro, dani = usuarios
    caro.patch(f"/usuarios/{caro.id}", {"es_privada": True})
    beto.seguir(ana); caro.seguir(ana); dani.seguir(ana)
    ana.seguir(beto); ana.seguir(caro)
    rel = {u["username"]: u["relacion"] for u in ana.get(f"/usuarios/{ana.id}/seguidores").json()}
    assert rel == {"beto": "siguiendo", "caro": "pendiente", "dani": "ninguna"}
    rel = {u["username"]: u["relacion"] for u in beto.get(f"/usuarios/{ana.id}/seguidores").json()}
    assert rel["beto"] == "yo"
    p = beto.publicar("x")
    ana.post(f"/posts/{p}/like"); dani.post(f"/posts/{p}/like")
    rel = {u["username"]: u["relacion"] for u in ana.get(f"/posts/{p}/likes").json()}
    assert rel == {"ana": "yo", "dani": "ninguna"}
    assert {u["relacion"] for u in ana.get(f"/usuarios/{ana.id}/seguidos").json()} == {"siguiendo"}
    assert ana.get(f"/usuarios/{beto.id}/resumen").json()["relacion"] == "siguiendo"
    assert ana.get("/usuarios", params={"q": "dan"}).json()[0]["relacion"] == "ninguna"


def test_sesion_en_cookies(usuarios):
    ana = usuarios[0]
    c = TestClient(app)
    r = c.post("/api/auth/login", json={"email": "ana@x.com", "password": "secreta123"})
    assert r.status_code == 200 and "access_token" in r.json()
    assert "keepsy_access" in c.cookies and "keepsy_refresh" in c.cookies
    assert "httponly" in r.headers.get("set-cookie", "").lower()
    assert c.get("/api/auth/me").json()["id"] == ana.id  # sin header, con cookie
    viejo = c.cookies.get("keepsy_refresh")
    r = c.post("/api/auth/refresh")  # refresh desde la cookie
    assert r.status_code == 200 and r.json()["refresh_token"] != viejo
    assert c.post("/api/auth/logout").status_code == 204
    assert "keepsy_access" not in c.cookies
    assert c.get("/api/auth/me").status_code == 401
    assert c.post("/api/auth/refresh").status_code == 401
    # cerrar sesión invalida los access tokens vigentes; el refresh de otra sesión sigue sirviendo
    assert ana.get("/auth/me").status_code == 401
    r = ana.c.post("/api/auth/refresh", json={"refresh_token": ana.tokens["refresh_token"]})
    assert r.status_code == 200
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert ana.c.get("/api/auth/me", headers=h).status_code == 200


def test_gifs(usuarios, monkeypatch):
    from src.config.env import settings
    from src.routers import gif_router
    ana = usuarios[0]
    monkeypatch.setattr(settings, "GIPHY_API_KEY", None)
    assert ana.get("/gifs").status_code == 503
    monkeypatch.setattr(settings, "GIPHY_API_KEY", "clave")
    urls = []

    def falso(url):
        urls.append(url)
        return {"data": [{"id": "abc", "title": "Gato", "images": {
            "fixed_height": {"url": "https://g/abc.gif", "width": "200", "height": "150"},
            "fixed_height_small": {"url": "https://g/abc_s.gif"}}}]}
    monkeypatch.setattr(gif_router, "fetch_json", falso)
    r = ana.get("/gifs", params={"q": "gato", "limit": 5})
    assert r.json() == [{"id": "abc", "titulo": "Gato", "url": "https://g/abc.gif",
                         "preview_url": "https://g/abc_s.gif", "ancho": 200, "alto": 150}]
    assert "/search?" in urls[-1] and "lang=es" in urls[-1] and "limit=5" in urls[-1]
    ana.get("/gifs")
    assert "/trending?" in urls[-1]
    assert ana.get("/gifs?limit=51").status_code == 422

    def roto(url):
        raise OSError("caído")
    monkeypatch.setattr(gif_router, "fetch_json", roto)
    assert ana.get("/gifs").status_code == 502
    assert TestClient(app).get("/api/gifs").status_code == 401


def test_comentarios_de_item_con_respuesta_y_sticker(usuarios):
    ana, beto, *_ = usuarios
    beto.seguir(ana)
    a = ana.post("/albums", {"titulo": "Viaje"}).json()["id"]
    i = ana.post(f"/albums/{a}/items", {"url_imagen": "f.jpg"}).json()["id"]
    base = f"/albums/{a}/items/{i}/comentarios"
    c1 = beto.post(base, {"texto": "lindo"}).json()
    r = ana.post(base, {"respuesta_a": c1["id"], "media_url": "😀", "media_tipo": "sticker"})
    assert r.status_code == 201, r.text
    assert r.json()["respuesta_a"] == c1["id"] and r.json()["texto"] == "" and r.json()["media_url"] == "😀"
    assert ana.post(base, {"texto": "x", "respuesta_a": 99999}).status_code == 400
    assert [c["media_tipo"] for c in ana.get(base).json()] == [None, "sticker"]
