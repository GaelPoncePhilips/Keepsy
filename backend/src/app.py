import mimetypes
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import src.db.models  # noqa: F401  registra todos los modelos
from src.config.env import settings
from src.middlewares.error_middleware import app_error_handler, unhandled_error_handler
from src.routers import (
    album_social_router, anuncio_router, auth_router, extra_router, gif_router, media_router, notificacion_router,
    post_router, repost_router, seguidor_router, social_router, story_router, usuario_router,
)
from src.utils.errors import AppError

app = FastAPI(title="Instagram API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(Exception, unhandled_error_handler)

for r in (auth_router, usuario_router, seguidor_router, social_router, post_router, story_router,
          extra_router, album_social_router, media_router, notificacion_router, repost_router,
          anuncio_router, gif_router):
    app.include_router(r.router, prefix="/api")

if settings.DEV_MODE:
    from src.routers import dev_router
    app.include_router(dev_router.router, prefix="/api")

# Windows no siempre trae estos tipos en el registro: sin esto /media/*.webp sale como octet-stream.
for _tipo, _ext in (("image/webp", ".webp"), ("video/webm", ".webm"), ("video/mp4", ".mp4"), ("video/quicktime", ".mov")):
    mimetypes.add_type(_tipo, _ext)

Path(settings.MEDIA_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=settings.MEDIA_DIR), name="media")


@app.get("/health")
def health():
    return {"status": "ok"}
