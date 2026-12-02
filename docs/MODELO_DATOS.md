# Documentación de la base de datos

Base de datos **PostgreSQL**, 27 tablas. El script completo y fuente de verdad es [`backend/src/db/tables.sql`](../backend/src/db/tables.sql); las modificaciones posteriores están en `backend/src/db/migrations/` (001–008). Los modelos de SQLAlchemy solo mapean el esquema (no hay `create_all`).

Los nombres de entidades, relaciones y columnas siguen la consigna. Lo que no está en la consigna está marcado como **EXTRA**.

## Diagrama

```mermaid
erDiagram
    Usuario ||--o{ Post : publica
    Usuario ||--o{ Comentario : escribe
    Post ||--o{ Comentario : tiene
    Usuario ||--o{ Story : sube
    Usuario ||--o{ Bloqueo : bloquea
    Usuario }o--o{ Usuario : "seguidores"
    Usuario }o--o{ Usuario : "mejores_amigos"
    Usuario }o--o{ Post : "likes"
    Post }o--o{ Hashtag : "hashtags_post"
    Usuario }o--o{ Story : "vistas_story"
    Usuario ||--o{ Destacada : "crea (EXTRA)"
    Destacada }o--o{ Story : "destacada_story (EXTRA)"
    Usuario ||--o{ Album : "crea (EXTRA)"
    Album ||--o{ album_miembro : "tiene (EXTRA)"
    Usuario ||--o{ album_miembro : "participa (EXTRA)"
    Album ||--o{ album_item : "contiene (EXTRA)"
    Conversacion ||--o{ conversacion_participante : "tiene (EXTRA)"
    Usuario ||--o{ conversacion_participante : "participa (EXTRA)"
    Conversacion ||--o{ Mensaje : "contiene (EXTRA)"
    Usuario ||--o{ Mensaje : "envía (EXTRA)"
    Usuario ||--o{ album_item : "sube (EXTRA)"
    album_item ||--o{ album_item_like : "likes (EXTRA)"
    album_item ||--o{ album_item_comentario : "comentarios (EXTRA)"
    Usuario ||--o{ repost : "republica (EXTRA)"
    Post ||--o{ repost : "republicado (EXTRA)"
    Story ||--o{ story_like : "likes (EXTRA)"
    Usuario ||--o{ Notificacion : "recibe (EXTRA)"
    Usuario ||--o{ refresh_token : "sesiones (EXTRA)"
    Usuario ||--o{ password_reset : "recuperar clave (EXTRA)"
    Usuario ||--o{ afinidad_usuario : "similitud (EXTRA)"
```


## Cómo leer las tablas

- **¿Nulo?**: `No` = la columna es obligatoria; `Sí` = puede quedar vacía (`NULL`).
- **Reglas / valores permitidos**: `PK` clave primaria, `único`, valor por defecto y `CHECK` (los valores que la base acepta).
- **Relación**: clave foránea a otra tabla. "borra en cascada" = si se borra el registro padre se borra este; "queda NULL" = pierde la referencia.
- Las tablas de relación N a M (`seguidores`, `likes`, `hashtags_post`, `vistas_story`, `mejores_amigos`, …) tienen clave primaria compuesta: no se puede repetir el par.
- Las fechas son `TIMESTAMP` sin zona horaria.

## Tablas y columnas

### `usuario`
_HU1_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `username` | `VARCHAR(30)` | No | único; `CHECK username ~ '^[a-z0-9._]+$'` | — |  Nombre de usuario único: minúsculas, números, punto y guion bajo (máx. 30) |
| `email` | `VARCHAR(100)` | No | único | — |  Email único, se usa para iniciar sesión y recuperar la contraseña |
| `password_hash` | `VARCHAR(255)` | No | — | — | EXTRA: para login |
| `nombre` | `VARCHAR(100)` | No | — | — |  Nombre visible (en `hashtag`: el texto sin # y en minúsculas) |
| `bio` | `VARCHAR(255)` | Sí | — | — |  Biografía corta (máx. 255) |
| `foto_url` | `VARCHAR(500)` | Sí | — | — | EXTRA: foto de perfil (NULL = estrella por defecto) |
| `es_privada` | `BOOLEAN` | No | por defecto `FALSE` | — |  `true` = solo los seguidores aceptados ven su contenido |
| `reels_desactivados` | `BOOLEAN` | No | por defecto `FALSE` | — | EXTRA: no ver reels |
| `eliminado_en` | `TIMESTAMP` | Sí | — | — | EXTRA: borrado lógico (NULL = activa) |
| `fecha_registro` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se creó la cuenta |

### `post`
_HU2_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `url_imagen` | `VARCHAR` | No | — | — | en un reel es la portada |
| `descripcion` | `VARCHAR(2200)` | Sí | — | — |  Texto libre; en posts admite #hashtags y @menciones |
| `fecha_publicacion` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se publicó |
| `tipo` | `VARCHAR(5)` | No | por defecto `'foto'`; `CHECK tipo IN ('foto', 'reel')` | — | EXTRA |
| `url_video` | `VARCHAR` | Sí | — | — | EXTRA: solo reels |
| `duracion_seg` | `INT` | Sí | `CHECK duracion_seg > 0` | — | EXTRA: solo reels |
| `fecha_edicion` | `TIMESTAMP` | Sí | — | — | EXTRA |
| `imagenes_extra` | `VARCHAR[]` | No | por defecto `'{}'` | — | EXTRA: carrusel (fotos después de url_imagen) |

**Restricciones de tabla:**
- `CHECK ((tipo = 'reel') = (url_video IS NOT NULL))`

### `comentario`
_HU5_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `post_id` | `INT` | No | — | → `Post.id` (borra en cascada) |  Post relacionado |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `texto` | `VARCHAR(300)` | No | `CHECK length(trim(texto)) > 0` | — |  Contenido de texto (comentario, mensaje o comentario de álbum) |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |
| `fecha_edicion` | `TIMESTAMP` | Sí | — | — | EXTRA |

### `story`
_HU7_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `url_imagen` | `VARCHAR` | No | — | — |  URL de la imagen subida (`/media/...`) |
| `solo_mejores_amigos` | `BOOLEAN` | No | por defecto `FALSE` | — |  `true` = solo la ve la lista de mejores amigos |
| `fecha_publicacion` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se publicó |
| `fecha_vencimiento` | `TIMESTAMP` | No | por defecto `(CURRENT_TIMESTAMP + INTERVAL '24 hours')` | — |  Cuándo deja de estar vigente (publicación + 24 h) |
| `texto` | `VARCHAR(200)` | Sí | — | — | EXTRA: texto sobre la story (puede llevar @menciones) |

**Restricciones de tabla:**
- `CHECK (fecha_vencimiento > fecha_publicacion)`
- UNIQUE (id, usuario_id)  — para FK compuesta de destacada_story

### `hashtag`
_HU2 / HU11_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `nombre` | `VARCHAR(100)` | No | único; `CHECK nombre = lower(nombre)` | — |  Texto del hashtag sin # y en minúsculas |

### `bloqueo`
_HU10_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `bloqueador_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Quien bloquea |
| `bloqueado_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Quien es bloqueado |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `UNIQUE (bloqueador_id, bloqueado_id)`
- `CHECK (bloqueador_id <> bloqueado_id)`

### `seguidores`
_HU3 / HU4_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `seguidor_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Quien sigue |
| `seguido_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Quien es seguido |
| `estado` | `VARCHAR(10)` | No | `CHECK estado IN ('pendiente', 'aceptado')` | — |  Estado del vínculo (ver valores permitidos) |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (seguidor_id, seguido_id)`
- `CHECK (seguidor_id <> seguido_id)`

### `likes`
_HU5_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `post_id` | `INT` | No | — | → `Post.id` (borra en cascada) |  Post relacionado |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, post_id)`

### `hashtags_post`
_HU2 / HU11_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `post_id` | `INT` | No | — | → `Post.id` (borra en cascada) |  Post relacionado |
| `hashtag_id` | `INT` | No | — | → `Hashtag.id` (borra en cascada) |  Hashtag asociado |

**Restricciones de tabla:**
- `PRIMARY KEY (post_id, hashtag_id)`

### `vistas_story`
_HU9_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `story_id` | `INT` | No | — | → `Story.id` (borra en cascada) |  Story relacionada |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, story_id)`

### `mejores_amigos`
_HU8_

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `amigo_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario agregado como mejor amigo |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, amigo_id)`
- `CHECK (usuario_id <> amigo_id)`

### `destacada`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `titulo` | `VARCHAR(50)` | No | — | — |  Título visible |
| `portada_url` | `VARCHAR` | Sí | — | — | NULL = primera story visible |
| `orden` | `INT` | No | por defecto `0` | — |  Posición dentro de su lista (0 = primero) |
| `fecha_creacion` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se creó |

**Restricciones de tabla:**
- `UNIQUE (id, usuario_id)`
- `UNIQUE (usuario_id, orden) DEFERRABLE INITIALLY DEFERRED`

### `destacada_story`
_destacada y la story pertenecen al mismo usuario._

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `destacada_id` | `INT` | No | — | — |  Destacada que contiene la story |
| `story_id` | `INT` | No | — | — |  Story relacionada |
| `usuario_id` | `INT` | No | — | — |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `orden` | `INT` | No | por defecto `0` | — |  Posición dentro de su lista (0 = primero) |

**Restricciones de tabla:**
- `PRIMARY KEY (destacada_id, story_id)`
- `FOREIGN KEY (destacada_id, usuario_id) REFERENCES Destacada(id, usuario_id) ON DELETE CASCADE`
- `FOREIGN KEY (story_id, usuario_id)     REFERENCES Story(id, usuario_id)     ON DELETE CASCADE`
- `UNIQUE (destacada_id, orden) DEFERRABLE INITIALLY DEFERRED`

### `album`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `creador_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario que creó el álbum |
| `titulo` | `VARCHAR(60)` | No | — | — |  Título visible |
| `descripcion` | `VARCHAR(255)` | Sí | — | — |  Descripción opcional del álbum |
| `portada_url` | `VARCHAR` | Sí | — | — | NULL = primer item del álbum |
| `fecha_creacion` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se creó |

### `album_miembro`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `album_id` | `INT` | No | — | → `Album.id` (borra en cascada) |  Álbum relacionado |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `rol` | `VARCHAR(10)` | No | por defecto `'miembro'`; `CHECK rol IN ('admin', 'miembro')` | — |  Rol del miembro en el álbum |
| `estado` | `VARCHAR(10)` | No | por defecto `'pendiente'`; `CHECK estado IN ('pendiente', 'aceptado')` | — |  Estado del vínculo (ver valores permitidos) |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (album_id, usuario_id)`

### `album_item`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `album_id` | `INT` | No | — | → `Album.id` (borra en cascada) |  Álbum relacionado |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `url_imagen` | `VARCHAR` | No | — | — | en un video es la portada |
| `descripcion` | `VARCHAR(500)` | Sí | — | — |  Descripción opcional de la foto/video |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se subió |
| `tipo` | `VARCHAR(5)` | No | por defecto `'foto'`; `CHECK tipo IN ('foto', 'video')` | — |  Tipo de contenido o de evento (ver valores permitidos) |
| `url_video` | `VARCHAR` | Sí | — | — |  URL del video (solo si el tipo es video) |

**Restricciones de tabla:**
- `CHECK ((tipo = 'video') = (url_video IS NOT NULL))`

### `conversacion`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `es_grupal` | `BOOLEAN` | No | por defecto `FALSE` | — |  `true` = chat de grupo; `false` = chat de dos personas |
| `nombre` | `VARCHAR(60)` | Sí | — | — | solo grupales |
| `fecha_creacion` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se creó |

### `conversacion_participante`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `conversacion_id` | `INT` | No | — | → `Conversacion.id` (borra en cascada) |  Conversación a la que pertenece |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `estado` | `VARCHAR(10)` | No | por defecto `'aceptada'`; `CHECK estado IN ('solicitud', 'aceptada')` | — |  Estado del vínculo (ver valores permitidos) |
| `ultima_lectura` | `TIMESTAMP` | Sí | — | — |  Id del último mensaje leído (sirve para contar no leídos) |
| `fecha_ingreso` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo entró a la conversación |
| `oculta_hasta` | `INT` | Sí | — | — | mensajes con id <= este no se ven (chat eliminado) |

**Restricciones de tabla:**
- `PRIMARY KEY (conversacion_id, usuario_id)`

### `mensaje`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `conversacion_id` | `INT` | No | — | → `Conversacion.id` (borra en cascada) |  Conversación a la que pertenece |
| `emisor_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario que envió el mensaje |
| `texto` | `VARCHAR(1000)` | Sí | — | — |  Texto del mensaje (puede ser NULL si solo comparte un post o story) |
| `post_id` | `INT` | Sí | — | → `Post.id` (al borrar queda NULL) | post compartido |
| `story_id` | `INT` | Sí | — | → `Story.id` (al borrar queda NULL) | respuesta (con texto) o story reenviada |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

### `notificacion`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) | destinatario |
| `actor_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) | quién la generó |
| `tipo` | `VARCHAR(20)` | No | — | — |  Tipo de contenido o de evento (ver valores permitidos) |
| `post_id` | `INT` | Sí | — | → `Post.id` (borra en cascada) |  Post relacionado |
| `comentario_id` | `INT` | Sí | — | → `Comentario.id` (borra en cascada) |  Comentario relacionado con la notificación |
| `album_id` | `INT` | Sí | — | → `Album.id` (borra en cascada) |  Álbum relacionado |
| `story_id` | `INT` | Sí | — | → `Story.id` (borra en cascada) |  Story relacionada |
| `leida` | `BOOLEAN` | No | por defecto `FALSE` | — |  `true` si el usuario ya la vio |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `'seguidor_nuevo', 'solicitud', 'solicitud_aceptada'`
- `'like', 'comentario', 'invitacion_album'`
- `'mencion', 'mencion_comentario', 'like_story', 'mencion_story'))`
- `CHECK (usuario_id <> actor_id)`

### `refresh_token`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador de la sesión (cadena de rotación en `familia`) |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `token_hash` | `CHAR(64)` | No | único | — | sha256 del token, nunca el token |
| `familia` | `UUID` | No | — | — | cadena de rotación (detecta reuso) |
| `expira_en` | `TIMESTAMP` | No | — | — |  Cuándo vence el token |
| `revocado_en` | `TIMESTAMP` | Sí | — | — |  Cuándo se revocó (NULL = vigente) |
| `creado_en` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se emitió |

### `password_reset`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `token_hash` | `CHAR(64)` | No | único | — |  sha256 del token enviado por mail (el token en sí no se guarda) |
| `expira_en` | `TIMESTAMP` | No | — | — |  Cuándo vence el token |
| `usado_en` | `TIMESTAMP` | Sí | — | — |  Cuándo se usó (NULL = sin usar) |
| `creado_en` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se creó |

### `afinidad_usuario`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario para el que se calculó la similitud |
| `similar_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario parecido (por likes en común) |
| `score` | `REAL` | No | `CHECK score > 0` | — | similitud coseno de likes (0, 1] |
| `calculado_en` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo se calculó la similitud |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, similar_id)`
- `CHECK (usuario_id <> similar_id)`

### `repost`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) | quién republica |
| `post_id` | `INT` | No | — | → `Post.id` (borra en cascada) |  Post relacionado |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, post_id)`

### `album_item_like`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `item_id` | `INT` | No | — | → `album_item.id` (borra en cascada) |  Foto/video del álbum relacionado |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, item_id)`

### `album_item_comentario`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `id` | `SERIAL` | No | PK | — |  Identificador autoincremental del registro |
| `item_id` | `INT` | No | — | → `album_item.id` (borra en cascada) |  Foto/video del álbum relacionado |
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `texto` | `VARCHAR(300)` | No | `CHECK length(trim(texto)) > 0` | — |  Contenido de texto (comentario, mensaje o comentario de álbum) |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

### `story_like`

| Columna | Tipo | ¿Nulo? | Reglas / valores permitidos | Relación | Qué guarda |
|---|---|---|---|---|---|
| `usuario_id` | `INT` | No | — | → `Usuario.id` (borra en cascada) |  Usuario dueño/autor del registro (o quien realiza la acción) |
| `story_id` | `INT` | No | — | → `Story.id` (borra en cascada) |  Story relacionada |
| `fecha` | `TIMESTAMP` | No | por defecto `CURRENT_TIMESTAMP` | — |  Cuándo ocurrió la acción |

**Restricciones de tabla:**
- `PRIMARY KEY (usuario_id, story_id)`

## Notas de diseño y reglas

### Entidades de la consigna

| Tabla | HU | Descripción |
|---|---|---|
| `Usuario` | HU1 | Cuenta. `username` solo admite `[a-z0-9._]`. `es_privada` arranca en `false`. **EXTRA:** `password_hash` para el login. |
| `Post` | HU2 | Foto con descripción (máx. 2200). `fecha_publicacion` automática. |
| `Comentario` | HU5 | Máx. 300 caracteres, no puede ser vacío. **EXTRA:** `respuesta_a` (otro comentario del mismo post, se borra en cascada) y adjunto `media_url` + `media_tipo` ∈ `imagen`, `gif`, `sticker` (en sticker es el emoji); con adjunto el texto puede quedar vacío. |
| `Story` | HU7 | `fecha_vencimiento` = publicación + 24 h, calculada por la base. Las vencidas **no se borran**: se filtran en las consultas y quedan en el archivo del dueño. |
| `Hashtag` | HU2, HU11 | `nombre` único y en minúsculas. |
| `Bloqueo` | HU10 | Un bloqueo por par (`UNIQUE`), no se puede bloquear a uno mismo. |

### Relaciones N a M de la consigna

| Tabla | HU | Clave | Notas |
|---|---|---|---|
| `seguidores` | HU3, HU4 | (`seguidor_id`, `seguido_id`) | `estado` ∈ `pendiente`, `aceptado`. No se puede seguir a uno mismo. |
| `likes` | HU5 | (`usuario_id`, `post_id`) | Un like por usuario por post. |
| `hashtags_post` | HU2, HU11 | (`post_id`, `hashtag_id`) | |
| `vistas_story` | HU9 | (`usuario_id`, `story_id`) | Una vista por usuario por story. |
| `mejores_amigos` | HU8 | (`usuario_id`, `amigo_id`) | |

### EXTRA: destacadas ordenables

| Tabla | Descripción |
|---|---|
| `Destacada` | Colección de stories del usuario. `orden` define su posición en el perfil. `portada_url` en `NULL` usa la primera story visible. |
| `destacada_story` | Stories dentro de una destacada, con su propio `orden`. |

- **Mismo dueño garantizado por la base:** `destacada_story` repite `usuario_id` y usa FK compuestas contra `Destacada(id, usuario_id)` y `Story(id, usuario_id)`. No se puede destacar la story de otra persona.
- **Reordenar:** los `UNIQUE (… orden)` son `DEFERRABLE INITIALLY DEFERRED`, así que se puede reasignar todo el orden dentro de una transacción sin choques intermedios.
- **Destacar mantiene la story viva:** una destacada puede apuntar a una story vencida. La consulta de destacadas no filtra por `fecha_vencimiento`.
- **Story de mejores amigos:** destacarla no la hace pública. Solo la ven el dueño y los de su lista `mejores_amigos`. Para los demás esa story se omite, y si no queda ninguna visible la destacada se oculta. *(Regla del service.)*

### EXTRA: álbumes compartidos

| Tabla | Descripción |
|---|---|
| `Album` | Álbum con título, creador y portada (`NULL` = primer item). |
| `album_miembro` | Participantes. `rol` ∈ `admin`, `miembro`; `estado` ∈ `pendiente`, `aceptado` (invitación). |
| `album_item` | Fotos subidas al álbum por cualquier miembro aceptado. |

- `album_item` es independiente de `Post`: lo subido a un álbum no aparece en el perfil, el feed ni los hashtags.
- **Visibilidad:** lo ven los miembros `aceptado` y los seguidores `aceptado` de cualquier miembro `aceptado` (salvo bloqueo con el creador). Solo los miembros suben items.

Reglas del service:

- El creador entra como `admin` con estado `aceptado`.
- Solo los miembros `aceptado` suben items.
- Invitar crea una fila `pendiente`; el invitado acepta o rechaza. No se puede invitar a alguien con quien existe un `Bloqueo` en cualquier sentido.
- Borra un item su autor o un admin. Solo un admin quita miembros o borra el álbum.
- Si el último admin se va, el rol pasa al miembro más antiguo.

### EXTRA: Reels

Un reel es un `Post` con `tipo = 'reel'` y `url_video` obligatorio (`url_imagen` es la portada). Así comparte likes, comentarios, hashtags, feed y estadísticas sin tablas duplicadas. La base garantiza `tipo = 'reel'` ⇔ `url_video IS NOT NULL`.

`Usuario.reels_desactivados = true` saca los reels del feed y del explorar de ese usuario.

### EXTRA: DMs

| Tabla | Descripción |
|---|---|
| `Conversacion` | 1 a 1 o grupal (`es_grupal`, `nombre`). |
| `conversacion_participante` | `estado` ∈ `solicitud`, `aceptada`; `ultima_lectura` para contar no leídos. |
| `Mensaje` | `texto`, `post_id` (post compartido; si se borra el post queda `NULL`), `story_id`, `respuesta_a_id`, `editado_en`, adjunto `media_url` + `media_tipo` (`imagen`, `gif`, `sticker`) y `album_id` (invitación a un álbum: la manda el backend al invitar; se borra con el álbum). |

Reglas del service: una conversación 1 a 1 por par; si el destinatario no sigue al emisor entra como `solicitud`; con bloqueo no se puede escribir; compartir un post respeta su privacidad.

### EXTRA: cuentas, notificaciones y sesiones

| Tabla / columna | Descripción |
|---|---|
| `Usuario.eliminado_en` | Borrado lógico. Con valor, la cuenta no puede loguearse y desaparece de todas las consultas (perfil, posts, listas, contadores, likes, comentarios, búsqueda, notificaciones). |
| `Post.fecha_edicion`, `Comentario.fecha_edicion` | Última edición. |
| `Notificacion` | Destinatario, `actor`, `tipo` y referencia opcional a post / comentario / álbum; `leida`. |
| `afinidad_usuario` | Similitud entre usuarios para el recomendador; la recalcula `python -m src.jobs.recalcular_afinidad`. |
| `refresh_token` | sha256 del token, `familia` (cadena de rotación), `expira_en`, `revocado_en`. |
| `Usuario.token_version` | Va en el access token (claim `tv`). Cerrar sesión o cambiar la contraseña la suben e invalidan los access tokens anteriores. |
| `guardados` | Posts guardados por cada usuario (`usuario_id`, `post_id`, `fecha`). Solo los ve el dueño. |
| `anuncio`, `anuncio_oculto` | Anuncios del feed (`anunciante`, `logo`, `url_imagen`, `titulo`, `texto`, `cta`, `url_destino`, `activo`) y los que cada cuenta ocultó. |
| `album_item_comentario` | Además del texto: `respuesta_a`, `media_url`, `media_tipo` (como `Comentario`). |

### Reglas que no están en la base (van en los services)

| Regla | HU |
|---|---|
| Hashtags: detectar `#palabra` en la descripción y crear los que no existan. | HU2 |
| Cuenta pública → seguimiento `aceptado`; privada → `pendiente`. Al pasar a pública, las pendientes se aceptan. | HU3, HU4 |
| Permisos de ver, dar like y comentar (privacidad + bloqueos). | HU4, HU5, HU10 |
| Solo el autor del comentario o el dueño del post pueden borrarlo. | HU5 |
| Solo se agrega a mejores amigos a quien te sigue (`aceptado`); si deja de seguirte, sale de la lista. | HU8 |
| El dueño no cuenta como vista de su propia story. | HU9 |
| Bloquear elimina el seguimiento en ambos sentidos y la relación de mejores amigos. | HU10 |
| Tendencias: top 10 de las últimas 24 h, solo cuentas públicas. | HU11 |

### Crear la base

```bash
createdb instagram
psql instagram -f backend/src/db/tables.sql
```

Una base creada con una versión anterior del script se actualiza aplicando, en orden, los archivos de `backend/src/db/migrations/` que le falten.
