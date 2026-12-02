from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.orm import Session

from src.config.env import settings

from src.db.connection import get_db
from src.db.models.usuario_model import Usuario
from src.dtos.auth_dto import LoginDTO, TokenDTO
from src.dtos.usuario_dto import UsuarioResponseDTO
from src.mappers.usuario_mapper import to_usuario_response
from src.middlewares.auth_middleware import get_current_user, verificar_dueno
from src.schemas.auth_schema import (BorrarCuentaSchema, CambiarPasswordSchema, LoginSchema, RefreshSchema)
from src.services.auth_service import AuthService
from src.utils.errors import UnauthorizedError

router = APIRouter(tags=["auth"])

# La sesión viaja en cookies httpOnly (el JS del cliente no puede leer los tokens) y también en el body,
# así los clientes que usan el header Authorization: Bearer siguen funcionando.
ACCESS_COOKIE = "keepsy_access"
REFRESH_COOKIE = "keepsy_refresh"
REFRESH_PATH = "/api/auth"  # el refresh token solo viaja a /api/auth/*


def _opciones_cookie() -> dict:
    return {"httponly": True, "samesite": settings.COOKIE_SAMESITE, "secure": settings.COOKIE_SECURE}


def set_cookies(response: Response, tokens: TokenDTO) -> TokenDTO:
    response.set_cookie(ACCESS_COOKIE, tokens.access_token, max_age=settings.ACCESS_TOKEN_MINUTOS * 60,
                        path="/", **_opciones_cookie())
    response.set_cookie(REFRESH_COOKIE, tokens.refresh_token, max_age=settings.REFRESH_TOKEN_DIAS * 86400,
                        path=REFRESH_PATH, **_opciones_cookie())
    return tokens


def borrar_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE, path="/", **_opciones_cookie())
    response.delete_cookie(REFRESH_COOKIE, path=REFRESH_PATH, **_opciones_cookie())


def _refresh_token(payload: RefreshSchema | None, cookie: str | None) -> str | None:
    return (payload.refresh_token if payload else None) or cookie


@router.post("/auth/login", response_model=TokenDTO)
def login(payload: LoginSchema, response: Response, db: Session = Depends(get_db)):
    return set_cookies(response, AuthService(db).login(LoginDTO(**payload.model_dump())))


@router.post("/auth/refresh", response_model=TokenDTO)
def refresh(response: Response, payload: RefreshSchema | None = None, db: Session = Depends(get_db),
            keepsy_refresh: str | None = Cookie(default=None)):
    """Cambia un refresh token (body o cookie) por un access token nuevo y un refresh token nuevo (rotación)."""
    token = _refresh_token(payload, keepsy_refresh)
    if not token:
        raise UnauthorizedError("Falta el refresh token")
    return set_cookies(response, AuthService(db).refresh(token))


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, payload: RefreshSchema | None = None, db: Session = Depends(get_db),
           keepsy_refresh: str | None = Cookie(default=None)):
    token = _refresh_token(payload, keepsy_refresh)
    if token:
        AuthService(db).logout(token)
    borrar_cookies(response)


@router.get("/auth/me", response_model=UsuarioResponseDTO)
def me(actual: Usuario = Depends(get_current_user)):
    return to_usuario_response(actual)


@router.patch("/usuarios/{usuario_id}/password", response_model=TokenDTO, tags=["usuarios"])
def cambiar_password(usuario_id: int, payload: CambiarPasswordSchema, response: Response,
                     db: Session = Depends(get_db), actual: Usuario = Depends(get_current_user)):
    """Cierra las demás sesiones y devuelve tokens nuevos para la sesión actual."""
    verificar_dueno(usuario_id, actual)
    return set_cookies(response, AuthService(db).cambiar_password(actual, payload.actual, payload.nueva))


@router.delete("/usuarios/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["usuarios"])
def borrar_cuenta(usuario_id: int, payload: BorrarCuentaSchema, response: Response,
                  db: Session = Depends(get_db), actual: Usuario = Depends(get_current_user)):
    verificar_dueno(usuario_id, actual)
    AuthService(db).borrar_cuenta(actual, payload.password)
    borrar_cookies(response)
