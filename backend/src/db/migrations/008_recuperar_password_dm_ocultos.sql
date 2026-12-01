-- 008: recuperar contraseña por email, "eliminar chat" que solo oculta (el otro puede seguir escribiendo)
-- y fusión de conversaciones 1 a 1 duplicadas.
BEGIN;

CREATE TABLE IF NOT EXISTS password_reset (
    id          SERIAL PRIMARY KEY,
    usuario_id  INT NOT NULL REFERENCES Usuario(id) ON DELETE CASCADE,
    token_hash  CHAR(64)  NOT NULL UNIQUE,   -- sha256 del token, nunca el token
    expira_en   TIMESTAMP NOT NULL,
    usado_en    TIMESTAMP,
    creado_en   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_password_reset_usuario ON password_reset (usuario_id);

-- Mensajes con id <= oculta_hasta no se ven para ese participante (NULL = todos visibles).
ALTER TABLE conversacion_participante ADD COLUMN IF NOT EXISTS oculta_hasta INT;

-- Pares 1 a 1 con varias conversaciones: los mensajes pasan a la más vieja y las demás se borran.
CREATE TEMP TABLE _par ON COMMIT DROP AS
SELECT c.id, min(p.usuario_id) AS a, max(p.usuario_id) AS b
FROM conversacion c JOIN conversacion_participante p ON p.conversacion_id = c.id
WHERE NOT c.es_grupal GROUP BY c.id HAVING count(*) = 2;

CREATE TEMP TABLE _dup ON COMMIT DROP AS
SELECT id, min(id) OVER (PARTITION BY a, b) AS keep FROM _par;

UPDATE mensaje m SET conversacion_id = d.keep FROM _dup d WHERE m.conversacion_id = d.id AND d.id <> d.keep;
-- Si en la duplicada alguien tenía la solicitud aceptada y en la que queda no, se respeta lo aceptado.
UPDATE conversacion_participante k SET estado = 'aceptada'
FROM _dup d JOIN conversacion_participante x ON x.conversacion_id = d.id
WHERE d.id <> d.keep AND k.conversacion_id = d.keep AND k.usuario_id = x.usuario_id AND x.estado = 'aceptada';
DELETE FROM conversacion WHERE id IN (SELECT id FROM _dup WHERE id <> keep);

COMMIT;
