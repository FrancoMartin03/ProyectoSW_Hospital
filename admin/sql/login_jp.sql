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
    ('ver_configuracion_general')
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
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_pedidos', 'ver_reportes', 'ver_configuracion_general')
ON CONFLICT DO NOTHING;

-- C. Servicio de Alimentación: Gestión de cupos, autorización de pedidos y reportes consolidados
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Servicio de Alimentación' 
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_cupos', 'autorizar_pedidos', 'ver_reportes', 'ver_configuracion_general', 'gestionar_entregas/pedidos','registrar_entregas','listar_entregas')
ON CONFLICT DO NOTHING;

-- D. Sector Comedor: Consulta de autorizaciones, registro físico de entregas y resúmenes
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Sector Comedor' 
  AND p."nombrePermiso" IN ('registrar_entregas', 'ver_reportes', 'ver_configuracion_general','gestionar_entregas/pedidos','listar_entregas')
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
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J08.4iS.S', -- Contraseña encriptada: admin123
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
-- Se crean 10 pedidos confirmados, con 5 solicitudes cada uno.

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
    FALSE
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