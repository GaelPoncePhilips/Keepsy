"""SOLO ENTORNO DE PRUEBAS (DEV_MODE=true): cambiar de cuenta sin contraseña, borrar cualquier cosa y traer la base de producción.

No se monta en producción (ver app.py). Los borrados son físicos (DELETE), no lógicos.
"""
import subprocess

from fastapi import APIRouter, Depends, Response
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.config.env import settings
from src.db.connection import get_db
from src.dtos.auth_dto import TokenDTO
from src.repositories.usuario_repository import UsuarioRepository
from src.services.auth_service import AuthService
from src.utils.errors import BadRequestError, NotFoundError

router = APIRouter(prefix="/dev", tags=["dev"])

_TABLAS = {"posts": "post", "comentarios": "comentario", "stories": "story", "albums": "album", "destacadas": "destacada"}


@router.get("/usuarios")
def usuarios(db: Session = Depends(get_db)):
    filas = db.execute(text(
        "SELECT id, username, nombre, es_privada FROM usuario WHERE eliminado_en IS NULL ORDER BY username")).mappings().all()
    return [dict(f) for f in filas]


@router.post("/login-as/{usuario_id}", response_model=TokenDTO)
def login_as(usuario_id: int, response: Response, db: Session = Depends(get_db)):
    from src.routers.auth_router import set_cookies
    if UsuarioRepository(db).buscar_activo(usuario_id) is None:
        raise NotFoundError("Usuario no encontrado")
    return set_cookies(response, AuthService(db)._emitir(usuario_id))


@router.delete("/usuarios/{usuario_id}", status_code=204)
def borrar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    _borrar(db, "usuario", usuario_id)


@router.delete("/{tipo}/{id}", status_code=204)
def borrar(tipo: str, id: int, db: Session = Depends(get_db)):
    if tipo not in _TABLAS:
        raise NotFoundError("Tipo desconocido")
    _borrar(db, _TABLAS[tipo], id)


def _borrar(db: Session, tabla: str, id: int) -> None:
    try:
        r = db.execute(text(f"DELETE FROM {tabla} WHERE id = :id"), {"id": id})  # tabla sale de una lista fija
        db.commit()
    except Exception as e:  # FK sin cascada, etc.
        db.rollback()
        raise BadRequestError(f"No se pudo borrar: {str(e.__cause__ or e)[:160]}")
    if r.rowcount == 0:
        raise NotFoundError("No existe")


@router.post("/pull")
def pull():
    """Reemplaza la base de pruebas por una copia de la de producción (borra todo lo que hubiera en la de pruebas)."""
    if not settings.PULL_SCRIPT:
        raise BadRequestError("PULL_SCRIPT no está configurado")
    r = subprocess.run(["bash", settings.PULL_SCRIPT], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise BadRequestError(f"Falló el pull: {(r.stderr or r.stdout)[-300:]}")
    return {"ok": True}


@router.get("/config")
def config():
    return {"dev_mode": True}
