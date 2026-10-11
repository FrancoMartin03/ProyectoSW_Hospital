-- Ejecutar una sola vez sobre la base existente antes de desplegar el nuevo código.
-- Los campos quedan NULL para entregas históricas cuando no se puede recuperar
-- de forma inequívoca el vínculo con la solicitud o el responsable del retiro.
ALTER TABLE entrega
    ADD COLUMN solicitud_id INTEGER,
    ADD COLUMN responsable_dni VARCHAR(20),
    ADD CONSTRAINT fk_entrega_solicitud
        FOREIGN KEY (solicitud_id) REFERENCES solicitud_comida (solicitud_id),
    ADD CONSTRAINT fk_entrega_responsable
        FOREIGN KEY (responsable_dni) REFERENCES persona (dni);

-- Recuperar el tipo de comida histórico solo si existe exactamente una solicitud
-- para la misma autorización y persona. Los casos ambiguos permanecen sin vínculo.
WITH solicitudes_unicas AS (
    SELECT
        e.entrega_id,
        MIN(s.solicitud_id) AS solicitud_id
    FROM entrega AS e
    JOIN solicitud_comida AS s
        ON s.autorizacion_id = e.autorizacion_id
       AND s.persona_dni = e.persona_dni
    WHERE e.solicitud_id IS NULL
    GROUP BY e.entrega_id
    HAVING COUNT(*) = 1
)
UPDATE entrega AS e
SET solicitud_id = su.solicitud_id
FROM solicitudes_unicas AS su
WHERE e.entrega_id = su.entrega_id;
