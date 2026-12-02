"""DTOs de las features EXTRA: destacadas, álbumes y DMs."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from src.dtos.story_dto import StoryDTO
from src.dtos.usuario_dto import UsuarioResumenDTO


# ---------- Destacadas
class DestacadaDTO(BaseModel):
    id: int
    usuario_id: int
    titulo: str
    portada_url: str | None
    orden: int
    stories: list[StoryDTO]


# ---------- Álbumes
class AlbumMiembroDTO(UsuarioResumenDTO):
    rol: str
    estado: str


class AlbumDTO(BaseModel):
    id: int
    creador_id: int
    titulo: str
    descripcion: str | None
    portada_url: str | None
    fecha_creacion: datetime
    miembros: list[AlbumMiembroDTO]


class AlbumItemDTO(BaseModel):
    id: int
    album_id: int
    usuario_id: int
    url_imagen: str
    descripcion: str | None
    fecha: datetime
    tipo: str = "foto"
    url_video: str | None = None
    cantidad_likes: int = 0
    me_gusta: bool = False
    cantidad_comentarios: int = 0

    model_config = {"from_attributes": True}


# ---------- DMs
class ReaccionDTO(BaseModel):
    usuario_id: int
    emoji: str


class RespuestaDTO(BaseModel):
    """Mensaje citado al responder (para pintar la cita sin otra llamada)."""
    id: int
    emisor_id: int
    texto: str | None
    tiene_post: bool = False
    tiene_story: bool = False
    media_tipo: str | None = None  # 'imagen' | 'gif' | 'sticker' si el citado tenía adjunto
    tiene_album: bool = False


class MensajeDTO(BaseModel):
    id: int
    conversacion_id: int
    emisor_id: int
    texto: str | None
    post_id: int | None
    story_id: int | None = None
    story_url_imagen: str | None = None
    story_usuario_id: int | None = None
    fecha: datetime
    respuesta_a: RespuestaDTO | None = None  # null si no responde a nadie o el citado se eliminó
    editado_en: datetime | None = None
    media_url: str | None = None  # imagen o gif; en sticker es el emoji
    media_tipo: Literal["imagen", "gif", "sticker"] | None = None
    album_id: int | None = None  # invitación a un álbum
    reacciones: list[ReaccionDTO] = []
    # Solo en mis mensajes: 'enviado' | 'recibido' (todos abrieron su bandeja/chat) | 'leido' (todos lo vieron)
    estado: Literal["enviado", "recibido", "leido"] | None = None

    model_config = {"from_attributes": True}


class ConversacionDTO(BaseModel):
    id: int
    es_grupal: bool
    nombre: str | None
    estado: str  # mi estado: 'solicitud' | 'aceptada'
    participantes: list[UsuarioResumenDTO]
    ultimo_mensaje: MensajeDTO | None
    no_leidos: int
