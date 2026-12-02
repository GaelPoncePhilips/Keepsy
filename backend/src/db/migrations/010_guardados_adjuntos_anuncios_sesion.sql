-- 010: posts guardados, respuestas y adjuntos (imagen, gif, sticker) en comentarios y mensajes,
--      invitación a álbum por DM, anuncios y token_version (cerrar sesión invalida los access tokens).
-- Idempotente: se puede correr más de una vez.
BEGIN;

-- Sesión: el claim 'tv' del access token tiene que coincidir con token_version
ALTER TABLE Usuario ADD COLUMN IF NOT EXISTS token_version INT NOT NULL DEFAULT 0;

-- Guardados
CREATE TABLE IF NOT EXISTS guardados (
    usuario_id INT NOT NULL REFERENCES Usuario(id) ON DELETE CASCADE,
    post_id    INT NOT NULL REFERENCES Post(id)    ON DELETE CASCADE,
    fecha      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, post_id)
);
CREATE INDEX IF NOT EXISTS idx_guardados_usuario_fecha ON guardados (usuario_id, fecha DESC);

-- Comentarios: respuestas y adjuntos (en sticker media_url es el emoji)
ALTER TABLE Comentario DROP CONSTRAINT IF EXISTS comentario_texto_check;
ALTER TABLE Comentario ALTER COLUMN texto SET DEFAULT '';
ALTER TABLE Comentario ADD COLUMN IF NOT EXISTS respuesta_a INT REFERENCES Comentario(id) ON DELETE CASCADE;
ALTER TABLE Comentario ADD COLUMN IF NOT EXISTS media_url VARCHAR;
ALTER TABLE Comentario ADD COLUMN IF NOT EXISTS media_tipo VARCHAR(10) CHECK (media_tipo IN ('imagen', 'gif', 'sticker'));
ALTER TABLE Comentario DROP CONSTRAINT IF EXISTS comentario_contenido_check;
ALTER TABLE Comentario ADD CONSTRAINT comentario_contenido_check CHECK (length(trim(texto)) > 0 OR media_url IS NOT NULL);

-- Comentarios de items de álbum: lo mismo
ALTER TABLE album_item_comentario DROP CONSTRAINT IF EXISTS album_item_comentario_texto_check;
ALTER TABLE album_item_comentario ALTER COLUMN texto SET DEFAULT '';
ALTER TABLE album_item_comentario ADD COLUMN IF NOT EXISTS respuesta_a INT REFERENCES album_item_comentario(id) ON DELETE CASCADE;
ALTER TABLE album_item_comentario ADD COLUMN IF NOT EXISTS media_url VARCHAR;
ALTER TABLE album_item_comentario ADD COLUMN IF NOT EXISTS media_tipo VARCHAR(10) CHECK (media_tipo IN ('imagen', 'gif', 'sticker'));
ALTER TABLE album_item_comentario DROP CONSTRAINT IF EXISTS album_item_comentario_contenido_check;
ALTER TABLE album_item_comentario ADD CONSTRAINT album_item_comentario_contenido_check
    CHECK (length(trim(texto)) > 0 OR media_url IS NOT NULL);

-- Mensajes: adjuntos e invitación a álbum (el contenido mínimo lo valida la API, como en 005)
ALTER TABLE Mensaje ADD COLUMN IF NOT EXISTS media_url VARCHAR;
ALTER TABLE Mensaje ADD COLUMN IF NOT EXISTS media_tipo VARCHAR(10) CHECK (media_tipo IN ('imagen', 'gif', 'sticker'));
ALTER TABLE Mensaje ADD COLUMN IF NOT EXISTS album_id INT REFERENCES Album(id) ON DELETE CASCADE;

-- Notificación 'respuesta' (alguien respondió tu comentario)
ALTER TABLE Notificacion DROP CONSTRAINT IF EXISTS notificacion_tipo_check;
ALTER TABLE Notificacion ADD CONSTRAINT notificacion_tipo_check CHECK (tipo IN (
    'seguidor_nuevo', 'solicitud', 'solicitud_aceptada', 'like', 'comentario', 'invitacion_album',
    'mencion', 'mencion_comentario', 'like_story', 'mencion_story', 'respuesta'));

-- Anuncios
CREATE TABLE IF NOT EXISTS anuncio (
    id             SERIAL PRIMARY KEY,
    anunciante     VARCHAR(60)  NOT NULL,
    logo           VARCHAR(8),
    url_imagen     VARCHAR      NOT NULL,
    titulo         VARCHAR(100) NOT NULL,
    texto          VARCHAR(300),
    cta            VARCHAR(30)  NOT NULL,
    url_destino    VARCHAR      NOT NULL,
    activo         BOOLEAN   NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS anuncio_oculto (
    usuario_id INT NOT NULL REFERENCES Usuario(id) ON DELETE CASCADE,
    anuncio_id INT NOT NULL REFERENCES anuncio(id) ON DELETE CASCADE,
    PRIMARY KEY (usuario_id, anuncio_id)
);

INSERT INTO anuncio (anunciante, logo, url_imagen, titulo, texto, cta, url_destino)
SELECT * FROM (VALUES
    ('Café del Puerto', '☕', 'https://picsum.photos/seed/keepsy-ad-cafe/1080/1080', '2x1 en cafés de especialidad', 'Todos los martes en nuestras sucursales. Mostrá este anuncio en caja.', 'Ver sucursales', 'https://example.com/cafe'),
    ('RunFast', '👟', 'https://picsum.photos/seed/keepsy-ad-run/1080/1080', 'Zapatillas para tu próximo 10K', 'Envío gratis y 6 cuotas sin interés.', 'Comprar', 'https://example.com/run'),
    ('Mochila Viajes', '✈️', 'https://picsum.photos/seed/keepsy-ad-viaje/1080/1080', 'Escapadas de fin de semana', 'Paquetes a la costa y a las sierras desde $89.000.', 'Ver paquetes', 'https://example.com/viajes'),
    ('Aprendé Foto', '📷', 'https://picsum.photos/seed/keepsy-ad-foto/1080/1080', 'Curso online de fotografía con celular', 'Sacá mejores fotos para tus álbumes en 4 clases cortas.', 'Inscribirme', 'https://example.com/foto')
) AS v(anunciante, logo, url_imagen, titulo, texto, cta, url_destino)
WHERE NOT EXISTS (SELECT 1 FROM anuncio);

COMMIT;
