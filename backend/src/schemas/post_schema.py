from typing import Literal

from pydantic import BaseModel, Field, model_validator

from src.schemas.tipos import UrlMedia, validar_adjunto


class CreatePostSchema(BaseModel):
    tipo: Literal["foto", "reel"] = "foto"
    url_imagen: UrlMedia
    url_video: UrlMedia | None = None
    imagenes_extra: list[UrlMedia] = Field(default_factory=list, max_length=9)  # carrusel: hasta 10 fotos en total
    duracion_seg: int | None = Field(default=None, gt=0, le=3600)
    descripcion: str | None = Field(default=None, max_length=2200)

    @model_validator(mode="after")
    def validar_reel(self):
        if self.tipo == "reel" and not self.url_video:
            raise ValueError("Un reel necesita url_video")
        if self.tipo == "foto" and (self.url_video or self.duracion_seg):
            raise ValueError("url_video y duracion_seg son solo para reels")
        if self.tipo == "reel" and self.imagenes_extra:
            raise ValueError("Un reel no puede tener varias imágenes")
        return self


class UpdatePostSchema(BaseModel):
    """Solo se edita la descripción (la imagen/video no cambia, como en Instagram)."""
    descripcion: str | None = Field(max_length=2200)  # obligatorio (null la borra): {} no la pisa


MediaTipo = Literal["imagen", "gif", "sticker"]


class CreateComentarioSchema(BaseModel):
    """Texto y/o adjunto (imagen, gif o sticker; en sticker media_url es el emoji).
    respuesta_a: id de otro comentario del mismo post (o item de álbum)."""
    texto: str = Field(default="", max_length=300)
    respuesta_a: int | None = None
    media_url: str | None = Field(default=None, min_length=1, max_length=2048)
    media_tipo: MediaTipo | None = None

    @model_validator(mode="after")
    def contenido(self):
        self.media_url = validar_adjunto(self.media_url, self.media_tipo)
        if "\x00" in self.texto:
            raise ValueError("El texto no puede contener caracteres NUL")
        self.texto = self.texto.strip()
        if not self.texto and self.media_url is None:
            raise ValueError("El comentario no puede estar vacío")
        return self


class UpdateComentarioSchema(BaseModel):
    """Editar solo cambia el texto."""
    texto: str = Field(min_length=1, max_length=300)

    @model_validator(mode="after")
    def no_vacio(self):
        if not self.texto.strip():
            raise ValueError("El comentario no puede estar vacío")
        self.texto = self.texto.strip()
        return self
