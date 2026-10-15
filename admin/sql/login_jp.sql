-- Compatibilidad con bases anteriores al enum EstadoSolicitud y a la relación
-- Entrega-SolicitudComida. Los nombres/valores del enum coinciden con los
-- definidos por SQLAlchemy: estadosolicitud(PENDIENTE, AUTORIZADA, RECHAZADA, ENTREGADA).
BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_type AS t
        JOIN pg_namespace AS n ON n.oid = t.typnamespace
        WHERE t.typname = 'estadosolicitud'
          AND n.nspname = current_schema()
    ) THEN
        CREATE TYPE estadosolicitud AS ENUM (
            'PENDIENTE',
            'AUTORIZADA',
            'RECHAZADA',
            'ENTREGADA'
        );
    END IF;
END;
$$;

DO $$
DECLARE
    estado_tipo TEXT;
BEGIN
    SELECT udt_name
    INTO estado_tipo
    FROM information_schema.columns
    WHERE table_schema = current_schema()
      AND table_name = 'solicitud_comida'
      AND column_name = 'estado';

    IF estado_tipo = 'bool' THEN
        ALTER TABLE solicitud_comida
            ALTER COLUMN estado DROP DEFAULT,
            ALTER COLUMN estado TYPE estadosolicitud
            USING CASE
                WHEN estado THEN 'ENTREGADA'::estadosolicitud
                ELSE 'PENDIENTE'::estadosolicitud
            END;
        ALTER TABLE solicitud_comida
            ALTER COLUMN estado SET DEFAULT 'PENDIENTE'::estadosolicitud,
            ALTER COLUMN estado SET NOT NULL;

        UPDATE solicitud_comida AS sc
        SET estado = 'AUTORIZADA'::estadosolicitud
        FROM pedido AS p
        JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
        WHERE sc.pedido_id = p.pedido_id
          AND sc.estado = 'PENDIENTE'::estadosolicitud
          AND p.estado = 'AUTORIZADO'::estadopedido
          AND a.resultado IS TRUE;

        UPDATE solicitud_comida AS sc
        SET estado = 'RECHAZADA'::estadosolicitud
        FROM pedido AS p
        WHERE sc.pedido_id = p.pedido_id
          AND sc.estado = 'PENDIENTE'::estadosolicitud
          AND p.estado = 'RECHAZADO'::estadopedido;
    END IF;
END;
$$;

-- Los booleanos históricos FALSE no permiten saber por sí solos si una
-- solicitud estaba pendiente o autorizada: la inferencia anterior solo corre
-- durante la conversión, y los demás casos se conservan como PENDIENTE.

-- Campos ya usados por el modelo Entrega actual.
ALTER TABLE entrega
    ADD COLUMN IF NOT EXISTS solicitud_id INTEGER,
    ADD COLUMN IF NOT EXISTS responsable_dni VARCHAR(20);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint AS c
        WHERE c.contype = 'f'
          AND c.conrelid = 'entrega'::regclass
          AND c.confrelid = 'solicitud_comida'::regclass
          AND c.conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'entrega'::regclass AND attname = 'solicitud_id')
          ]::smallint[]
    ) THEN
        ALTER TABLE entrega
            ADD CONSTRAINT fk_entrega_solicitud
            FOREIGN KEY (solicitud_id)
            REFERENCES solicitud_comida (solicitud_id);
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint AS c
        WHERE c.contype = 'f'
          AND c.conrelid = 'entrega'::regclass
          AND c.confrelid = 'persona'::regclass
          AND c.conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'entrega'::regclass AND attname = 'responsable_dni')
          ]::smallint[]
    ) THEN
        ALTER TABLE entrega
            ADD CONSTRAINT fk_entrega_responsable
            FOREIGN KEY (responsable_dni)
            REFERENCES persona (dni);
    END IF;
END;
$$;

-- ==========================================
-- 1. INSERTAR ROLES DEL SISTEMA
-- ==========================================

INSERT INTO rol (nombre) 
VALUES 
    ('Administrador'), 
    ('Jefe de Servicio'), 
    ('Servicio de Alimentación'), 
    ('Sector Comedor')
ON CONFLICT (nombre) DO NOTHING;

-- ==========================================
-- 2. INSERTAR PERMISOS GLOBALES DEL SISTEMA
-- ==========================================
INSERT INTO permiso ("nombrePermiso") VALUES 
    ('gestionar_usuarios'),
    ('gestionar_sectores'),
    ('gestionar_personal'),
    ('gestionar_cupos'),
    ('gestionar_pedidos'),
    ('gestionar_entregas/pedidos'),
    ('autorizar_pedidos'),
    ('registrar_entregas'),
    ('listar_entregas'),
    ('ver_reportes'),
    ('ver_configuracion_general'),
    ('ver_resumenes'),
    ('ver_resumen_entregas'),
    ('ver_resumen_pedidos'),
    ('ver_resumen_autorizaciones'),
    ('ver_comidas_autorizadas'),
    ('ver_cupos'),
    ('listar_sectores'),
    ('listar_sector_especifico'),
    ('crear_sector'),
    ('editar_sector'),
    ('ver_personal_sector'),
    ('eliminar_sector')
ON CONFLICT ("nombrePermiso") DO NOTHING;

-- ==========================================
-- 3. ASIGNAR PERMISOS A CADA ROL
-- ==========================================

-- A. Administrador: Acceso total a la aplicación privada y configuración general
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Administrador'
ON CONFLICT DO NOTHING;

-- B. Jefe de Servicio: Gestión de pedidos y personal de su sector
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Jefe de Servicio' 
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_pedidos', 'ver_reportes', 'ver_configuracion_general', 'ver_cupos','ver_resumenes','ver_resumen_pedidos','listar_sector_especifico','ver_personal_sector')
ON CONFLICT DO NOTHING;

-- C. Servicio de Alimentación: Gestión de cupos, autorización de pedidos y reportes consolidados
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Servicio de Alimentación' 
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_cupos', 'autorizar_pedidos', 'ver_reportes', 'ver_configuracion_general', 'gestionar_entregas/pedidos','registrar_entregas','listar_entregas','ver_resumen_entregas','ver_comidas_autorizadas', 'ver_cupos','ver_resumenes', 'ver_resumen_autorizaciones', 'ver_resumen_pedidos','listar_sector','listar_sector_especifico','ver_personal_sector')
ON CONFLICT DO NOTHING;

-- D. Sector Comedor: Consulta de autorizaciones, registro físico de entregas y resúmenes
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Sector Comedor' 
  AND p."nombrePermiso" IN ('registrar_entregas', 'ver_reportes', 'ver_configuracion_general','gestionar_entregas/pedidos','listar_entregas','ver_resumen_entregas','ver_comidas_autorizadas', 'ver_cupos', 'listar_sector','listar_sector_especifico','ver_personal_sector')
ON CONFLICT DO NOTHING;

-- ==========================================
-- 4. INSERTAR USUARIO ADMINISTRADOR POR DEFECTO
-- ==========================================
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
    '12345678', 
    'admin', 
    'Super Administrador', 
    'admin@hospital.com', 
    '$2b$12$Bt9TLQD9dLJfEpsqZrxlV.Dj3IPODEwgSqspunKgizgCTCEXp/wQy'', -- Contraseña encriptada: admin123
    true, 
    rol_id, 
    NULL,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM rol 
WHERE nombre = 'Administrador'
ON CONFLICT (email) DO NOTHING;

-- ==========================================
-- 5. DATOS DEMO PARA PROBAR AUTORIZAR/RECHAZAR
-- ==========================================
-- Usuario: demo_autorizador
-- Contraseña: admin123
-- Se crean 10 pedidos pendientes, con 5 solicitudes cada uno.

INSERT INTO sector (nombre, descripcion, activo, "fechaCreacion", "ultimaModificacion")
VALUES (
    'Sector demo autorizaciones',
    'Sector utilizado para probar los endpoints de autorización',
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
)
ON CONFLICT (nombre) DO UPDATE
SET activo = TRUE,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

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
    'DEMO-AUTORIZADOR',
    'demo_autorizador',
    'Usuario demo autorizador',
    'demo_autorizador@hospital.com',
    '$2b$12$LCoVRz.JqPNUUb5SYiKklObqv/lWfTDgnU4wSJ59mZwdtMY2aE/w2',
    TRUE,
    r.rol_id,
    s.sector_id,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM rol AS r
JOIN sector AS s ON s.nombre = 'Sector demo autorizaciones'
WHERE r.nombre = 'Servicio de Alimentación'
ON CONFLICT ("nombreUsuario") DO UPDATE
SET "nombreCompleto" = EXCLUDED."nombreCompleto",
    email = EXCLUDED.email,
    contrasena = EXCLUDED.contrasena,
    habilitado = TRUE,
    rol_id = EXCLUDED.rol_id,
    sector_id = EXCLUDED.sector_id,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

WITH demo AS (
    SELECT u.user_id, s.sector_id
    FROM usuario AS u
    JOIN sector AS s ON s.sector_id = u.sector_id
    WHERE u."nombreUsuario" = 'demo_autorizador'
),
fechas AS (
    SELECT (CURRENT_DATE + numero)::date AS fecha
    FROM generate_series(30, 39) AS serie(numero)
)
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
    demo.user_id,
    demo.sector_id,
    'CONFIRMADO'::estadopedido,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM demo
CROSS JOIN fechas
ON CONFLICT (sector_id, "Fecha") DO UPDATE
SET usuario_id = EXCLUDED.usuario_id,
    estado = 'CONFIRMADO'::estadopedido,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

-- Catálogos mínimos requeridos por persona y menú.
-- Se crean aquí porque una base recién inicializada puede no tenerlos cargados.
INSERT INTO tipo_persona ("TipoPersona")
SELECT 'Residente'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_persona
    WHERE "TipoPersona" = 'Residente'
);

INSERT INTO tipo_persona ("TipoPersona")
SELECT 'Personal Fijo'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_persona
    WHERE "TipoPersona" = 'Personal Fijo'
);


INSERT INTO tipo_menu (tipo)
SELECT 'GENERAL'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_menu
    WHERE tipo = 'GENERAL'
);

INSERT INTO tipo_menu (tipo)
SELECT 'VEGETARIANO'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_menu
    WHERE tipo = 'VEGETARIANO'
);

INSERT INTO tipo_menu (tipo)
SELECT 'CELIACO'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_menu
    WHERE tipo = 'CELIACO'
);

INSERT INTO tipo_menu (tipo)
SELECT 'GENERAL'
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_menu
    WHERE tipo = 'GENERAL'
);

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
    'DEMO-AUT-' || numero,
    'Persona demo autorización ' || numero,
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    (SELECT MIN(tipo_persona_id) FROM tipo_persona),
    s.sector_id,
    (SELECT MIN(tipo_menu_id) FROM tipo_menu)
FROM sector AS s
CROSS JOIN generate_series(1, 5) AS personas(numero)
WHERE s.nombre = 'Sector demo autorizaciones'
ON CONFLICT (dni) DO UPDATE
SET activo = TRUE,
    sector_id = EXCLUDED.sector_id,
    "tipoMenu_id" = EXCLUDED."tipoMenu_id",
    "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO menu ("tipoMenu_id", "tipoComida", usuario_id)
SELECT
    tm.tipo_menu_id,
    'ALMUERZO'::tipocomida,
    u.user_id
FROM usuario AS u
JOIN tipo_menu AS tm ON tm.tipo_menu_id = (
    SELECT MIN(tipo_menu_id) FROM tipo_menu
)
WHERE u."nombreUsuario" = 'demo_autorizador'
  AND NOT EXISTS (
      SELECT 1
      FROM menu AS m
      WHERE m."tipoMenu_id" = tm.tipo_menu_id
        AND m."tipoComida" = 'ALMUERZO'::tipocomida
        AND m.usuario_id = u.user_id
  );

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
    pe.dni,
    m.menu_id,
    m."tipoMenu_id",
    NULL,
    'REGULAR'::condicionsolicitud,
    'PENDIENTE'::estadosolicitud
FROM pedido AS p
JOIN usuario AS u ON u.user_id = p.usuario_id
JOIN persona AS pe ON pe.sector_id = p.sector_id
JOIN menu AS m
    ON m.usuario_id = u.user_id
   AND m."tipoMenu_id" = pe."tipoMenu_id"
   AND m."tipoComida" = 'ALMUERZO'::tipocomida
WHERE u."nombreUsuario" = 'demo_autorizador'
  AND p."Fecha" BETWEEN CURRENT_DATE + 30 AND CURRENT_DATE + 39
  AND NOT EXISTS (
      SELECT 1
      FROM solicitud_comida AS sc
      WHERE sc.pedido_id = p.pedido_id
        AND sc.persona_dni = pe.dni
        AND sc."tipoMenu_id" = m."tipoMenu_id"
  );

-- ==========================================
-- 7. DATOS DEMO PARA LISTAR PEDIDOS
-- Integración de ejemplo_pedidos.sql
-- ==========================================
WITH rol_demo AS (
    INSERT INTO rol (nombre)
    VALUES ('Usuario demo pedidos')
    ON CONFLICT (nombre) DO UPDATE
        SET nombre = EXCLUDED.nombre
    RETURNING rol_id
),
sectores_demo AS (
    INSERT INTO sector
        (nombre, descripcion, activo, "fechaCreacion", "ultimaModificacion")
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
)
INSERT INTO pedido
    ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT
    CURRENT_DATE + n,
    u.user_id,
    s.sector_id,
    CASE (n - 1) % 3
        WHEN 0 THEN 'CONFIRMADO'::estadopedido
        WHEN 1 THEN 'AUTORIZADO'::estadopedido
        ELSE 'RECHAZADO'::estadopedido
    END,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM generate_series(1, 10) AS serie(n)
JOIN LATERAL (
    SELECT sector_id
    FROM sectores_demo
    ORDER BY sector_id
    OFFSET ((n - 1) % 5)
    LIMIT 1
) AS s ON TRUE
JOIN usuarios_demo AS u ON u.sector_id = s.sector_id
ON CONFLICT (sector_id, "Fecha") DO UPDATE
    SET usuario_id = EXCLUDED.usuario_id,
        estado = EXCLUDED.estado,
        "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO persona
    (dni, "nombreCompleto", activo, "fechaCreacion", "ultimaModificacion",
     tipo_id, sector_id, "tipoMenu_id")
SELECT
    'DP-' || s.sector_id || '-' || numero,
    'Persona demo ' || numero || ' - ' || s.nombre,
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    (SELECT MIN(tipo_persona_id) FROM tipo_persona),
    s.sector_id,
    tm.tipo_menu_id
FROM sector AS s
CROSS JOIN generate_series(1, 3) AS personas(numero)
JOIN tipo_menu AS tm ON tm.tipo::text = CASE numero
    WHEN 1 THEN 'GENERAL'
    WHEN 2 THEN 'VEGETARIANO'
    ELSE 'CELIACO'
END
WHERE s.nombre IN (
    'Administración', 'Cocina', 'Logística', 'Mantenimiento', 'Recepción'
)
ON CONFLICT (dni) DO UPDATE
    SET "nombreCompleto" = EXCLUDED."nombreCompleto",
        activo = TRUE,
        sector_id = EXCLUDED.sector_id,
        "tipoMenu_id" = EXCLUDED."tipoMenu_id",
        "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO menu ("tipoMenu_id", "tipoComida", usuario_id)
SELECT
    tm.tipo_menu_id,
    comida.tipo_comida::tipocomida,
    u.user_id
FROM usuario AS u
CROSS JOIN (
    VALUES
        ('GENERAL', 'DESAYUNO'),
        ('VEGETARIANO', 'ALMUERZO'),
        ('CELIACO', 'CENA')
) AS comida(tipo_menu, tipo_comida)
JOIN tipo_menu AS tm ON tm.tipo::text = comida.tipo_menu
WHERE u."nombreUsuario" LIKE 'demo_sector_%'
  AND NOT EXISTS (
      SELECT 1
      FROM menu AS existente
      WHERE existente.usuario_id = u.user_id
        AND existente."tipoMenu_id" = tm.tipo_menu_id
        AND existente."tipoComida"::text = comida.tipo_comida
  );

INSERT INTO solicitud_comida
    (pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id,
     condicion, estado)
SELECT
    p.pedido_id,
    pe.dni,
    m.menu_id,
    m."tipoMenu_id",
    NULL,
    'REGULAR'::condicionsolicitud,
    'PENDIENTE'::estadosolicitud
FROM pedido AS p
JOIN usuario AS u ON u.user_id = p.usuario_id
JOIN persona AS pe
    ON pe.sector_id = p.sector_id
   AND pe.dni LIKE 'DP-' || p.sector_id || '-%'
JOIN menu AS m
    ON m.usuario_id = u.user_id
   AND m."tipoMenu_id" = pe."tipoMenu_id"
WHERE p."Fecha" BETWEEN CURRENT_DATE + 1 AND CURRENT_DATE + 10
  AND EXISTS (
      SELECT 1
      FROM sector AS s
      WHERE s.sector_id = p.sector_id
        AND s.nombre IN (
            'Administración', 'Cocina', 'Logística', 'Mantenimiento', 'Recepción'
        )
  )
  AND NOT EXISTS (
      SELECT 1
      FROM solicitud_comida AS existente
      WHERE existente.pedido_id = p.pedido_id
        AND existente.persona_dni = pe.dni
        AND existente."tipoMenu_id" = m."tipoMenu_id"
  );

SELECT p.pedido_id, p."Fecha", s.nombre AS sector, p.estado, u."nombreCompleto" AS usuario
FROM pedido AS p
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN usuario AS u ON u.user_id = p.usuario_id
WHERE s.nombre IN ('Administración', 'Cocina', 'Logística', 'Mantenimiento', 'Recepción')
  AND p."Fecha" BETWEEN CURRENT_DATE + 1 AND CURRENT_DATE + 10
ORDER BY p."Fecha", s.nombre;

-- ==========================================
-- 8. DATOS DEMO PARA LISTAR Y REGISTRAR ENTREGAS
-- Integración de ejemplos_entregas.sql
-- ==========================================
-- Para register_deliveries.html:
--   Titular hoy: 99000102; responsable: 99000104; Desayuno / General.
--   Titular mañana (debe ser rechazado por fecha): 99000103.
-- El listado incluye una entrega existente de 99000101.
-- Usuario demo: demo_entregas. Contraseña: Demo1234!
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

INSERT INTO usuario (
    dni, "nombreUsuario", "nombreCompleto", email, contrasena, habilitado,
    rol_id, sector_id, "fechaCreacion", "ultimaModificacion"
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
JOIN sector AS s ON s.nombre = 'Sector demo entregas'
WHERE r.nombre = 'Sector Comedor'
ON CONFLICT ("nombreUsuario") DO UPDATE
    SET "nombreCompleto" = EXCLUDED."nombreCompleto",
        email = EXCLUDED.email,
        contrasena = EXCLUDED.contrasena,
        habilitado = TRUE,
        rol_id = EXCLUDED.rol_id,
        sector_id = EXCLUDED.sector_id,
        "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO persona (
    dni, "nombreCompleto", activo, "fechaCreacion", "ultimaModificacion",
    tipo_id, sector_id, "tipoMenu_id"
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
SELECT tm.tipo_menu_id, 'DESAYUNO'::tipocomida, u.user_id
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
    "Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion"
)
SELECT fechas.fecha, u.user_id, s.sector_id, 'AUTORIZADO'::estadopedido,
       CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM (VALUES (CURRENT_DATE), (CURRENT_DATE + 1)) AS fechas(fecha)
JOIN usuario AS u ON u."nombreUsuario" = 'demo_entregas'
JOIN sector AS s ON s.sector_id = u.sector_id
ON CONFLICT (sector_id, "Fecha") DO UPDATE
    SET usuario_id = EXCLUDED.usuario_id,
        estado = 'AUTORIZADO'::estadopedido,
        "ultimaModificacion" = CURRENT_TIMESTAMP;

INSERT INTO autorizacion (resultado, fechahora, usuario_id, pedido_id)
SELECT TRUE, CURRENT_TIMESTAMP, u.user_id, p.pedido_id
FROM pedido AS p
JOIN usuario AS u ON u."nombreUsuario" = 'demo_entregas'
JOIN sector AS s ON s.sector_id = p.sector_id
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" IN (CURRENT_DATE, CURRENT_DATE + 1)
ON CONFLICT (pedido_id) DO UPDATE
    SET resultado = TRUE,
        fechahora = CURRENT_TIMESTAMP,
        usuario_id = EXCLUDED.usuario_id;

-- Solicitud ya entregada, para que aparezca en el listado y detalle.
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT p.pedido_id, '99000101', m.menu_id, m."tipoMenu_id", a.autorizacion_id,
       'REGULAR'::condicionsolicitud, 'ENTREGADA'::estadosolicitud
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
        estado = 'ENTREGADA'::estadosolicitud;

INSERT INTO entrega (
    autorizacion_id, usuario_id, persona_dni, solicitud_id, responsable_dni,
    fechahora, "fechaCreacion", "ultimaModificacion"
)
SELECT a.autorizacion_id, u.user_id, sc.persona_dni, sc.solicitud_id, '99000104',
       CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM solicitud_comida AS sc
JOIN pedido AS p ON p.pedido_id = sc.pedido_id
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN autorizacion AS a ON a.pedido_id = p.pedido_id
JOIN usuario AS u ON u."nombreUsuario" = 'demo_entregas'
WHERE s.nombre = 'Sector demo entregas'
  AND p."Fecha" = CURRENT_DATE
  AND sc.persona_dni = '99000101'
  AND NOT EXISTS (
      SELECT 1
      FROM entrega AS existente
      WHERE existente.solicitud_id = sc.solicitud_id
  );

-- Solicitud autorizada para probar una entrega válida hoy.
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT p.pedido_id, '99000102', m.menu_id, m."tipoMenu_id", a.autorizacion_id,
       'REGULAR'::condicionsolicitud, 'AUTORIZADA'::estadosolicitud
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

-- Solicitud autorizada para mañana; el servicio la rechaza por no ser de hoy.
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT p.pedido_id, '99000103', m.menu_id, m."tipoMenu_id", a.autorizacion_id,
       'REGULAR'::condicionsolicitud, 'AUTORIZADA'::estadosolicitud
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

SELECT
    p."Fecha" AS fecha_retiro,
    s.nombre AS sector,
    sc.persona_dni AS dni_titular,
    menu."tipoComida" AS tipo_comida,
    sc.estado AS estado_solicitud,
    e.responsable_dni,
    (e.entrega_id IS NOT NULL) AS aparece_en_listado
FROM solicitud_comida AS sc
JOIN pedido AS p ON p.pedido_id = sc.pedido_id
JOIN sector AS s ON s.sector_id = p.sector_id
JOIN menu ON menu.menu_id = sc.menu_id
LEFT JOIN entrega AS e ON e.solicitud_id = sc.solicitud_id
WHERE s.nombre = 'Sector demo entregas'
  AND sc.persona_dni IN ('99000101', '99000102', '99000103')
ORDER BY p."Fecha", sc.persona_dni;

COMMIT;
