from fastapi import Cookie, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.db.connection import get_db
from src.db.models.usuario_model import Usuario
from src.repositories.usuario_repository import UsuarioRepository
from src.utils.errors import ForbiddenError, UnauthorizedError
from src.utils.jwt import decode_token

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credenciales: HTTPAuthorizationCredentials | None = Depends(_bearer),
    keepsy_access: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> Usuario:
    """Acepta el header Authorization: Bearer <token> o la cookie httpOnly keepsy_access."""
    if credenciales is not None and credenciales.credentials.strip():
        token = credenciales.credentials.strip()
    elif keepsy_access:
        token = keepsy_access
    else:
        raise UnauthorizedError("Falta el header Authorization: Bearer <token>")

    payload = decode_token(token)
    try:
        usuario_id = int(payload.get("sub"))
        tv = int(payload.get("tv", 0))  # tokens sin claim = versión 0
    except (TypeError, ValueError):
        raise UnauthorizedError("Token inválido")

    usuario = UsuarioRepository(db).buscar_activo(usuario_id)
    if usuario is None:
        raise UnauthorizedError("El usuario ya no existe")
    if tv != (usuario.token_version or 0):
        raise UnauthorizedError("La sesión fue cerrada")
    return usuario


def verificar_dueno(usuario_id: int, actual: Usuario) -> None:
    """Para rutas /usuarios/{id}/... que solo puede usar el propio dueño."""
    if actual.id != usuario_id:
        raise ForbiddenError("Solo el dueño de la cuenta puede hacer esto")
