# Documentación de la API

Base: `/api`. Todas las rutas (salvo registro, login y `/health`) requieren `Authorization: Bearer <token>`
o, en su lugar, la cookie httpOnly `keepsy_access` que dejan `/auth/login` y `/auth/refresh`.
`{yo}` = el `id` del usuario logueado: si una ruta tiene `{id}` y es "solo dueño", el token tiene que ser de ese usuario o devuelve **403**.

Paginación: `?limit=20&offset=0` (máx. `limit` = 50) en todos los listados.

Errores: `{"error": "NotFoundError", "message": "..."}` con 400 / 401 / 403 / 404 / 409.

Reglas transversales (aplican a todo):
- **Bloqueo** (HU10): si hay un bloqueo en cualquier sentido, el otro usuario es invisible → perfil, posts, stories, destacadas, álbumes y DMs dan **404**.
- **Privacidad** (HU4): contenido de cuenta privada solo para el dueño y seguidores `aceptados` → **403**.
- **Stories vencidas** (HU7): no aparecen nunca, salvo en el archivo del dueño y dentro de destacadas.

---

Documentación interactiva (Swagger): `/docs` con el servidor levantado. Todas las rutas de abajo llevan el prefijo `/api`.

**Convenciones de las tablas.** *Auth* = `Bearer` si requiere `Authorization: Bearer <access_token>`. En *Parámetros*, `campo?` es opcional. Los listados aceptan `limit` (1–50, por defecto 20) y `offset`. En las rutas "solo dueño" el `{usuario_id}` tiene que ser el del token (si no, **403**). Las rutas de usuario se pueden pedir por `id` o, en el perfil, por `username`.

Las tablas se generan leyendo el código de `backend/src/routers`, `schemas` y `dtos`, así que reflejan exactamente lo que hace el servidor (103 endpoints; más los de `/api/dev/*` del entorno de pruebas).

## Referencia de endpoints

### Archivos (media)

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/media` | Bearer | Sube una imagen o un video y devuelve la URL para usar en posts, stories, álbumes, etc. | Body multipart: `archivo` (archivo) | `MediaDTO` · HTTP 201 |

### Anuncios y GIFs

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/anuncios` | Bearer | Anuncios activos que no oculté (el cliente intercala uno cada 5 posts del inicio). | Query: `limit` (int) = 10, 1–50 | lista de `AnuncioDTO` (`id`: `int`, `anunciante`: `str`, `logo`: `str \| None`, `url_imagen`: `str`, `titulo`: `str`, `texto`: `str \| None`, `cta`: `str`, `url_destino`: `str`) |
| POST | `/api/anuncios/{anuncio_id}/ocultar` | Bearer | No vuelve a mostrarse para esta cuenta. 404 si no existe. | Ruta: `anuncio_id` | 204 sin cuerpo |
| GET | `/api/gifs` | Bearer | Busca GIFs en GIPHY (proxy, la API key queda en el servidor); sin `q`, tendencias. 503 si no hay `GIPHY_API_KEY`, 502 si GIPHY falla. | Query: `q` (str) = "", `limit` (int) = 24, 1–50, `offset` (int) = 0 | lista de `GifDTO` (`id`: `str`, `titulo`: `str`, `url`: `str`, `preview_url`: `str`, `ancho`: `int`, `alto`: `int`) |

### Auth y cuenta

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/auth/login` | Público | Login | Body `LoginSchema`: `email`: `EmailStr`, `password`: `str` | `TokenDTO` (`access_token`: `str`, `refresh_token`: `str`, `token_type`?: `str`, `expira_en_segundos`: `int`) |
| POST | `/api/auth/refresh` | Público | Cambia un refresh token (body o cookie `keepsy_refresh`) por un access token nuevo y un refresh token nuevo (rotación). Deja las cookies nuevas. | Body `RefreshSchema` (opcional): `refresh_token`?: `str` | `TokenDTO` (`access_token`: `str`, `refresh_token`: `str`, `token_type`?: `str`, `expira_en_segundos`: `int`) |
| POST | `/api/auth/logout` | Público | Revoca la familia del refresh token (body o cookie), invalida los access tokens vigentes de la cuenta (`token_version`) y borra las cookies. | Body `RefreshSchema` (opcional): `refresh_token`?: `str` | 204 sin cuerpo |
| GET | `/api/auth/me` | Bearer | Me | — | `UsuarioResponseDTO` (`id`: `int`, `username`: `str`, `email`: `str`, `nombre`: `str`, `bio`: `str \| None`, `es_privada`: `bool`, `reels_desactivados`: `bool`, `foto_url`?: `str \| None`, `fecha_registro`: `datetime`) |
| PATCH | `/api/usuarios/{usuario_id}/password` | Bearer | Cierra las demás sesiones y devuelve tokens nuevos para la sesión actual. | Ruta: `usuario_id`<br>Body `CambiarPasswordSchema`: `actual`: `str`, `nueva`: `str` | `TokenDTO` (`access_token`: `str`, `refresh_token`: `str`, `token_type`?: `str`, `expira_en_segundos`: `int`) |

### Destacadas

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/usuarios/{usuario_id}/destacadas` | Bearer | Destacadas de | Ruta: `usuario_id` | lista de `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |
| PUT | `/api/usuarios/{usuario_id}/destacadas/orden` | Bearer | Ordenar destacadas | Ruta: `usuario_id`<br>Body `OrdenDestacadasSchema`: `destacada_ids`: `list[int]` | lista de `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |
| POST | `/api/destacadas` | Bearer | Crear destacada | Body `CreateDestacadaSchema`: `titulo`: `str`, `portada_url`?: `UrlMedia \| None`, `story_ids`: `list[int]` | `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) · HTTP 201 |
| GET | `/api/destacadas/{destacada_id}` | Bearer | Obtener destacada | Ruta: `destacada_id` | `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |
| PATCH | `/api/destacadas/{destacada_id}` | Bearer | Actualizar destacada | Ruta: `destacada_id`<br>Body `UpdateDestacadaSchema`: `titulo`?: `str \| None`, `portada_url`?: `UrlMedia \| None` | `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |
| DELETE | `/api/destacadas/{destacada_id}` | Bearer | Eliminar destacada | Ruta: `destacada_id` | — |
| POST | `/api/destacadas/{destacada_id}/stories` | Bearer | Agregar story | Ruta: `destacada_id`<br>Body `AgregarStorySchema`: `story_id`: `int` | `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |
| DELETE | `/api/destacadas/{destacada_id}/stories/{story_id}` | Bearer | Quitar story | Ruta: `destacada_id`, `story_id` | — |
| PUT | `/api/destacadas/{destacada_id}/orden` | Bearer | Ordenar stories | Ruta: `destacada_id`<br>Body `OrdenStoriesSchema`: `story_ids`: `list[int]` | `DestacadaDTO` (`id`: `int`, `usuario_id`: `int`, `titulo`: `str`, `portada_url`: `str \| None`, `orden`: `int`, `stories`: `list[StoryDTO]`) |

### Mensajes directos

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/conversaciones` | Bearer | Conversaciones | — | lista de `ConversacionDTO` (`id`: `int`, `es_grupal`: `bool`, `nombre`: `str \| None`, `estado`: `str`, `participantes`: `list[UsuarioResumenDTO]`, `ultimo_mensaje`: `MensajeDTO \| None`, `no_leidos`: `int`) |
| GET | `/api/conversaciones/solicitudes` | Bearer | Solicitudes | — | lista de `ConversacionDTO` (`id`: `int`, `es_grupal`: `bool`, `nombre`: `str \| None`, `estado`: `str`, `participantes`: `list[UsuarioResumenDTO]`, `ultimo_mensaje`: `MensajeDTO \| None`, `no_leidos`: `int`) |
| GET | `/api/conversaciones/{conv_id}` | Bearer | Una conversación de la que soy parte (404 si no). | Ruta: `conv_id` | `ConversacionDTO` |
| POST | `/api/conversaciones` | Bearer | Crear conversacion | Body `CreateConversacionSchema`: `participantes`: `list[int]`, `nombre`?: `str \| None` | `ConversacionDTO` (`id`: `int`, `es_grupal`: `bool`, `nombre`: `str \| None`, `estado`: `str`, `participantes`: `list[UsuarioResumenDTO]`, `ultimo_mensaje`: `MensajeDTO \| None`, `no_leidos`: `int`) |
| GET | `/api/conversaciones/{conv_id}/mensajes` | Bearer | Mensajes | Ruta: `conv_id`<br>Query: `limit` (int) = Query(30, ge=1, le=100), `antes_de` (int \| None) = None | lista de `MensajeDTO` (`id`: `int`, `conversacion_id`: `int`, `emisor_id`: `int`, `texto`: `str \| None`, `post_id`: `int \| None`, `story_id`?: `int \| None`, `story_url_imagen`?: `str \| None`, `story_usuario_id`?: `int \| None`, `fecha`: `datetime`) |
| POST | `/api/conversaciones/{conv_id}/mensajes` | Bearer | Enviar. Hace falta texto, `post_id`, `story_id` o un adjunto. En sticker `media_url` es el emoji; imagen/gif: URL http(s) o `/media/...`. | Ruta: `conv_id`<br>Body `CreateMensajeSchema`: `texto`?: `str \| None`, `post_id`?: `int \| None`, `story_id`?: `int \| None`, `respuesta_a_id`?: `int \| None`, `media_url`?: `str \| None`, `media_tipo`?: `'imagen' \| 'gif' \| 'sticker'` (van juntos) | `MensajeDTO` (además: `respuesta_a`?: `RespuestaDTO \| None` con `media_tipo` y `tiene_album`, `editado_en`?, `reacciones`?, `estado`?, `media_url`?: `str \| None`, `media_tipo`?: `'imagen' \| 'gif' \| 'sticker' \| None`, `album_id`?: `int \| None`) · HTTP 201 |
| POST | `/api/conversaciones/{conv_id}/aceptar` | Bearer | Aceptar conversacion | Ruta: `conv_id` | `ConversacionDTO` (`id`: `int`, `es_grupal`: `bool`, `nombre`: `str \| None`, `estado`: `str`, `participantes`: `list[UsuarioResumenDTO]`, `ultimo_mensaje`: `MensajeDTO \| None`, `no_leidos`: `int`) |
| POST | `/api/conversaciones/{conv_id}/leido` | Bearer | Marcar leido | Ruta: `conv_id` | — |
| DELETE | `/api/mensajes/{mensaje_id}` | Bearer | Anular | Ruta: `mensaje_id` | — |
| DELETE | `/api/conversaciones/{conv_id}` | Bearer | Salir | Ruta: `conv_id` | — |

### Notificaciones

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/notificaciones` | Bearer | Listar | Query: `solo_no_leidas` (bool) = False | `list[NotificacionDTO]` |
| GET | `/api/notificaciones/no-leidas` | Bearer | No leidas | — | `NoLeidasDTO` |
| POST | `/api/notificaciones/leidas` | Bearer | Marcar todas | — | 204 sin cuerpo |
| POST | `/api/notificaciones/{notificacion_id}/leida` | Bearer | Marcar una | Ruta: `notificacion_id` | 204 sin cuerpo |

### Otros

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/bloqueos` | Bearer | Bloqueados | — | `Lista` |

### Posts, reels, feed y exploración

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/posts` | Bearer | Publicar | Body `CreatePostSchema`: `tipo`?: `Literal['foto', 'reel']`, `url_imagen`: `UrlMedia`, `url_video`?: `UrlMedia \| None`, `imagenes_extra`?: `list[UrlMedia]`, `duracion_seg`?: `int \| None`, `descripcion`?: `str \| None` | `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) · HTTP 201 |
| GET | `/api/posts/{post_id}` | Bearer | Obtener | Ruta: `post_id` | `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| PATCH | `/api/posts/{post_id}` | Bearer | Editar | Ruta: `post_id`<br>Body `UpdatePostSchema`: `descripcion`: `str \| None` | `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| DELETE | `/api/posts/{post_id}` | Bearer | Eliminar | Ruta: `post_id` | 204 sin cuerpo |
| GET | `/api/usuarios/{usuario_id}/posts` | Bearer | Listar de usuario | Ruta: `usuario_id`<br>Query: `tipo` (Literal['foto', 'reel'] \| None) = None | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| GET | `/api/usuarios/{usuario_id}/reels` | Bearer | Listar reels de usuario | Ruta: `usuario_id` | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| GET | `/api/usuarios/{usuario_id}/feed` | Bearer | cronologico (HU6): seguidos por fecha. mixto: seguidos + posts de cualquier cuenta pública. recomendado: intercala amigos, intereses, cercanos y celebridades. | Ruta: `usuario_id`<br>Query: `modo` (Literal['cronologico', 'recomendado', 'mixto']) = 'cronologico', `semilla` (int) = 0 | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| GET | `/api/usuarios/{usuario_id}/explorar` | Bearer | Explorar | Ruta: `usuario_id`<br>Query: `semilla` (int) = 0 | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| GET | `/api/usuarios/{usuario_id}/reels/feed` | Bearer | Feed reels | Ruta: `usuario_id`<br>Query: `semilla` (int) = 0 | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| POST | `/api/posts/{post_id}/like` | Bearer | Dar like | Ruta: `post_id` | `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| DELETE | `/api/posts/{post_id}/like` | Bearer | Quitar like | Ruta: `post_id` | 204 sin cuerpo |
| GET | `/api/posts/{post_id}/likes` | Bearer | Likes | Ruta: `post_id` | lista de `UsuarioResumenDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`) |
| GET | `/api/posts/{post_id}/comentarios` | Bearer | Comentarios | Ruta: `post_id` | lista de `ComentarioDTO` (`id`, `post_id`, `usuario_id`, `autor_username`, `texto`, `fecha`, `fecha_edicion`?, `respuesta_a`?: `int \| None`, `media_url`?: `str \| None`, `media_tipo`?: `str \| None`) |
| POST | `/api/posts/{post_id}/comentarios` | Bearer | Comentar o responder. Texto y/o adjunto (imagen, gif o sticker). `respuesta_a` tiene que ser un comentario del mismo post (400 si no); avisa al autor con la notificación `respuesta`. | Ruta: `post_id`<br>Body `CreateComentarioSchema`: `texto`?: `str` (≤300, puede ser "" con adjunto), `respuesta_a`?: `int \| None`, `media_url`?: `str \| None`, `media_tipo`?: `'imagen' \| 'gif' \| 'sticker'` | `ComentarioDTO` (`id`, `post_id`, `usuario_id`, `autor_username`, `texto`, `fecha`, `fecha_edicion`?, `respuesta_a`?: `int \| None`, `media_url`?: `str \| None`, `media_tipo`?: `str \| None`) · HTTP 201 |
| PATCH | `/api/comentarios/{comentario_id}` | Bearer | Editar comentario (solo el texto) | Ruta: `comentario_id`<br>Body `UpdateComentarioSchema`: `texto`: `str` | `ComentarioDTO` (`id`: `int`, `post_id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `texto`: `str`, `fecha`: `datetime`, `fecha_edicion`?: `datetime \| None`) |
| DELETE | `/api/comentarios/{comentario_id}` | Bearer | Eliminar comentario | Ruta: `comentario_id` | 204 sin cuerpo |
| POST | `/api/posts/{post_id}/guardado` | Bearer | Guardar (idempotente). 403/404 si no podés ver el post. | Ruta: `post_id` | 204 sin cuerpo |
| DELETE | `/api/posts/{post_id}/guardado` | Bearer | Quitar de guardados | Ruta: `post_id` | 204 sin cuerpo |
| GET | `/api/usuarios/{usuario_id}/guardados` | Bearer | Mis guardados que todavía puedo ver, del último guardado al primero. Solo dueño. | Ruta: `usuario_id`<br>Query: `limit`, `offset` | lista de `PostDetalleDTO` (los mismos campos que en el resto, con `guardado`: `bool`) |
| POST | `/api/posts/{post_id}/repost` | Bearer | Idempotente. 403/404 si no podés ver el post. | Ruta: `post_id` | `EstadoRepostDTO` |
| DELETE | `/api/posts/{post_id}/repost` | Bearer | Quitar | Ruta: `post_id` | `EstadoRepostDTO` |
| GET | `/api/usuarios/{usuario_id}/feed/reposts` | Bearer | Republicaciones de las cuentas que sigo (para mezclar con el feed). Solo dueño. | Ruta: `usuario_id` | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |
| GET | `/api/hashtags/tendencia` | Bearer | Tendencia | — | lista de `HashtagTendenciaDTO` (`nombre`: `str`, `cantidad_posts`: `int`) |
| GET | `/api/hashtags/{nombre}/posts` | Bearer | Posts por hashtag | Ruta: `nombre` | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |

### Republicaciones

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| GET | `/api/usuarios/{usuario_id}/reposts` | Bearer | Republicaciones de {usuario_id}, fecha desc. Según su privacidad (403/404). | Ruta: `usuario_id` | lista de `PostDetalleDTO` (`id`: `int`, `usuario_id`: `int`, `autor_username`: `str`, `autor_nombre`: `str`, `tipo`: `str`, `url_imagen`: `str`, `url_video`: `str \| None`, `duracion_seg`: `int \| None`, `descripcion`: `str \| None`, `fecha_publicacion`: `datetime`, `cantidad_likes`: `int`, `cantidad_comentarios`: `int`, `me_gusta`: `bool`, `fecha_edicion`?: `datetime \| None`, `imagenes_extra`?: `list[str]`, `motivo`?: `str \| None`, `cantidad_reposts`?: `int`, `me_republique`?: `bool`, `repostado_por`?: `UsuarioResumenDTO \| None`, `fecha_repost`?: `datetime \| None`) |

### Seguidores y social

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/usuarios/{usuario_id}/seguir` | Bearer | Seguir | Ruta: `usuario_id` | `SeguidorResponseDTO` (`seguidor_id`: `int`, `seguido_id`: `int`, `estado`: `str`, `fecha`: `datetime`) · HTTP 201 |
| DELETE | `/api/usuarios/{usuario_id}/seguir` | Bearer | Dejar de seguir | Ruta: `usuario_id` | 204 sin cuerpo |
| GET | `/api/usuarios/{usuario_id}/solicitudes` | Bearer | Solicitudes | Ruta: `usuario_id` | lista de `SeguidorResponseDTO` (`seguidor_id`: `int`, `seguido_id`: `int`, `estado`: `str`, `fecha`: `datetime`) |
| PATCH | `/api/usuarios/{usuario_id}/solicitudes/{seguidor_id}` | Bearer | Responder | Ruta: `usuario_id`, `seguidor_id`<br>Body `ResponderSolicitudSchema`: `accion`: `Literal['aceptar', 'rechazar']` | `SeguidorResponseDTO | None` |
| GET | `/api/usuarios/{usuario_id}/seguidores` | Bearer | Seguidores | Ruta: `usuario_id` | `Lista` |
| GET | `/api/usuarios/{usuario_id}/seguidos` | Bearer | Seguidos | Ruta: `usuario_id` | `Lista` |
| DELETE | `/api/usuarios/{usuario_id}/seguidores/{seguidor_id}` | Bearer | Quitar seguidor | Ruta: `usuario_id`, `seguidor_id` | 204 sin cuerpo |
| GET | `/api/usuarios/{usuario_id}/no-me-siguen` | Bearer | No me siguen | Ruta: `usuario_id` | `Lista` |
| GET | `/api/usuarios/{usuario_id}/estadisticas` | Bearer | Estadisticas | Ruta: `usuario_id`<br>Query: `desde` (datetime \| None) = None, `hasta` (datetime \| None) = None | `EstadisticasDTO` (`cantidad_posts`: `int`, `promedio_likes_por_post`: `float`, `post_con_mas_likes`: `TopPostDTO \| None`, `seguidor_que_mas_likes_dio`: `TopSeguidorDTO \| None`) |
| GET | `/api/usuarios/{usuario_id}/sugerencias` | Bearer | Sugerencias | Ruta: `usuario_id` | lista de `SugerenciaDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`, `en_comun`: `int`, `te_sigue`: `bool`) |
| POST | `/api/usuarios/{usuario_id}/bloqueo` | Bearer | Bloquear | Ruta: `usuario_id` | 204 sin cuerpo |
| DELETE | `/api/usuarios/{usuario_id}/bloqueo` | Bearer | Desbloquear | Ruta: `usuario_id` | 204 sin cuerpo |
| GET | `/api/usuarios/{usuario_id}/mejores-amigos` | Bearer | Mejores amigos | Ruta: `usuario_id` | `Lista` |
| POST | `/api/usuarios/{usuario_id}/mejores-amigos/{amigo_id}` | Bearer | Agregar mejor amigo | Ruta: `usuario_id`, `amigo_id` | 204 sin cuerpo |
| DELETE | `/api/usuarios/{usuario_id}/mejores-amigos/{amigo_id}` | Bearer | Quitar mejor amigo | Ruta: `usuario_id`, `amigo_id` | 204 sin cuerpo |

### Stories

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/stories` | Bearer | Publicar | Body `CreateStorySchema`: `url_imagen`: `UrlMedia`, `solo_mejores_amigos`?: `bool`, `texto`?: `str \| None` | `StoryDTO` (`id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `solo_mejores_amigos`: `bool`, `fecha_publicacion`: `datetime`, `fecha_vencimiento`: `datetime`, `vista`?: `bool`, `texto`?: `str \| None`, `me_gusta`?: `bool`, `cantidad_likes`?: `int`) · HTTP 201 |
| GET | `/api/stories/{story_id}` | Bearer | EXTRA: una story suelta. El dueño siempre; el resto si está vigente o en una destacada (403/404). | Ruta: `story_id` | `StoryDTO` (`id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `solo_mejores_amigos`: `bool`, `fecha_publicacion`: `datetime`, `fecha_vencimiento`: `datetime`, `vista`?: `bool`, `texto`?: `str \| None`, `me_gusta`?: `bool`, `cantidad_likes`?: `int`) |
| POST | `/api/stories/{story_id}/like` | Bearer | EXTRA: idempotente. Notifica al dueño (like_story). | Ruta: `story_id` | `EstadoLikeStoryDTO` (`me_gusta`: `bool`, `cantidad_likes`: `int`) |
| DELETE | `/api/stories/{story_id}/like` | Bearer | Quitar like | Ruta: `story_id` | `EstadoLikeStoryDTO` (`me_gusta`: `bool`, `cantidad_likes`: `int`) |
| GET | `/api/stories/{story_id}/likes` | Bearer | EXTRA: quiénes le dieron me gusta. Solo el dueño. | Ruta: `story_id` | lista de `LikeStoryDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`, `fecha`: `datetime`) |
| GET | `/api/usuarios/{usuario_id}/stories` | Bearer | De seguidos | Ruta: `usuario_id` | lista de `StoriesDeUsuarioDTO` (`usuario`: `UsuarioResumenDTO`, `todas_vistas`: `bool`, `stories`: `list[StoryDTO]`) |
| GET | `/api/usuarios/{usuario_id}/stories/publicadas` | Bearer | Publicadas | Ruta: `usuario_id` | lista de `StoryDTO` (`id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `solo_mejores_amigos`: `bool`, `fecha_publicacion`: `datetime`, `fecha_vencimiento`: `datetime`, `vista`?: `bool`, `texto`?: `str \| None`, `me_gusta`?: `bool`, `cantidad_likes`?: `int`) |
| GET | `/api/usuarios/{usuario_id}/stories/archivo` | Bearer | Archivo | Ruta: `usuario_id` | lista de `StoryDTO` (`id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `solo_mejores_amigos`: `bool`, `fecha_publicacion`: `datetime`, `fecha_vencimiento`: `datetime`, `vista`?: `bool`, `texto`?: `str \| None`, `me_gusta`?: `bool`, `cantidad_likes`?: `int`) |
| POST | `/api/stories/{story_id}/vista` | Bearer | Ver | Ruta: `story_id` | 204 sin cuerpo |
| GET | `/api/stories/{story_id}/vistas` | Bearer | Vistas | Ruta: `story_id` | lista de `VistaDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`, `fecha`: `datetime`, `me_gusta`?: `bool`) |
| DELETE | `/api/stories/{story_id}` | Bearer | Eliminar | Ruta: `story_id` | 204 sin cuerpo |

### Usuarios y perfil

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| DELETE | `/api/usuarios/{usuario_id}` | Bearer | Borrar cuenta | Ruta: `usuario_id`<br>Body `BorrarCuentaSchema`: `password`: `str` | 204 sin cuerpo |
| POST | `/api/usuarios` | Público | Registrar | Body `CreateUsuarioSchema`: `username`: `str`, `email`: `EmailStr`, `password`: `str`, `nombre`: `str`, `bio`?: `str \| None` | `UsuarioResponseDTO` (`id`: `int`, `username`: `str`, `email`: `str`, `nombre`: `str`, `bio`: `str \| None`, `es_privada`: `bool`, `reels_desactivados`: `bool`, `foto_url`?: `str \| None`, `fecha_registro`: `datetime`) · HTTP 201 |
| GET | `/api/usuarios` | Bearer | Buscar | Query: `q` (str) = Query(min_length=1, max_length=30) | lista de `UsuarioResumenDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`) |
| GET | `/api/usuarios/{usuario_id}/resumen` | Bearer | Usuario por id (para datos que solo traen el id, p. ej. solicitudes o items de álbum). 404 si hay bloqueo. | Ruta: `usuario_id` | `UsuarioResumenDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`) |
| GET | `/api/usuarios/{username}/avatar` | Público | Público (lo usan las <img>): redirige a la foto de perfil; 404 si no tiene (el front dibuja la estrella). | Ruta: `username` | — |
| GET | `/api/usuarios/{username}` | Bearer | Perfil | Ruta: `username` | `PerfilDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`, `bio`: `str \| None`, `es_privada`: `bool`, `cantidad_posts`: `int`, `cantidad_seguidores`: `int`, `cantidad_seguidos`: `int`, `relacion`: `str`) |
| PATCH | `/api/usuarios/{usuario_id}` | Bearer | Actualizar | Ruta: `usuario_id`<br>Body `UpdateUsuarioSchema`: `nombre`?: `str \| None`, `bio`?: `str \| None`, `es_privada`?: `bool \| None`, `reels_desactivados`?: `bool \| None`, `foto_url`?: `str \| None` | `UsuarioResponseDTO` (`id`: `int`, `username`: `str`, `email`: `str`, `nombre`: `str`, `bio`: `str \| None`, `es_privada`: `bool`, `reels_desactivados`: `bool`, `foto_url`?: `str \| None`, `fecha_registro`: `datetime`) |

### Álbumes

| Método | Ruta | Auth | Qué hace | Parámetros | Devuelve |
|---|---|---|---|---|---|
| POST | `/api/albums/{album_id}/items/{item_id}/like` | Bearer | Dar like | Ruta: `album_id`, `item_id` | `EstadoLikeItemDTO` |
| DELETE | `/api/albums/{album_id}/items/{item_id}/like` | Bearer | Quitar like | Ruta: `album_id`, `item_id` | `EstadoLikeItemDTO` |
| GET | `/api/albums/{album_id}/items/{item_id}/likes` | Bearer | Likes | Ruta: `album_id`, `item_id` | lista de `UsuarioResumenDTO` (`id`: `int`, `username`: `str`, `nombre`: `str`) |
| GET | `/api/albums/{album_id}/items/{item_id}/comentarios` | Bearer | Más viejos primero, como los comentarios de un post. | Ruta: `album_id`, `item_id` | `list[ComentarioItemDTO]` |
| POST | `/api/albums/{album_id}/items/{item_id}/comentarios` | Bearer | Comentar | Ruta: `album_id`, `item_id`<br>Body `CreateComentarioSchema`: `texto`: `str` | `ComentarioItemDTO` · HTTP 201 |
| DELETE | `/api/albums/{album_id}/items/{item_id}/comentarios/{comentario_id}` | Bearer | El autor del comentario, el autor del item o un admin del álbum. | Ruta: `album_id`, `item_id`, `comentario_id` | 204 sin cuerpo |
| POST | `/api/albums` | Bearer | Crear album | Body `CreateAlbumSchema`: `titulo`: `str`, `descripcion`?: `str \| None`, `portada_url`?: `UrlMedia \| None` | `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) · HTTP 201 |
| GET | `/api/albums/recomendados` | Bearer | Items de álbumes visibles de los que no soy miembro (se muestran en Explorar). | — | lista de `AlbumItemDTO` (`id`: `int`, `album_id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `descripcion`: `str \| None`, `fecha`: `datetime`, `tipo`?: `str`, `url_video`?: `str \| None`, `cantidad_likes`?: `int`, `me_gusta`?: `bool`, `cantidad_comentarios`?: `int`) |
| GET | `/api/albums/{album_id}` | Bearer | Obtener album | Ruta: `album_id` | `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| PATCH | `/api/albums/{album_id}` | Bearer | Actualizar album | Ruta: `album_id`<br>Body `UpdateAlbumSchema`: `titulo`?: `str \| None`, `descripcion`?: `str \| None`, `portada_url`?: `UrlMedia \| None` | `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| DELETE | `/api/albums/{album_id}` | Bearer | Eliminar album | Ruta: `album_id` | — |
| GET | `/api/usuarios/{usuario_id}/albums` | Bearer | Albums de | Ruta: `usuario_id` | lista de `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| POST | `/api/albums/{album_id}/invitaciones` | Bearer | Invitar | Ruta: `album_id`<br>Body `InvitarSchema`: `usuario_id`: `int` | `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| GET | `/api/usuarios/{usuario_id}/invitaciones-album` | Bearer | Invitaciones | Ruta: `usuario_id` | lista de `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| POST | `/api/albums/{album_id}/invitaciones/aceptar` | Bearer | Aceptar invitacion | Ruta: `album_id` | `AlbumDTO` (`id`: `int`, `creador_id`: `int`, `titulo`: `str`, `descripcion`: `str \| None`, `portada_url`: `str \| None`, `fecha_creacion`: `datetime`, `miembros`: `list[AlbumMiembroDTO]`) |
| DELETE | `/api/albums/{album_id}/miembros/{usuario_id}` | Bearer | Quitar miembro | Ruta: `album_id`, `usuario_id` | — |
| GET | `/api/albums/{album_id}/items` | Bearer | Items | Ruta: `album_id` | lista de `AlbumItemDTO` (`id`: `int`, `album_id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `descripcion`: `str \| None`, `fecha`: `datetime`, `tipo`?: `str`, `url_video`?: `str \| None`, `cantidad_likes`?: `int`, `me_gusta`?: `bool`, `cantidad_comentarios`?: `int`) |
| POST | `/api/albums/{album_id}/items` | Bearer | Subir item | Ruta: `album_id`<br>Body `CreateAlbumItemSchema`: `url_imagen`: `UrlMedia`, `descripcion`?: `str \| None`, `tipo`?: `Literal['foto', 'video']`, `url_video`?: `UrlMedia \| None` | `AlbumItemDTO` (`id`: `int`, `album_id`: `int`, `usuario_id`: `int`, `url_imagen`: `str`, `descripcion`: `str \| None`, `fecha`: `datetime`, `tipo`?: `str`, `url_video`?: `str \| None`, `cantidad_likes`?: `int`, `me_gusta`?: `bool`, `cantidad_comentarios`?: `int`) · HTTP 201 |
| DELETE | `/api/albums/{album_id}/items/{item_id}` | Bearer | Borrar item | Ruta: `album_id`, `item_id` | — |

## Notificaciones: tipos

`seguidor_nuevo`, `solicitud`, `solicitud_aceptada`, `like`, `comentario`, `respuesta`, `invitacion_album`, `mencion`, `mencion_comentario`, `like_story`, `mencion_story`. Invitar a un álbum además manda un DM 1 a 1 con `album_id` (tarjeta con "Unirme"). No se notifica a uno mismo; quitar el like o rechazar/cancelar la solicitud borra la notificación; las de bloqueados o cuentas borradas no se muestran.

## Archivos (`/media`)

`POST /api/media` recibe `multipart/form-data` con el campo `archivo` y devuelve `{url, tipo, tamano_bytes}`. Imágenes JPG/PNG/WEBP/GIF/HEIC (máx. 10 MB) o videos MP4/MOV/WEBM (máx. 100 MB); el tipo se detecta por el contenido. La `url` se usa después en posts, reels, stories y álbumes. Los archivos se sirven en `/media/...` (sin `/api`).

## Configuración (`.env`)

`CORS_ORIGINS` (orígenes del frontend separados por coma, default `http://localhost:3000`), `MEDIA_DIR`, `MEDIA_URL` (puede ser relativa, p. ej. `/media`, si el frontend hace de proxy de `/media` como el de Vite), `ACCESS_TOKEN_MINUTOS`, `REFRESH_TOKEN_DIAS`, `COOKIE_SAMESITE` (default `lax`), `COOKIE_SECURE` (`true` con HTTPS), `GIPHY_API_KEY` (sin ella `/api/gifs` responde 503).

Sesión: el access token lleva el claim `tv` (= `usuario.token_version`). Cerrar sesión o cambiar la contraseña suben `token_version`, así que los access tokens anteriores dejan de servir (401) y el cliente renueva con su refresh token.

## Entorno de pruebas (`/api/dev/*`)

Solo existen cuando el backend arranca con `DEV_MODE=true` (keepsy.gaelcloud.org/test); en producción no se montan y no requieren token.

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/api/dev/usuarios` | Lista las cuentas (`id`, `username`, `nombre`, `es_privada`) |
| POST | `/api/dev/login-as/{usuario_id}` | Devuelve tokens de esa cuenta sin contraseña |
| DELETE | `/api/dev/usuarios/{id}` | Borra físicamente la cuenta y su contenido |
| DELETE | `/api/dev/{posts\|comentarios\|stories\|albums\|destacadas}/{id}` | Borra físicamente cualquier elemento |
| POST | `/api/dev/pull` | Reemplaza la base de pruebas por una copia de la de producción |
| GET | `/api/dev/config` | `{"dev_mode": true}` |
