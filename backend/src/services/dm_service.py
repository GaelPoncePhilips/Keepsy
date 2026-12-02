"""EXTRA: mensajes directos.

- 1 a 1 único por par. Si el destinatario no sigue al emisor, le llega como 'solicitud'.
- Con bloqueo entre cualquier par no se puede crear ni escribir.
- Responder en una conversación la acepta.
- Un mensaje puede responder a otro, recibir una reacción por persona, editarse (solo el texto y solo su autor)
  y mostrar su estado: enviado → recibido (los demás abrieron su bandeja o el chat) → leído.
"""
from collections import defaultdict

from sqlalchemy import func, text
from sqlalchemy.orm import Session

from src.db.models.conversacion_model import Conversacion, ConversacionParticipante, Mensaje, MensajeReaccion
from src.db.models.story_model import Story
from src.dtos.extra_dto import ConversacionDTO, MensajeDTO, ReaccionDTO, RespuestaDTO
from src.dtos.usuario_dto import UsuarioResumenDTO
from src.repositories.seguidor_repository import SeguidorRepository
from src.repositories.usuario_repository import UsuarioRepository
from src.services.post_service import PostService
from src.services.story_service import StoryService
from src.utils.errors import BadRequestError, ForbiddenError, NotFoundError


class DMService:
    def __init__(self, db: Session):
        self.db = db
        self.usuarios = UsuarioRepository(db)
        self.seguidores = SeguidorRepository(db)

    # ---------- helpers
    def _participante(self, conv_id: int, yo: int) -> ConversacionParticipante:
        p = self.db.get(ConversacionParticipante, (conv_id, yo))
        if p is None:
            raise NotFoundError("Conversación no encontrada")
        return p

    def _otros(self, conv_id: int, yo: int) -> list[int]:
        return [uid for (uid,) in self.db.query(ConversacionParticipante.usuario_id).filter(
            ConversacionParticipante.conversacion_id == conv_id,
            ConversacionParticipante.usuario_id != yo)]

    def _mensajes_dto(self, mensajes: list[Mensaje], yo: int) -> list[MensajeDTO]:
        """MensajeDTO con miniatura/autor de la story, mensaje citado, reacciones y estado (una consulta por cada cosa)."""
        ids_story = {m.story_id for m in mensajes if m.story_id is not None}
        stories = {s.id: s for s in self.db.query(Story).filter(Story.id.in_(ids_story)).all()} if ids_story else {}
        ids_resp = {m.respuesta_a_id for m in mensajes if m.respuesta_a_id is not None}
        citados = {c.id: c for c in self.db.query(Mensaje).filter(Mensaje.id.in_(ids_resp)).all()} if ids_resp else {}
        reacciones: dict[int, list[ReaccionDTO]] = defaultdict(list)
        if mensajes:
            for r in self.db.query(MensajeReaccion).filter(
                    MensajeReaccion.mensaje_id.in_([m.id for m in mensajes])).order_by(MensajeReaccion.fecha):
                reacciones[r.mensaje_id].append(ReaccionDTO(usuario_id=r.usuario_id, emoji=r.emoji))
        convs_mias = {m.conversacion_id for m in mensajes if m.emisor_id == yo}
        otros: dict[int, list[ConversacionParticipante]] = defaultdict(list)
        if convs_mias:
            for p in self.db.query(ConversacionParticipante).filter(
                    ConversacionParticipante.conversacion_id.in_(convs_mias), ConversacionParticipante.usuario_id != yo):
                otros[p.conversacion_id].append(p)
        res = []
        for m in mensajes:
            dto = MensajeDTO.model_validate(m)
            st = stories.get(m.story_id) if m.story_id is not None else None
            if st is not None:
                dto.story_url_imagen = st.url_imagen
                dto.story_usuario_id = st.usuario_id
            c = citados.get(m.respuesta_a_id) if m.respuesta_a_id is not None else None
            if c is not None:
                dto.respuesta_a = RespuestaDTO(id=c.id, emisor_id=c.emisor_id, texto=c.texto,
                                               tiene_post=c.post_id is not None, tiene_story=c.story_id is not None,
                                               media_tipo=c.media_tipo, tiene_album=c.album_id is not None)
            dto.reacciones = reacciones.get(m.id, [])
            if m.emisor_id == yo:
                dto.estado = self._estado(m, otros.get(m.conversacion_id, []))
            res.append(dto)
        return res

    @staticmethod
    def _estado(m: Mensaje, otros: list[ConversacionParticipante]) -> str:
        """leído: todos los demás lo vieron; recibido: todos abrieron la bandeja/chat después de enviarse."""
        if otros and all(p.ultima_lectura is not None and p.ultima_lectura >= m.fecha for p in otros):
            return "leido"
        vistos = [max((t for t in (p.ultima_entrega, p.ultima_lectura) if t is not None), default=None) for p in otros]
        if otros and all(v is not None and v >= m.fecha for v in vistos):
            return "recibido"
        return "enviado"

    def _entregado(self, yo: int, conv_id: int | None = None) -> None:
        """Marca como recibido lo que me mandaron: abrí mi bandeja (todas) o una conversación."""
        self.db.execute(text(
            """UPDATE conversacion_participante SET ultima_entrega = LOCALTIMESTAMP
               WHERE usuario_id = :yo AND (CAST(:c AS int) IS NULL OR conversacion_id = :c)"""), {"yo": yo, "c": conv_id})
        self.db.commit()

    def _dto(self, conv_id: int, yo: int) -> ConversacionDTO:
        c = self.db.get(Conversacion, conv_id)
        yo_p = self._participante(conv_id, yo)
        participantes = self.db.execute(text(
            """SELECT u.id, u.username, u.nombre FROM conversacion_participante cp JOIN usuario u ON u.id = cp.usuario_id AND u.eliminado_en IS NULL
               WHERE cp.conversacion_id = :c ORDER BY u.username"""), {"c": conv_id}).mappings().all()
        ultimo = self.db.query(Mensaje).filter(Mensaje.conversacion_id == conv_id, Mensaje.id > (yo_p.oculta_hasta or 0)
                                               ).order_by(Mensaje.id.desc()).first()
        no_leidos = self.db.execute(text(
            """SELECT count(*) FROM mensaje WHERE conversacion_id = :c AND emisor_id <> :yo
               AND (CAST(:ul AS timestamp) IS NULL OR fecha > :ul)"""),
            {"c": conv_id, "yo": yo, "ul": yo_p.ultima_lectura}).scalar()
        return ConversacionDTO(id=c.id, es_grupal=c.es_grupal, nombre=c.nombre, estado=yo_p.estado,
                               participantes=[UsuarioResumenDTO(**p) for p in participantes],
                               ultimo_mensaje=self._mensajes_dto([ultimo], yo)[0] if ultimo else None,
                               no_leidos=no_leidos)

    def _listar(self, yo: int, estado: str) -> list[ConversacionDTO]:
        self._entregado(yo)
        ids = self.db.execute(text(
            """SELECT cp.conversacion_id FROM conversacion_participante cp
               LEFT JOIN LATERAL (SELECT max(m.fecha) AS f FROM mensaje m WHERE m.conversacion_id = cp.conversacion_id) u ON true
               JOIN conversacion c ON c.id = cp.conversacion_id
               WHERE cp.usuario_id = :yo AND cp.estado = :estado
                 AND (cp.oculta_hasta IS NULL OR EXISTS (
                      SELECT 1 FROM mensaje m WHERE m.conversacion_id = cp.conversacion_id AND m.id > cp.oculta_hasta))
               ORDER BY coalesce(u.f, c.fecha_creacion) DESC"""), {"yo": yo, "estado": estado}).scalars().all()
        return [self._dto(i, yo) for i in ids]

    # ---------- casos de uso
    def conversaciones(self, yo: int) -> list[ConversacionDTO]:
        return self._listar(yo, "aceptada")

    def solicitudes(self, yo: int) -> list[ConversacionDTO]:
        return self._listar(yo, "solicitud")

    def crear(self, yo: int, participantes: list[int], nombre: str | None) -> ConversacionDTO:
        otros = list(dict.fromkeys(p for p in participantes if p != yo))
        if not otros:
            raise BadRequestError("Necesitás al menos otro participante")
        for uid in otros:
            if self.usuarios.buscar_activo(uid) is None or self.usuarios.hay_bloqueo(uid, yo):
                raise NotFoundError(f"Usuario {uid} no encontrado")
        es_grupal = len(otros) > 1
        if not es_grupal:
            # Dos pedidos a la vez (doble toque, dos pestañas) no pueden crear dos chats del mismo par.
            a, b = sorted((yo, otros[0]))
            self.db.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": a * 2_147_483_648 + b})
            existente = self.db.execute(text(
                """SELECT c.id FROM conversacion c
                   JOIN conversacion_participante a ON a.conversacion_id = c.id AND a.usuario_id = :yo
                   JOIN conversacion_participante b ON b.conversacion_id = c.id AND b.usuario_id = :otro
                   WHERE NOT c.es_grupal LIMIT 1"""), {"yo": yo, "otro": otros[0]}).scalar()
            if existente:
                return self._dto(existente, yo)
        c = Conversacion(es_grupal=es_grupal, nombre=nombre if es_grupal else None)
        self.db.add(c)
        self.db.flush()
        self.db.add(ConversacionParticipante(conversacion_id=c.id, usuario_id=yo, estado="aceptada"))
        for uid in otros:
            estado = "aceptada" if self.seguidores.es_seguidor_aceptado(uid, yo) else "solicitud"
            self.db.add(ConversacionParticipante(conversacion_id=c.id, usuario_id=uid, estado=estado))
        self.db.commit()
        return self._dto(c.id, yo)

    def mensajes(self, conv_id: int, yo: int, limit: int, antes_de: int | None) -> list[MensajeDTO]:
        p = self._participante(conv_id, yo)
        q = self.db.query(Mensaje).filter(Mensaje.conversacion_id == conv_id, Mensaje.id > (p.oculta_hasta or 0))
        if antes_de:
            q = q.filter(Mensaje.id < antes_de)
        pagina = q.order_by(Mensaje.id.desc()).limit(limit).all()
        self._entregado(yo, conv_id)
        return self._mensajes_dto(pagina, yo)

    def obtener(self, conv_id: int, yo: int) -> ConversacionDTO:
        """Una conversación de la que soy parte (404 si no)."""
        return self._dto(conv_id, yo)

    def enviar(self, conv_id: int, yo: int, texto: str | None, post_id: int | None,
               story_id: int | None = None, respuesta_a_id: int | None = None,
               media_url: str | None = None, media_tipo: str | None = None,
               album_id: int | None = None) -> MensajeDTO:
        """story_id + texto = respuesta a una story; story_id sin texto = story reenviada.
        media_url/media_tipo: imagen, gif o sticker (en sticker, el emoji). album_id: invitación a un álbum."""
        if texto is not None:
            texto = texto.strip() or None
        if (media_url is None) != (media_tipo is None):
            raise BadRequestError("media_url y media_tipo van juntos")
        if texto is None and post_id is None and story_id is None and media_url is None and album_id is None:
            raise BadRequestError("El mensaje necesita texto, post_id, story_id o un adjunto")
        p = self._participante(conv_id, yo)
        otros = self._otros(conv_id, yo)
        if any(self.usuarios.hay_bloqueo(o, yo) for o in otros) or not any(self.usuarios.buscar_activo(o) for o in otros):
            raise ForbiddenError("No podés escribir en esta conversación")
        if post_id is not None:
            PostService(self.db).obtener(post_id, yo)  # 404/403 si no puede ver el post
        if story_id is not None:
            StoryService(self.db)._story_visible(story_id, yo)  # 404/403 si no puede ver la story
        if respuesta_a_id is not None:
            citado = self.db.get(Mensaje, respuesta_a_id)
            if citado is None or citado.conversacion_id != conv_id or citado.id <= (p.oculta_hasta or 0):
                raise NotFoundError("El mensaje al que respondés no existe")
        p.estado = "aceptada"  # responder acepta la solicitud
        m = Mensaje(conversacion_id=conv_id, emisor_id=yo, texto=texto, post_id=post_id, story_id=story_id,
                    respuesta_a_id=respuesta_a_id, media_url=media_url, media_tipo=media_tipo, album_id=album_id)
        self.db.add(m)
        self.db.flush()
        p.ultima_lectura = m.fecha  # lo que escribo ya lo leí
        self.db.commit()
        self.db.refresh(m)
        return self._mensajes_dto([m], yo)[0]

    def aceptar(self, conv_id: int, yo: int) -> ConversacionDTO:
        self._participante(conv_id, yo).estado = "aceptada"
        self.db.commit()
        return self._dto(conv_id, yo)

    def marcar_leido(self, conv_id: int, yo: int) -> None:
        self._participante(conv_id, yo)
        self.db.execute(text(
            """UPDATE conversacion_participante SET ultima_lectura = LOCALTIMESTAMP
               WHERE conversacion_id = :c AND usuario_id = :yo"""), {"c": conv_id, "yo": yo})
        self.db.commit()

    def _mensaje_visible(self, mensaje_id: int, yo: int) -> Mensaje:
        """El mensaje, si soy parte de su conversación y no lo oculté (404 si no)."""
        m = self.db.get(Mensaje, mensaje_id)
        p = self.db.get(ConversacionParticipante, (m.conversacion_id, yo)) if m is not None else None
        if m is None or p is None or m.id <= (p.oculta_hasta or 0):
            raise NotFoundError("Mensaje no encontrado")
        return m

    def editar(self, mensaje_id: int, yo: int, texto: str) -> MensajeDTO:
        m = self._mensaje_visible(mensaje_id, yo)
        if m.emisor_id != yo:
            raise ForbiddenError("Solo quien lo envió puede editarlo")
        if m.texto is None:
            raise BadRequestError("Este mensaje no tiene texto para editar")
        texto = texto.strip()
        if not texto:
            raise BadRequestError("El mensaje no puede quedar vacío")
        if texto != m.texto:
            m.texto = texto
            m.editado_en = func.localtimestamp()
            self.db.commit()
            self.db.refresh(m)
        return self._mensajes_dto([m], yo)[0]

    def reaccionar(self, mensaje_id: int, yo: int, emoji: str | None) -> MensajeDTO:
        """emoji = None quita mi reacción. Con bloqueo no se puede reaccionar (igual que escribir)."""
        m = self._mensaje_visible(mensaje_id, yo)
        if emoji is not None and not emoji.strip():
            raise BadRequestError("Elegí un emoji")
        if any(self.usuarios.hay_bloqueo(o, yo) for o in self._otros(m.conversacion_id, yo)):
            raise ForbiddenError("No podés reaccionar en esta conversación")
        r = self.db.get(MensajeReaccion, (mensaje_id, yo))
        if emoji is None:
            if r is not None:
                self.db.delete(r)
        elif r is None:
            self.db.add(MensajeReaccion(mensaje_id=mensaje_id, usuario_id=yo, emoji=emoji))
        elif r.emoji != emoji:
            r.emoji = emoji
        self.db.commit()
        return self._mensajes_dto([m], yo)[0]

    def anular(self, mensaje_id: int, yo: int) -> None:
        m = self.db.get(Mensaje, mensaje_id)
        if m is None or self.db.get(ConversacionParticipante, (m.conversacion_id, yo)) is None:
            raise NotFoundError("Mensaje no encontrado")
        if m.emisor_id != yo:
            raise ForbiddenError("Solo quien lo envió puede anularlo")
        self.db.delete(m)
        self.db.commit()

    def salir(self, conv_id: int, yo: int) -> None:
        p = self._participante(conv_id, yo)
        if not self.db.get(Conversacion, conv_id).es_grupal:
            # 1 a 1: solo se oculta el historial para mí. Si me borraran de la conversación, el otro ya no
            # podría escribirme y al volver a hablar se crearía un chat duplicado.
            p.oculta_hasta = self.db.query(func.coalesce(func.max(Mensaje.id), 0)).filter(
                Mensaje.conversacion_id == conv_id).scalar()
            self.db.commit()
            return
        self.db.delete(p)
        self.db.flush()
        if not self._otros(conv_id, yo):
            self.db.delete(self.db.get(Conversacion, conv_id))
        self.db.commit()
