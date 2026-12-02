-- 009: DMs — responder a un mensaje, reaccionar con emoji, editar y estado de entrega (enviado / recibido / leído).
-- Idempotente: se puede correr más de una vez.
BEGIN;

ALTER TABLE mensaje ADD COLUMN IF NOT EXISTS respuesta_a_id INT REFERENCES mensaje(id) ON DELETE SET NULL;
ALTER TABLE mensaje ADD COLUMN IF NOT EXISTS editado_en TIMESTAMP;

-- Último momento en que el participante abrió su bandeja o la conversación: "recibido". ultima_lectura = "leído".
ALTER TABLE conversacion_participante ADD COLUMN IF NOT EXISTS ultima_entrega TIMESTAMP;

-- Una reacción por persona y mensaje (reaccionar de nuevo la cambia).
CREATE TABLE IF NOT EXISTS mensaje_reaccion (
    mensaje_id INT NOT NULL REFERENCES mensaje(id) ON DELETE CASCADE,
    usuario_id INT NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    emoji      VARCHAR(16) NOT NULL,
    fecha      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (mensaje_id, usuario_id)
);

COMMIT;
