"""Login, refresh tokens con rotación, cambio de contraseña y borrado lógico de la cuenta.

Rotación: cada /auth/refresh revoca el token usado y entrega uno nuevo de la misma "familia".
Si alguien presenta un token ya revocado (posible robo), se revoca toda la familia.
"""
import hashlib
import secrets
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.config.env import settings
from src.db.models.notificacion_model import PasswordReset
from src.db.models.usuario_model import Usuario
from src.dtos.auth_dto import LoginDTO, TokenDTO
from src.repositories.refresh_token_repository import RefreshTokenRepository
from src.repositories.usuario_repository import UsuarioRepository
from src.utils.errors import BadRequestError, UnauthorizedError
from src.utils.hash import hash_password, verify_password
from src.utils.jwt import create_access_token
from src.utils.mail import enviar


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UsuarioRepository(db)
        self.tokens = RefreshTokenRepository(db)

    def _emitir(self, usuario_id: int, familia=None) -> TokenDTO:
        tv = self.db.query(Usuario.token_version).filter(Usuario.id == usuario_id).scalar() or 0
        return TokenDTO(
            access_token=create_access_token({"sub": str(usuario_id), "tv": tv}),
            refresh_token=self.tokens.emitir(usuario_id, settings.REFRESH_TOKEN_DIAS, familia),
            expira_en_segundos=settings.ACCESS_TOKEN_MINUTOS * 60,
        )

    def login(self, dto: LoginDTO) -> TokenDTO:
        usuario = self.repo.buscar_por_email(dto.email)
        if not usuario or usuario.eliminado_en is not None or not verify_password(dto.password, usuario.password_hash):
            raise UnauthorizedError("Email o contraseña incorrectos")
        return self._emitir(usuario.id)

    def refresh(self, token: str) -> TokenDTO:
        rt = self.tokens.buscar(token)
        if rt is None:
            raise UnauthorizedError("Refresh token inválido")
        if rt.revocado_en is not None:
            self.tokens.revocar_familia(rt.familia)  # reuso: alguien más lo tiene
            raise UnauthorizedError("Refresh token revocado")
        # Hora de la base: el proceso puede estar en otra zona horaria que Postgres (NAS -03, contenedor UTC).
        ahora = self.db.scalar(select(func.localtimestamp()))
        if rt.expira_en <= ahora or self.repo.buscar_activo(rt.usuario_id) is None:
            raise UnauthorizedError("Refresh token vencido")
        self.tokens.revocar(rt)
        return self._emitir(rt.usuario_id, rt.familia)

    def logout(self, token: str) -> None:
        rt = self.tokens.buscar(token)
        if rt is not None:
            self.tokens.revocar_familia(rt.familia)
            # invalida también los access tokens vigentes (claim 'tv'); las otras sesiones renuevan con su refresh
            self.db.query(Usuario).filter(Usuario.id == rt.usuario_id).update(
                {"token_version": Usuario.token_version + 1}, synchronize_session=False)
            self.db.commit()

    def cambiar_password(self, usuario: Usuario, actual: str, nueva: str) -> TokenDTO:
        if not verify_password(actual, usuario.password_hash):
            raise BadRequestError("La contraseña actual no es correcta")
        if actual == nueva:
            raise BadRequestError("La contraseña nueva tiene que ser distinta")
        usuario.password_hash = hash_password(nueva)
        usuario.token_version = (usuario.token_version or 0) + 1  # invalida los access tokens anteriores
        self.db.commit()
        self.tokens.revocar_todos(usuario.id)  # cierra las otras sesiones
        return self._emitir(usuario.id)

    def borrar_cuenta(self, usuario: Usuario, password: str) -> None:
        """Borrado lógico: la cuenta y todo su contenido dejan de verse, pero los datos quedan."""
        if not verify_password(password, usuario.password_hash):
            raise BadRequestError("La contraseña no es correcta")
        usuario.eliminado_en = func.localtimestamp()
        self.db.commit()
        self.tokens.revocar_todos(usuario.id)

    # ---------- recuperar contraseña
    def pedir_recuperacion(self, email: str) -> None:
        """Manda un enlace de un solo uso (1 h). No revela si el email existe."""
        usuario = self.repo.buscar_por_email(email)
        if usuario is None or usuario.eliminado_en is not None:
            return
        token = secrets.token_urlsafe(32)
        self.db.add(PasswordReset(usuario_id=usuario.id, token_hash=hashlib.sha256(token.encode()).hexdigest(),
                                  expira_en=func.localtimestamp() + timedelta(hours=1)))
        self.db.commit()
        enviar(usuario.email, "Recuperá tu contraseña de Keepsy",
               f"Hola {usuario.nombre}, entrá a este enlace para elegir una contraseña nueva (vale 1 hora):\n\n"
               f"{settings.APP_URL.rstrip('/')}/restablecer?token={token}\n\nSi no fuiste vos, ignorá este mensaje.")

    def restablecer_password(self, token: str, nueva: str) -> None:
        pr = self.db.query(PasswordReset).filter(
            PasswordReset.token_hash == hashlib.sha256(token.encode()).hexdigest(),
            PasswordReset.usado_en.is_(None), PasswordReset.expira_en > func.localtimestamp(),
        ).with_for_update().first()
        usuario = self.repo.buscar_activo(pr.usuario_id) if pr else None
        if pr is None or usuario is None:
            raise BadRequestError("El enlace no es válido o ya venció")
        pr.usado_en = func.localtimestamp()
        usuario.password_hash = hash_password(nueva)
        self.db.commit()
        self.tokens.revocar_todos(usuario.id)  # cierra todas las sesiones abiertas
