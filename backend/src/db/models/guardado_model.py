from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.sql import func

from src.db.connection import Base


# EXTRA: posts guardados
class Guardado(Base):
    __tablename__ = "guardados"

    usuario_id = Column(Integer, ForeignKey("usuario.id", ondelete="CASCADE"), primary_key=True)
    post_id = Column(Integer, ForeignKey("post.id", ondelete="CASCADE"), primary_key=True)
    fecha = Column(DateTime, nullable=False, server_default=func.now())


# EXTRA: anuncios del feed
class Anuncio(Base):
    __tablename__ = "anuncio"

    id = Column(Integer, primary_key=True)
    anunciante = Column(String(60), nullable=False)
    logo = Column(String(8))
    url_imagen = Column(String, nullable=False)
    titulo = Column(String(100), nullable=False)
    texto = Column(String(300))
    cta = Column(String(30), nullable=False)
    url_destino = Column(String, nullable=False)
    activo = Column(Boolean, nullable=False, server_default="true")
    fecha_creacion = Column(DateTime, nullable=False, server_default=func.now())


class AnuncioOculto(Base):
    __tablename__ = "anuncio_oculto"

    usuario_id = Column(Integer, ForeignKey("usuario.id", ondelete="CASCADE"), primary_key=True)
    anuncio_id = Column(Integer, ForeignKey("anuncio.id", ondelete="CASCADE"), primary_key=True)
