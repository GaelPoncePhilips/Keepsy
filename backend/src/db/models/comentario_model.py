from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.sql import func

from src.db.connection import Base


class Comentario(Base):
    __tablename__ = "comentario"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("post.id", ondelete="CASCADE"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False)
    texto = Column(String(300), nullable=False, server_default="")
    fecha = Column(DateTime, nullable=False, server_default=func.now())
    fecha_edicion = Column(DateTime)  # EXTRA
    respuesta_a = Column(Integer, ForeignKey("comentario.id", ondelete="CASCADE"))  # EXTRA
    media_url = Column(String)  # EXTRA: imagen o gif; en sticker es el emoji
    media_tipo = Column(String(10))  # 'imagen' | 'gif' | 'sticker'
