-- Datos demo para el listado y el registro de entregas.
-- Requisito: ejecutar primero migrate_delivery_detail_fields.sql en una base
-- existente para crear entrega.solicitud_id y entrega.responsable_dni.
--
-- DNI para probar en register_deliveries.html:
--   Titular con solicitud autorizada para hoy: 99000102
--   Responsable del retiro:                    99000104
--   Comida: Desayuno
--   Menú: General
--
-- DNI para probar el rechazo por fecha:
--   Titular con solicitud autorizada para mañana: 99000103
--   Responsable del retiro:                       99000104
--   Comida: Desayuno
--   Menú: General
--
-- El listado recibe una entrega ya registrada para el titular 99000101.
-- Usuario demo: demo_entregas. Contraseña: Demo1234!
-- Este script puede ejecutarse varias veces: no reinicia solicitudes que ya
-- se hayan modificado o entregado durante las pruebas.

BEGIN;

INSERT INTO sector (nombre, descripcion, activo, "fechaCreacion", "ultimaModificacion")
VALUES (
    'Sector demo entregas',
    'Sector utilizado para probar el listado y registro de entregas',
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
)
ON CONFLICT (nombre) DO UPDATE
SET activo = TRUE,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO rol (nombre)
VALUES ('Sector Comedor')
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO tipo_persona ("TipoPersona")
SELECT 'Residente'
WHERE NOT EXISTS (
    SELECT 1 FROM tipo_persona WHERE "TipoPersona" = 'Residente'
);

INSERT INTO tipo_menu (tipo)
VALUES ('GENERAL'::tipomenuenum)
ON CONFLICT (tipo) DO NOTHING;

INSERT INTO usuario (
    dni,
    "nombreUsuario",
    "nombreCompleto",
    email,
    contrasena,
    habilitado,
    rol_id,
    sector_id,
    "fechaCreacion",
    "ultimaModificacion"
)
SELECT
    'DEMO-ENTREGAS',
    'demo_entregas',
    'Usuario demo de entregas',
    'demo_entregas@ejemplo.local',
    'scrypt:32768:8:1$PowIQmuwSOOGd0SM$6b0bd4c7b1b1a943477aacd77f0854f2aa1194a5ac0c4403be3fb9027f2eed9c9b44bec7a36fb1e3046f9ea2ed5f481076690e35a260a951e9243e66d0935018',
    TRUE,
    r.rol_id,
    s.sector_id,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM rol AS r
CROSS JOIN sector AS s
WHERE r.nombre = 'Sector Comedor'
  AND s.nombre = 'Sector demo entregas'
ON CONFLICT ("nombreUsuario") DO UPDATE
SET "nombreCompleto" = EXCLUDED."nombreCompleto",
    email = EXCLUDED.email,
    contrasena = EXCLUDED.contrasena,
    habilitado = TRUE,
    rol_id = EXCLUDED.rol_id,
    sector_id = EXCLUDED.sector_id,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO persona (
    dni,
    "nombreCompleto",
    activo,
    "fechaCreacion",
    "ultimaModificacion",
    tipo_id,
    sector_id,
    "tipoMenu_id"
)
SELECT
    demo.dni,
    demo.nombre,
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    tp.tipo_persona_id,
    s.sector_id,
    tm.tipo_menu_id
FROM (
    VALUES
        ('99000101', 'Titular demo - entrega ya registrada'),
        ('99000102', 'Titular demo - solicitud para hoy'),
        ('99000103', 'Titular demo - solicitud para mañana'),
        ('99000104', 'Responsable demo de retiro')
) AS demo(dni, nombre)
CROSS JOIN sector AS s
CROSS JOIN tipo_persona AS tp
CROSS JOIN tipo_menu AS tm
WHERE s.nombre = 'Sector demo entregas'
  AND tp."TipoPersona" = 'Residente'
  AND tm.tipo = 'GENERAL'::tipomenuenum
ON CONFLICT (dni) DO UPDATE
SET "nombreCompleto" = EXCLUDED."nombreCompleto",
    activo = TRUE,
    tipo_id = EXCLUDED.tipo_id,
    sector_id = EXCLUDED.sector_id,
    "tipoMenu_id" = EXCLUDED."tipoMenu_id",
    "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO menu ("tipoMenu_id", "tipoComida", usuario_id)
SELECT
    tm.tipo_menu_id,
    'DESAYUNO'::tipocomida,
    u.user_id
FROM tipo_menu AS tm
CROSS JOIN usuario AS u
WHERE tm.tipo = 'GENERAL'::tipomenuenum
  AND u."nombreUsuario" = 'demo_entregas'
  AND NOT EXISTS (
      SELECT 1
      FROM menu AS existente
      WHERE existente."tipoMenu_id" = tm.tipo_menu_id
        AND existente."tipoComida" = 'DESAYUNO'::tipocomida
        AND existente.usuario_id = u.user_id
  );

INSERT INTO pedido (
    "Fecha",
    usuario_id,
    sector_id,
    estado,
    "fechaCreacion",
    "ultimaModificacion"
)
SELECT
    fechas.fecha,
    u.user_id,
    s.sector_id,
    'AUTORIZADO'::estadopedido,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM (
    VALUES
        (CURRENT_DATE),
        (CURRENT_DATE + 1)
) AS fechas(fecha)
CROSS JOIN usuario AS u
JOIN sector AS s ON s.sector_id = u.sector_id
WHERE u."nombreUsuario" = 'demo_entregas'
ON CONFLICT (sector_id, "Fecha") DO UPDATE
SET usuario_id = EXCLUDED.usuario_id,
    estado = 'AUTORIZADO'::estadopedido,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO autorizacion (
    resultado,
    fechahora,
    usuario_id,
    pedido_id
)
SELECT
    TRUE,
    CURRENT_TIMESTAMP,
    u.user_id,
    p.pedido_id
FROM pedido AS p
JOIN usuario AS u ON u."nombreUsuario" = 'demo_entregas'
JOIN sector AS s ON s.sector_id = p.sector_id
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" IN (CURRENT_DATE, CURRENT_DATE + 1)
ON CONFLICT (pedido_id) DO UPDATE
SET resultado = TRUE,
    fechahora = CURRENT_TIMESTAMP,
    usuario_id = EXCLUDED.usuario_id;

-- Solicitud para el listado. Se crea como ya entregada y queda vinculada
-- inequívocamente a su entrega mediante solicitud_id.
INSERT INTO solicitud_comida (
    pedido_id,
    persona_dni,
    menu_id,
    "tipoMenu_id",
    autorizacion_id,
    condicion,
    estado
)
SELECT
    p.pedido_id,
    '99000101',
    m.menu_id,
    m."tipoMenu_id",
    a.autorizacion_id,
    'REGULAR'::condicionsolicitud,
    TRUE
FROM pedido AS p
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
JOIN menu AS m ON m.usuario_id = p.usuario_id
JOIN tipo_menu AS tm ON tm.tipo_menu_id = m."tipoMenu_id"
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" = CURRENT_DATE
  AND m."tipoComida" = 'DESAYUNO'::tipocomida
  AND tm.tipo = 'GENERAL'::tipomenuenum
ON CONFLICT (pedido_id, persona_dni, "tipoMenu_id") DO UPDATE
SET menu_id = EXCLUDED.menu_id,
    autorizacion_id = EXCLUDED.autorizacion_id,
    condicion = EXCLUDED.condicion,
    estado = TRUE;

INSERT INTO entrega (
    autorizacion_id,
    usuario_id,
    persona_dni,
    solicitud_id,
    responsable_dni,
    fechahora,
    "fechaCreacion",
    "ultimaModificacion"
)
SELECT
    a.autorizacion_id,
    u.user_id,
    sc.persona_dni,
    sc.solicitud_id,
    '99000104',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM solicitud_comida AS sc
JOIN pedido AS p ON p.pedido_id = sc.pedido_id
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
JOIN usuario AS u ON u."nombreUsuario" = 'demo_entregas'
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" = CURRENT_DATE
  AND sc.persona_dni = '99000101'
  AND NOT EXISTS (
      SELECT 1 FROM entrega AS existente
      WHERE existente.solicitud_id = sc.solicitud_id
  );

-- Solicitud autorizada para probar el registro normal en register_deliveries.html.
INSERT INTO solicitud_comida (
    pedido_id,
    persona_dni,
    menu_id,
    "tipoMenu_id",
    autorizacion_id,
    condicion,
    estado
)
SELECT
    p.pedido_id,
    '99000102',
    m.menu_id,
    m."tipoMenu_id",
    a.autorizacion_id,
    'REGULAR'::condicionsolicitud,
    FALSE
FROM pedido AS p
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
JOIN menu AS m ON m.usuario_id = p.usuario_id
JOIN tipo_menu AS tm ON tm.tipo_menu_id = m."tipoMenu_id"
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" = CURRENT_DATE
  AND m."tipoComida" = 'DESAYUNO'::tipocomida
  AND tm.tipo = 'GENERAL'::tipomenuenum
ON CONFLICT (pedido_id, persona_dni, "tipoMenu_id") DO NOTHING;

-- Solicitud también autorizada, pero para mañana. El formulario la rechazará
-- porque el servicio solo permite registrar comidas del día actual.
INSERT INTO solicitud_comida (
    pedido_id,
    persona_dni,
    menu_id,
    "tipoMenu_id",
    autorizacion_id,
    condicion,
    estado
)
SELECT
    p.pedido_id,
    '99000103',
    m.menu_id,
    m."tipoMenu_id",
    a.autorizacion_id,
    'REGULAR'::condicionsolicitud,
    FALSE
FROM pedido AS p
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
JOIN menu AS m ON m.usuario_id = p.usuario_id
JOIN tipo_menu AS tm ON tm.tipo_menu_id = m."tipoMenu_id"
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" = CURRENT_DATE + 1
  AND m."tipoComida" = 'DESAYUNO'::tipocomida
  AND tm.tipo = 'GENERAL'::tipomenuenum
ON CONFLICT (pedido_id, persona_dni, "tipoMenu_id") DO NOTHING;

COMMIT;

-- Resultado esperado: las tres personas, los pedidos/autorizaciones y las
-- solicitudes demo. 99000101 debe aparecer en el listado de entregas.
SELECT
    p."Fecha" AS fecha_retiro,
    s.nombre AS sector,
    sc.persona_dni AS dni_titular,
    menu."tipoComida" AS tipo_comida,
    sc.estado AS ya_entregada,
    (e.entrega_id IS NOT NULL) AS aparece_en_listado
FROM solicitud_comida AS sc
JOIN pedido AS p ON p.pedido_id = sc.pedido_id
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN menu ON menu.menu_id = sc.menu_id
LEFT JOIN entrega AS e ON e.solicitud_id = sc.solicitud_id
WHERE s.nombre = 'Sector demo entregas'
  AND sc.persona_dni IN ('99000101', '99000102', '99000103')
ORDER BY p."Fecha", sc.persona_dni;
