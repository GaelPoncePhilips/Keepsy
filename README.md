# Keepsy

Red social para compartir fotos, reels, stories y álbumes con tu gente. Tiene la **estructura de Instagram** (feed, stories, reels, perfil, mensajes directos) con una **piel propia Material 3 Expressive**: superficies de vidrio oscuro color vino, formas orgánicas ("blobs") y movimiento con resortes. Se usa desde el navegador y se puede **instalar como app (PWA)** en el celular.

Demo en producción: <https://keepsy.gaelcloud.org>

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/API.md`](docs/API.md) | Los 105 endpoints: qué hacen, qué parámetros reciben y qué devuelven |
| [`docs/MODELO_DATOS.md`](docs/MODELO_DATOS.md) | Las 27 tablas: columnas, tipos, valores permitidos y relaciones |
| [`docs/RECOMENDACIONES.md`](docs/RECOMENDACIONES.md) | Algoritmo de recomendación en detalle |
| [`docs/DISENO.md`](docs/DISENO.md) | Decisiones de diseño de la interfaz |
| [`backend/README.md`](backend/README.md) · [`frontend/README.md`](frontend/README.md) | Puesta en marcha de cada parte |

## Tecnologías

| Parte | Stack |
|---|---|
| **Frontend** | React 19, TypeScript estricto, Vite, React Router, Tailwind CSS 4, Zustand, Material Color Utilities (esquema de color HCT). PWA con service worker. Gestor de paquetes: Bun |
| **Backend** | Python, FastAPI, SQLAlchemy, Pydantic, JWT (access + refresh con rotación), bcrypt, Pillow |
| **Base de datos** | PostgreSQL |
| **Despliegue** | NAS propio: `deploy-nas.sh` compila el frontend, sube el backend y lo deja como servicio systemd detrás de un servidor estático que hace de proxy de `/api` y `/media` |

### Cómo se hizo el frontend (IA)

El frontend se desarrolló con **Claude (Anthropic)** usando **Claude Code** como asistente de programación: generó los componentes React, las pantallas, el sistema de diseño (tokens de color, tipografía, animaciones), el editor de fotos y video, y la capa de servicios contra la API. Las decisiones de producto, el diseño de pantallas y la revisión del resultado fueron del equipo; Claude escribió y ajustó el código a partir de esas indicaciones.

## Puesta en marcha

```bash
./run.sh            # backend (:8000) + frontend (:5173) contra el backend real
./run.sh --mock     # solo el frontend, con un backend simulado en memoria
```

La primera vez hay que completar `backend/.env` (`DATABASE_URL`, `JWT_SECRET`) y crear la base:

```bash
psql "<url>" -f backend/src/db/tables.sql
```

Para publicar en el NAS: `./deploy-nas.sh` (publica Keepsy y el entorno de pruebas).

### Entorno de pruebas (`/test`)

<https://keepsy.gaelcloud.org/test> es la misma app con su propio backend y su propia base (`instragram_test`), con modo Dev: cambiar de cuenta sin contraseña, borrar cuentas y publicaciones, y en *Ajustes → Pull* traer una copia de la base de producción (borra todo lo que hubiera en la de pruebas). Nada de lo que se haga ahí afecta a Keepsy.

## Pantallas y qué se puede hacer en cada una

### Acceso
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Ingresar | `/login` | Iniciar sesión con email y contraseña |
| Registrarse | `/registro` | Crear una cuenta (usuario, email, nombre, contraseña) |

### Inicio y descubrimiento
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Inicio | `/` | Ver la bandeja de stories y el feed, que mezcla publicaciones de la gente que seguís con cuentas públicas; dar like, comentar, guardar, republicar y compartir por mensaje |
| Buscar | `/buscar` | Buscar personas por usuario o nombre, ver sugerencias de a quién seguir y hashtags en tendencia |
| Explorar | `/explorar` | Descubrir publicaciones de cuentas que no seguís, elegidas según tus intereses |
| Hashtag | `/hashtags/:nombre` | Ver todas las publicaciones de un hashtag |
| Publicación | `/p/:id` | Ver una publicación (carrusel de hasta 10 fotos), sus likes y comentarios; editarla o borrarla si es tuya |
| Keeps (reels) | `/reels`, `/reels/:id` | Ver videos cortos a pantalla completa con scroll vertical, sonido, like y comentarios |

### Crear
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Nueva publicación | `/crear/publicacion` | Subir una o varias fotos, editarlas (recorte, rotación, filtros, ajustes de color, texto y stickers), escribir descripción con #hashtags y @menciones, etiquetar personas |
| Nuevo Keep | `/crear/reel` | Subir un video, recortarlo y elegir la portada |
| Nueva story | `/crear/story` | Subir una foto (9:16), agregarle texto, mencionar personas y limitarla a **mejores amigos** |
| Nuevo álbum | `/albumes/nuevo` | Crear un álbum compartido e invitar amigos |

### Stories
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Visor de stories | `/stories/:usuarioId` | Avanzar tocando, saltar de persona deslizando, pausar con pulsación larga; responder por mensaje o con una reacción rápida; dar like. En tus propias stories se ve el ojo y el corazón con sus cantidades y **deslizando hacia arriba** se abre quién la vio y a quién le gustó; también destacar, descargar o eliminar |
| Destacadas | `/destacadas/:id` | Ver colecciones de stories guardadas en el perfil |
| Archivo | `/:usuario/archivo` | Ver las stories vencidas propias |

### Perfil
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Perfil | `/:usuario` | Ver foto, contadores, destacadas y pestañas: publicaciones, Keeps, álbumes, republicaciones y archivo. Seguir / dejar de seguir / pedir seguir (cuentas privadas), bloquear |
| Seguidores y seguidos | `/:usuario/seguidores`, `/seguidos` | Listar y seguir a otros desde la lista |
| Editar perfil | `/cuenta/editar` | Cambiar foto, nombre y bio |
| Álbum | `/albumes/:id` | Subir fotos y videos, dar like y comentar cada ítem, invitar o quitar miembros |

### Mensajes y avisos
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Mensajes directos | `/direct` | Chatear 1 a 1 o en grupo, compartir publicaciones y stories, ver no leídos, aceptar o rechazar solicitudes de mensaje, salir de un chat |
| Notificaciones | `/notificaciones` | Ver seguidores nuevos, solicitudes, likes, comentarios, menciones e invitaciones a álbumes; marcarlas como leídas |

### Cuenta
| Pantalla | Ruta | Qué se puede hacer |
|---|---|---|
| Ajustes | `/cuenta/ajustes` | Cuenta privada o pública, desactivar Keeps, cambiar contraseña, tema claro/oscuro/sistema, cerrar sesión, borrar la cuenta |
| Solicitudes de seguimiento | `/cuenta/solicitudes` | Aceptar o rechazar quién quiere seguirte |
| Mejores amigos | `/cuenta/mejores-amigos` | Armar la lista que puede ver tus stories exclusivas |
| Cuentas bloqueadas | `/cuenta/bloqueados` | Ver y desbloquear |
| No me siguen | `/cuenta/no-me-siguen` | Ver a quiénes seguís que no te siguen de vuelta |
| Estadísticas | `/cuenta/estadisticas` | Elegir un rango de fechas y ver el promedio de likes por publicación, la publicación con más likes y el seguidor que más likes dio |

## Diferencial

- **Diseño propio**: no es una copia visual de Instagram. La pantalla móvil es una lámina de vidrio con la forma de un blob, con huecos para fotos y stories y una barra inferior donde una "gota" envuelve la pestaña activa. Tema vino sobre negro profundo y menú radial para *Crear*.
- **Feed mezclado y justo**: el inicio combina lo de las personas que seguís con publicaciones de cuentas públicas, en un patrón fijo (amigo → interés → cercano → popular) para que ninguna categoría tape a las otras.
- **Stories con control fino**: audiencia "mejores amigos" con corona, likes, menciones, respuestas por mensaje, destacadas ordenables y archivo.
- **Álbumes colaborativos**: varias personas suben fotos y videos a un mismo álbum, con likes y comentarios por ítem; no aparecen en el feed.
- **Republicaciones** de publicaciones ajenas, visibles en el perfil y en el feed de tus seguidores.
- **Editor integrado** de fotos (recorte, filtros, texto, stickers) y de video, sin salir de la app.
- **Privacidad y bloqueos aplicados en toda la API**: una cuenta bloqueada es invisible y una privada solo se ve con solicitud aceptada.
- **Instalable (PWA)**, con aviso de instalación en iOS y funcionamiento sin recargar la página.
- **Borrado lógico y sesiones seguras**: refresh tokens con rotación (reusar uno viejo cierra la sesión entera) y solo se guarda su hash.

## Algoritmo de recomendación

El feed recomendado, la pestaña Explorar y las sugerencias de personas usan un **recomendador híbrido con decaimiento temporal**. El detalle completo está en [`docs/RECOMENDACIONES.md`](docs/RECOMENDACIONES.md); en resumen:

**1. Se arman cuatro categorías de candidatos**, cada una con su ventana de tiempo y su puntaje (todas las señales se normalizan entre 0 y 1):

| Categoría | De quién | Ventana | Puntaje |
|---|---|---|---|
| Amigo | Cuentas que sigo y me siguen | 36 h | `1 + 2·afinidad + 0.5·popularidad` |
| Cercano | Mi lista de mejores amigos | 36 h | igual que amigo |
| Popular | Cuentas que sigo pero no me siguen, y populares públicas | 72 h | `0.1 + 0.7·popularidad + 0.3·afinidad` |
| Interés | Cuentas públicas que no sigo | 7 días | `0.40·colaborativo + 0.30·hashtags + 0.15·likes de seguidos + 0.15·popularidad` |

- **afinidad**: cuántos likes y comentarios le di a ese autor en los últimos 30 días.
- **popularidad**: likes + 2·comentarios de las últimas 72 horas.
- **hashtags**: cuánto likeé esos hashtags en los últimos 30 días.
- **colaborativo**: lo que les gustó a las personas más parecidas a mí (ver 3).
- El puntaje se divide por un **decaimiento con la antigüedad** `(horas + 2)^exponente`: fuerte para amigos (1.8), medio para populares (1.3) y suave para intereses (1.2). Por eso un post de un amigo de hace 37 h ya no aparece aunque tenga muchos likes.

**2. Se intercalan las categorías** ya ordenadas, siguiendo el patrón `amigo → interés → cercano → popular → amigo → …`. Si una categoría se queda sin posts se saltea y nunca se repite una publicación. La paginación se aplica sobre la mezcla, así que las páginas son consistentes.

**3. Señal colaborativa precalculada.** Para cada usuario se guardan sus 50 más parecidos con la similitud del coseno sobre los likes de los últimos 30 días:

```
similitud(A, B) = likes en común / √(likes de A · likes de B)      (mínimo 2 en común)
```

Se calcula en una tarea programada (`python -m src.jobs.recalcular_afinidad`) porque comparar a todos contra todos en cada pedido sería muy caro.

**4. Personas a seguir** usa solo el grafo social:

```
puntaje = 3·seguidos en común + 2·(me sigue) + 0.5·ln(1 + seguidores)
```

En todos los casos se excluyen cuentas privadas que no sigo, bloqueos en cualquier sentido y cuentas borradas. Un usuario nuevo, sin historial, recibe igual contenido porque la popularidad cubre la falta de datos.

## Estructura del repositorio

```
backend/    API FastAPI (routers, services, repositories, schemas, dtos, db) y tests
frontend/   App React (features por pantalla, components/ui, services, stores, theme)
docs/       API, modelo de datos, recomendaciones y diseño
deploy/     Servicio y scripts para el NAS
seed/       Generador de datos de prueba (usuarios, posts e imágenes)
```
