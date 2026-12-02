/**
 * Tipos del contrato (docs/API.md + DTOs de Pydantic del backend).
 * Los nombres de campos van tal cual (snake_case). Las fechas viajan como string ISO.
 */

export type ISODate = string

/** Error estándar: `{"error": "NotFoundError", "message": "..."}` */
export interface ApiErrorBody {
  error: string
  message: string
}

// ---------- Auth
export interface LoginBody {
  email: string
  password: string
}
export interface TokenDTO {
  access_token: string
  token_type: string
  /** Solo el backend real: dura REFRESH_TOKEN_DIAS y rota en cada /auth/refresh. */
  refresh_token?: string
  expira_en_segundos?: number
}

// ---------- Usuarios
export interface Usuario {
  id: number
  username: string
  email: string
  nombre: string
  bio: string | null
  es_privada: boolean
  reels_desactivados: boolean
  fecha_registro: ISODate
}

export interface UsuarioResumen {
  id: number
  username: string
  nombre: string
  /** En listas: mi relación con este usuario. */
  relacion?: 'yo' | 'siguiendo' | 'pendiente' | 'ninguna' | null
}

export type Relacion = 'yo' | 'siguiendo' | 'pendiente' | 'ninguna'

export interface Perfil {
  id: number
  username: string
  nombre: string
  bio: string | null
  es_privada: boolean
  cantidad_posts: number
  cantidad_seguidores: number
  cantidad_seguidos: number
  relacion: Relacion
}

export interface CreateUsuarioBody {
  username: string
  email: string
  password: string
  nombre: string
  bio?: string | null
}

export interface UpdateUsuarioBody {
  nombre?: string
  bio?: string | null
  es_privada?: boolean
  reels_desactivados?: boolean
  /** Foto de perfil; "" la quita. */
  foto_url?: string
}

export interface Sugerencia extends UsuarioResumen {
  en_comun: number
  te_sigue: boolean
}

export interface TopPost {
  id: number
  url_imagen: string
  fecha_publicacion: ISODate
  likes: number
}
export interface TopSeguidor extends UsuarioResumen {
  likes: number
}
export interface Estadisticas {
  cantidad_posts: number
  promedio_likes_por_post: number
  post_con_mas_likes: TopPost | null
  seguidor_que_mas_likes_dio: TopSeguidor | null
}

// ---------- Seguidores
export type EstadoSeguimiento = 'pendiente' | 'aceptado'
export interface Seguimiento {
  seguidor_id: number
  seguido_id: number
  estado: EstadoSeguimiento
  fecha: ISODate
}
export interface SolicitudAccionBody {
  accion: 'aceptar' | 'rechazar'
}

// ---------- Posts y reels
export type TipoPost = 'foto' | 'reel'
export interface Post {
  id: number
  usuario_id: number
  autor_username: string
  autor_nombre: string
  tipo: TipoPost
  url_imagen: string
  url_video: string | null
  duracion_seg: number | null
  descripcion: string | null
  /** Carrusel: fotos que siguen a url_imagen (vacío o ausente = una sola foto). */
  imagenes_extra?: string[]
  fecha_publicacion: ISODate
  cantidad_likes: number
  cantidad_comentarios: number
  me_gusta: boolean
  /** Si lo guardé (POST/DELETE /posts/{id}/guardado). */
  guardado?: boolean
  motivo?: string | null
  /** TEMPORAL (hueco 13): republicaciones. */
  cantidad_reposts?: number
  me_republique?: boolean
  /** TEMPORAL (hueco 13): quién lo republicó (solo en feed/perfil de republicaciones). */
  repostado_por?: UsuarioResumen | null
  fecha_repost?: ISODate | null
}
export interface CreatePostBody {
  tipo: TipoPost
  url_imagen: string
  url_video?: string | null
  duracion_seg?: number | null
  descripcion?: string | null
  imagenes_extra?: string[]
}
/** Tipo de adjunto en comentarios y mensajes. En `sticker`, `media_url` es el emoji. */
export type TipoMedia = 'imagen' | 'gif' | 'sticker'
export interface Comentario {
  id: number
  post_id: number
  usuario_id: number
  autor_username: string
  /** Puede ser "" si hay adjunto. */
  texto: string
  fecha: ISODate
  /** Comentario al que responde. */
  respuesta_a?: number | null
  media_url?: string | null
  media_tipo?: TipoMedia | null
}
export interface CreateComentarioBody {
  texto: string
  respuesta_a?: number | null
  media_url?: string | null
  media_tipo?: TipoMedia | null
}

// ---------- Anuncios
export interface Anuncio {
  id: number
  /** Nombre que se muestra como "autor" del anuncio */
  anunciante: string
  /** Inicial/emoji para el avatar del anunciante */
  logo: string | null
  url_imagen: string
  titulo: string
  texto: string | null
  /** Texto del botón de acción ("Ver más", "Comprar"…) */
  cta: string
  /** Destino externo; se abre en una pestaña nueva */
  url_destino: string
}

// ---------- Stories
export interface Story {
  id: number
  usuario_id: number
  url_imagen: string
  solo_mejores_amigos: boolean
  fecha_publicacion: ISODate
  fecha_vencimiento: ISODate
  vista: boolean
  /** Texto sobre la story; puede llevar @menciones. */
  texto?: string | null
  /** Si yo le di me gusta. */
  me_gusta?: boolean
  /** Solo el dueño la recibe con valor; para el resto 0. */
  cantidad_likes?: number
}
export interface StoriesDeUsuario {
  usuario: UsuarioResumen
  todas_vistas: boolean
  stories: Story[]
}
export interface Vista extends UsuarioResumen {
  fecha: ISODate
  /** Quien la vio también le dio me gusta. */
  me_gusta?: boolean
}
/** GET /stories/{id}/likes */
export interface LikeStory extends UsuarioResumen {
  fecha: ISODate
}
export interface EstadoLikeStory {
  me_gusta: boolean
  cantidad_likes: number
}
export interface CreateStoryBody {
  url_imagen: string
  solo_mejores_amigos?: boolean
  /** Texto sobre la story (máx. 200); las @menciones notifican a esas cuentas. */
  texto?: string | null
}

// ---------- Hashtags
export interface HashtagTendencia {
  nombre: string
  cantidad_posts: number
}

// ---------- Destacadas
export interface Destacada {
  id: number
  usuario_id: number
  titulo: string
  portada_url: string | null
  orden: number
  stories: Story[]
}
export interface CreateDestacadaBody {
  titulo: string
  portada_url?: string | null
  story_ids: number[]
}
export interface UpdateDestacadaBody {
  titulo?: string
  portada_url?: string | null
}

// ---------- Álbumes
export type RolAlbum = 'admin' | 'miembro'
export type EstadoMiembro = 'pendiente' | 'aceptado'
export interface AlbumMiembro extends UsuarioResumen {
  rol: RolAlbum
  estado: EstadoMiembro
}
export interface Album {
  id: number
  creador_id: number
  titulo: string
  descripcion: string | null
  portada_url: string | null
  fecha_creacion: ISODate
  miembros: AlbumMiembro[]
}
export interface CreateAlbumBody {
  titulo: string
  descripcion?: string | null
  portada_url?: string | null
}
export type UpdateAlbumBody = Partial<CreateAlbumBody>
export interface AlbumItem {
  id: number
  album_id: number
  usuario_id: number
  url_imagen: string
  descripcion: string | null
  fecha: ISODate
  /** TEMPORAL (hueco 3): el contrato solo tiene url_imagen. */
  tipo?: 'foto' | 'video'
  /** TEMPORAL (hueco 3) */
  url_video?: string | null
  /** Backend real: likes y comentarios del ítem. */
  cantidad_likes?: number
  me_gusta?: boolean
  cantidad_comentarios?: number
}
export interface CreateAlbumItemBody {
  url_imagen: string
  descripcion?: string | null
  /** TEMPORAL (hueco 3) */
  tipo?: 'foto' | 'video'
  /** TEMPORAL (hueco 3) */
  url_video?: string | null
}

// ---------- DMs
export interface Mensaje {
  id: number
  conversacion_id: number
  emisor_id: number
  texto: string | null
  post_id: number | null
  /** Story respondida (con texto) o reenviada (sin texto). null si se borró. */
  story_id?: number | null
  /** Miniatura y autor de la story (para pintar la burbuja sin otra llamada). */
  story_url_imagen?: string | null
  story_usuario_id?: number | null
  fecha: ISODate
  /** Mensaje al que responde. null si no responde a nadie o el citado se eliminó. */
  respuesta_a?: RespuestaMensaje | null
  /** Marca de "editado". */
  editado_en?: ISODate | null
  reacciones?: ReaccionMensaje[]
  /** Imagen o GIF (URL) o sticker (emoji). */
  media_url?: string | null
  media_tipo?: TipoMedia | null
  /** Invitación a un álbum (la manda el backend al invitar). */
  album_id?: number | null
  /** Solo en mis mensajes: enviado → recibido (abrieron la bandeja/chat) → leído. */
  estado?: EstadoMensaje | null
}
export type EstadoMensaje = 'enviado' | 'recibido' | 'leido'
export interface ReaccionMensaje {
  usuario_id: number
  emoji: string
}
export interface RespuestaMensaje {
  id: number
  emisor_id: number
  texto: string | null
  tiene_post?: boolean
  tiene_story?: boolean
  /** Adjunto del citado, si tenía. */
  media_tipo?: TipoMedia | null
  tiene_album?: boolean
}
export type EstadoConversacion = 'solicitud' | 'aceptada'
export interface Conversacion {
  id: number
  es_grupal: boolean
  nombre: string | null
  estado: EstadoConversacion
  participantes: UsuarioResumen[]
  ultimo_mensaje: Mensaje | null
  no_leidos: number
}
export interface CreateConversacionBody {
  participantes: number[]
  nombre?: string | null
}
export interface CreateMensajeBody {
  texto?: string | null
  post_id?: number | null
  /** Responder (con texto) o reenviar (sin texto) una story. */
  story_id?: number | null
  /** Responder a un mensaje de la misma conversación. */
  respuesta_a_id?: number | null
  /** Imagen o GIF (URL) o sticker (emoji). */
  media_url?: string | null
  media_tipo?: TipoMedia | null
}

// ---------- Paginación
export interface Paginacion {
  limit?: number
  offset?: number
}
