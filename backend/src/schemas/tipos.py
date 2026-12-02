"""Tipos de entrada compartidos por los schemas."""
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import AfterValidator, Field


def _validar_url(url: str) -> str:
    """Solo http(s) o rutas sin esquema (p. ej. /media/...): evita javascript:, data:, etc. (XSS)."""
    url = url.strip()
    esquema = urlsplit(url).scheme.lower()
    if esquema not in ("", "http", "https") or any(ord(c) < 32 for c in url):
        raise ValueError("La URL tiene que ser http(s) o una ruta del servidor")
    return url


UrlMedia = Annotated[str, Field(min_length=1, max_length=2048), AfterValidator(_validar_url)]


def validar_adjunto(media_url: str | None, media_tipo: str | None) -> str | None:
    """Adjunto de comentarios y mensajes: imagen/gif = URL http(s) o del servidor; sticker = emoji corto."""
    if (media_url is None) != (media_tipo is None):
        raise ValueError("media_url y media_tipo van juntos")
    if media_url is None:
        return None
    if media_tipo == "sticker":
        media_url = media_url.strip()
        if not media_url or len(media_url) > 16 or any(ord(c) < 32 for c in media_url):
            raise ValueError("Un sticker es un emoji")
        return media_url
    return _validar_url(media_url)
