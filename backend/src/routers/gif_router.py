"""EXTRA: búsqueda de GIFs (proxy a Giphy, para no exponer la API key)."""
import json
import urllib.parse
import urllib.request

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from src.config.env import settings
from src.db.models.usuario_model import Usuario
from src.middlewares.auth_middleware import get_current_user
from src.utils.errors import AppError

router = APIRouter(tags=["gifs"])
GIPHY = "https://api.giphy.com/v1/gifs"


class GifsNoConfiguradosError(AppError):
    status_code = 503
    message = "GIFs no configurados"


class GiphyError(AppError):
    status_code = 502
    message = "No se pudieron obtener los GIFs"


class GifDTO(BaseModel):
    id: str
    titulo: str
    url: str
    preview_url: str
    ancho: int
    alto: int


def fetch_json(url: str) -> dict:
    """GET a Giphy (separado para poder reemplazarlo en los tests)."""
    with urllib.request.urlopen(url, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))


def _int(v) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _a_dto(g: dict) -> GifDTO | None:
    imgs = g.get("images") or {}
    principal = imgs.get("fixed_height") or imgs.get("original") or {}
    preview = imgs.get("fixed_height_small") or imgs.get("fixed_width_small") or principal
    if not principal.get("url"):
        return None
    return GifDTO(id=str(g.get("id", "")), titulo=g.get("title") or "", url=principal["url"],
                  preview_url=preview.get("url") or principal["url"],
                  ancho=_int(principal.get("width")), alto=_int(principal.get("height")))


@router.get("/gifs", response_model=list[GifDTO])
def gifs(q: str = "", limit: int = Query(24, ge=1, le=50), offset: int = Query(0, ge=0),
         actual: Usuario = Depends(get_current_user)):
    """Busca GIFs (q) o, sin q, devuelve los trending."""
    if not settings.GIPHY_API_KEY:
        raise GifsNoConfiguradosError()
    params = {"api_key": settings.GIPHY_API_KEY, "limit": limit, "offset": offset, "rating": settings.GIPHY_RATING}
    q = q.strip()
    if q:
        params.update(q=q, lang="es")
    url = f"{GIPHY}/{'search' if q else 'trending'}?{urllib.parse.urlencode(params)}"
    try:
        data = fetch_json(url)
    except Exception:
        raise GiphyError()
    if not isinstance(data, dict) or not isinstance(data.get("data") or [], list):
        raise GiphyError()
    try:
        return [d for d in (_a_dto(g) for g in data.get("data") or [] if isinstance(g, dict)) if d is not None]
    except Exception:
        raise GiphyError()
