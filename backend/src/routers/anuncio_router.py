"""EXTRA: anuncios en el feed."""
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.db.connection import get_db
from src.db.models.guardado_model import Anuncio
from src.db.models.usuario_model import Usuario
from src.middlewares.auth_middleware import get_current_user
from src.utils.errors import NotFoundError

router = APIRouter(tags=["anuncios"])


class AnuncioDTO(BaseModel):
    id: int
    anunciante: str
    logo: str | None
    url_imagen: str
    titulo: str
    texto: str | None
    cta: str
    url_destino: str


@router.get("/anuncios", response_model=list[AnuncioDTO])
def anuncios(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db),
             actual: Usuario = Depends(get_current_user)):
    """Anuncios activos que no oculté."""
    filas = db.execute(text(
        """SELECT a.id, a.anunciante, a.logo, a.url_imagen, a.titulo, a.texto, a.cta, a.url_destino
           FROM anuncio a
           WHERE a.activo AND NOT EXISTS (SELECT 1 FROM anuncio_oculto o
                                          WHERE o.anuncio_id = a.id AND o.usuario_id = :yo)
           ORDER BY a.id LIMIT :limit"""), {"yo": actual.id, "limit": limit}).mappings().all()
    return [AnuncioDTO(**f) for f in filas]


@router.post("/anuncios/{anuncio_id}/ocultar", status_code=status.HTTP_204_NO_CONTENT)
def ocultar(anuncio_id: int, db: Session = Depends(get_db), actual: Usuario = Depends(get_current_user)):
    if db.get(Anuncio, anuncio_id) is None:
        raise NotFoundError("Anuncio no encontrado")
    db.execute(text("INSERT INTO anuncio_oculto (usuario_id, anuncio_id) VALUES (:u, :a) ON CONFLICT DO NOTHING"),
               {"u": actual.id, "a": anuncio_id})
    db.commit()
