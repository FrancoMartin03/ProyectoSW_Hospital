-- Migración Etapa 2 - Módulo de Autorización
-- Agrega: condición nullable, motivo de rechazo, marca de sector Residentes e historial.
-- Es idempotente: se puede correr más de una vez sin errores ni cambios extra.
BEGIN;

-- 1. Los almuerzos de residentes no tienen condición Regular/Excepción
ALTER TABLE solicitud_comida ALTER COLUMN condicion DROP NOT NULL;

-- 2. Datos del rechazo en el pedido
ALTER TABLE pedido ADD COLUMN IF NOT EXISTS motivo_rechazo VARCHAR(255);
ALTER TABLE pedido ADD COLUMN IF NOT EXISTS rechazado_por_id INTEGER REFERENCES usuario(user_id);

-- 3. Marca del sector Residentes (uno solo)
ALTER TABLE sector ADD COLUMN IF NOT EXISTS es_residentes BOOLEAN NOT NULL DEFAULT FALSE;
CREATE UNIQUE INDEX IF NOT EXISTS uq_sector_unico_residentes ON sector (es_residentes) WHERE es_residentes;

-- 4. Historial de autorizaciones
-- estadosolicitud es el tipo enum que SQLAlchemy ya creó para SolicitudComida.estado
-- (guarda los nombres: PENDIENTE, AUTORIZADA, RECHAZADA, ENTREGADA).
CREATE TABLE IF NOT EXISTS historial_autorizacion (
    historial_id    SERIAL PRIMARY KEY,
    solicitud_id    INTEGER NOT NULL REFERENCES solicitud_comida(solicitud_id) ON DELETE CASCADE,
    pedido_id       INTEGER NOT NULL REFERENCES pedido(pedido_id),
    usuario_id      INTEGER NOT NULL REFERENCES usuario(user_id),
    operacion       VARCHAR(20) NOT NULL,
    estado_anterior estadosolicitud NOT NULL,
    estado_nuevo    estadosolicitud NOT NULL,
    fechahora       TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

COMMIT;
