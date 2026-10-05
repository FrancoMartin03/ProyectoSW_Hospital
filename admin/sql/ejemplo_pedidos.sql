-- Prepara datos demo mínimos y carga 10 pedidos para listarlos.
-- Es idempotente: conserva los registros si ya existen y actualiza los usuarios demo.
-- Usuario demo: demo_sector_1 a demo_sector_5. Contraseña: Demo1234!

BEGIN;

WITH rol_demo AS (
    INSERT INTO rol (nombre)
    VALUES ('Usuario demo pedidos')
    ON CONFLICT (nombre) DO UPDATE SET nombre = EXCLUDED.nombre
    RETURNING rol_id
),
sectores_demo AS (
    INSERT INTO sector (nombre, descripcion, activo, "fechaCreacion", "ultimaModificacion")
    VALUES
        ('Administración', 'Sector de ejemplo', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
        ('Cocina', 'Sector de ejemplo', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
        ('Logística', 'Sector de ejemplo', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
        ('Mantenimiento', 'Sector de ejemplo', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
        ('Recepción', 'Sector de ejemplo', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
    ON CONFLICT (nombre) DO UPDATE
        SET activo = TRUE,
            "ultimaModificacion" = CURRENT_TIMESTAMP
    RETURNING sector_id, nombre
),
usuarios_demo AS (
    INSERT INTO usuario
        (dni, "nombreUsuario", "nombreCompleto", email, contrasena, habilitado,
         rol_id, sector_id, "fechaCreacion", "ultimaModificacion")
    SELECT
        'DEMO-' || s.sector_id,
        'demo_sector_' || row_number() OVER (ORDER BY s.sector_id),
        'Usuario demo - ' || s.nombre,
        'demo_sector_' || row_number() OVER (ORDER BY s.sector_id) || '@ejemplo.local',
        'scrypt:32768:8:1$PowIQmuwSOOGd0SM$6b0bd4c7b1b1a943477aacd77f0854f2aa1194a5ac0c4403be3fb9027f2eed9c9b44bec7a36fb1e3046f9ea2ed5f481076690e35a260a951e9243e66d0935018',
        TRUE,
        r.rol_id,
        s.sector_id,
        CURRENT_TIMESTAMP,
        CURRENT_TIMESTAMP
    FROM sectores_demo AS s
    CROSS JOIN rol_demo AS r
    ON CONFLICT ("nombreUsuario") DO UPDATE
        SET "nombreCompleto" = EXCLUDED."nombreCompleto",
            email = EXCLUDED.email,
            contrasena = EXCLUDED.contrasena,
            habilitado = TRUE,
            rol_id = EXCLUDED.rol_id,
            sector_id = EXCLUDED.sector_id,
            "ultimaModificacion" = CURRENT_TIMESTAMP
    RETURNING user_id, sector_id
),
ejemplos AS (
    SELECT n,
           (CURRENT_DATE + n)::date AS fecha,
           CASE (n - 1) % 3
               WHEN 0 THEN 'CONFIRMADO'::estadopedido
               WHEN 1 THEN 'AUTORIZADO'::estadopedido
               ELSE 'RECHAZADO'::estadopedido
           END AS estado,
           s.sector_id,
           u.user_id AS usuario_id
    FROM generate_series(1, 10) AS serie(n)
    JOIN LATERAL (
        SELECT sector_id
        FROM sectores_demo
        ORDER BY sector_id
        OFFSET ((n - 1) % 5)
        LIMIT 1
    ) AS s ON TRUE
    JOIN usuarios_demo AS u ON u.sector_id = s.sector_id
)
INSERT INTO pedido ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT fecha, usuario_id, sector_id, estado, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM ejemplos
ON CONFLICT (sector_id, "Fecha") DO UPDATE
SET usuario_id = EXCLUDED.usuario_id,
    estado = EXCLUDED.estado,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

COMMIT;

-- Comprueba los pedidos de ejemplo:
SELECT p.pedido_id, p."Fecha", s.nombre AS sector, p.estado, u."nombreCompleto" AS usuario
FROM pedido AS p
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN usuario AS u ON u.user_id = p.usuario_id
WHERE s.nombre IN ('Administración', 'Cocina', 'Logística', 'Mantenimiento', 'Recepción')
  AND p."Fecha" BETWEEN CURRENT_DATE + 1 AND CURRENT_DATE + 10
ORDER BY p."Fecha", s.nombre;
