-- ==========================================
-- SCRIPT COMPLETO - INICIALIZACIÓN Y DATOS DEMO (CON PERMISOS GRANULARES DE PERSONAL)
-- ==========================================

BEGIN;

-- 2. INSERTAR ROLES DEL SISTEMA
INSERT INTO rol (nombre) 
VALUES 
    ('Administrador'), 
    ('Jefe de Servicio'), 
    ('Servicio de Alimentación'), 
    ('Sector Comedor')
ON CONFLICT (nombre) DO NOTHING;

-- 3. INSERTAR PERMISOS GLOBALES DEL SISTEMA (Actualizado con permisos granulares de personal)
INSERT INTO permiso ("nombrePermiso") VALUES 
    ('gestionar_usuarios'),
    ('gestionar_sectores'),
    ('listar_personal'),
    ('crear_personal'),
    ('editar_personal'),
    ('eliminar_personal'),
    ('importar_personal'),
    ('quota_index'),
    ('quota_show'),
    ('quota_new'),
    ('quota_update'),
    ('quota_destroy'),
    ('request_index'),
    ('request_show'),
    ('request_new'),
    ('request_update'),
    ('request_destroy'),
    ('gestionar_entregas/pedidos'),
    ('authorization_index'),
    ('authorization_show'),
    ('authorization_update'),
    ('authorization_reject'),
    ('authorization_dates_index'),
    ('resident_lunch_new'),
    ('delivery_register'),
    ('delivery_index'),
    ('delivery_index_detail'),
    ('delivery_summary'),
    ('delivery_register_add'),
    ('ver_reportes'),
    ('ver_configuracion_general'),
    ('summary_index'),
    ('summary_deliveries_show'),
    ('summary_requests_show'),
    ('summary_autorizations_show'),
    ('summary_comparison_show'),
    ('authmeals_index'),
    ('authmeals_index_detail'),
    ('sector_index'),
    ('sector_show'),
    ('sector_new'),
    ('sector_update'),
    ('sector_personnel'),
    ('sector_destroy')
ON CONFLICT ("nombrePermiso") DO NOTHING;

-- 4. ASIGNAR PERMISOS A CADA ROL
-- A. Administrador: Acceso total
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Administrador'
ON CONFLICT DO NOTHING;

-- B. Jefe de Servicio: Gestión de pedidos y permisos granulares de personal de su sector (listar, crear, editar, eliminar)
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Jefe de Servicio' 
  AND p."nombrePermiso" IN (
      'listar_personal', 'crear_personal', 'editar_personal',
      'eliminar_personal', 'importar_personal',
      'request_index', 'request_show', 'request_new', 'request_update', 'request_destroy', 'ver_reportes',
      'ver_configuracion_general', 'quota_index', 'quota_show',
      'summary_index', 'summary_requests_show',
      'sector_show', 'sector_personnel'
  )
ON CONFLICT DO NOTHING;

-- C. Servicio de Alimentación: Gestión integral de personal (incluyendo importación), cupos, autorización de pedidos y reportes
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Servicio de Alimentación' 
  AND p."nombrePermiso" IN (
      'listar_personal', 'crear_personal', 'editar_personal',
      'eliminar_personal', 'importar_personal',
      'quota_new', 'quota_update', 'quota_destroy','authorization_index', 'authorization_show',
      'authorization_update', 'authorization_reject',
      'authorization_dates_index', 'resident_lunch_new',
      'ver_reportes','ver_configuracion_general', 'gestionar_entregas/pedidos',
      'delivery_index', 'delivery_index_detail', 'delivery_summary',
      'authmeals_index', 'authmeals_index_detail', 'quota_index', 'quota_show',
      'summary_index', 'summary_autorizations_show', 'summary_requests_show', 'summary_deliveries_show',
      'sector_index', 'sector_show', 'sector_personnel', 'summary_comparison_show'
  )
ON CONFLICT DO NOTHING;

-- D. Sector Comedor: Consulta, registro físico de entregas y resúmenes
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Sector Comedor' 
  AND p."nombrePermiso" IN (
      'delivery_register', 'ver_reportes', 'ver_configuracion_general','listar_personal',
      'gestionar_entregas/pedidos', 'delivery_index', 'summary_deliveries_show', 'summary_index',
      'authmeals_index', 'authmeals_index_detail','quota_index', 'quota_show', 'sector_index',
      'sector_show', 'sector_personnel',
      'delivery_register_add','delivery_index_detail','delivery_summary'
  )
ON CONFLICT DO NOTHING;

-- 5. INSERTAR USUARIO ADMINISTRADOR POR DEFECTO
INSERT INTO usuario (
    dni, "nombreUsuario", "nombreCompleto", email, contrasena, 
    habilitado, rol_id, sector_id, "fechaCreacion", "ultimaModificacion"
)
SELECT 
    '12345678', 'admin', 'Super Administrador', 'admin@hospital.com', 
    '$2b$12$Bt9TLQD9dLJfEpsqZrxlV.Dj3IPODEwgSqspunKgizgCTCEXp/wQy', 
    true, rol_id, NULL, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM rol WHERE nombre = 'Administrador'
ON CONFLICT (email) DO NOTHING;

-- 6. CATÁLOGOS BASE (Tipos de Personal, Menús y Comidas)
INSERT INTO tipo_persona ("TipoPersona")
SELECT tipos.nombre
FROM (VALUES ('Personal Fijo'), ('Residente')) AS tipos(nombre)
WHERE NOT EXISTS (
    SELECT 1
    FROM tipo_persona existente
    WHERE existente."TipoPersona" = tipos.nombre
);

INSERT INTO tipo_menu (tipo)
VALUES ('GENERAL'), ('VEGETARIANO'), ('CELIACO')
ON CONFLICT DO NOTHING;

-- 7. SECTORES DEMO FORMALES
-- Incluye Quirófano (solo con pedidos asociados, sin jefes ni personal)
INSERT INTO sector (nombre, descripcion, activo, "fechaCreacion", "ultimaModificacion")
VALUES 
    ('Administración', 'Sector de gestión administrativa', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('Cocina', 'Sector de preparación de alimentos', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('Logística', 'Sector de distribución y suministros', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('Mantenimiento', 'Sector de soporte técnico y edilicio', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('Recepción', 'Sector de atención e ingreso', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('Quirófano', 'Sector de intervenciones quirúrgicas', TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT (nombre) DO UPDATE
SET activo = TRUE, "ultimaModificacion" = CURRENT_TIMESTAMP;

-- Sector especial Residentes: recibe los almuerzos de residentes. Sin jefes ni cupos.
INSERT INTO sector (nombre, descripcion, activo, es_residentes, "fechaCreacion", "ultimaModificacion")
VALUES ('Residentes', 'Almuerzos de residentes generados por el Servicio de Alimentación',
        TRUE, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT (nombre) DO UPDATE SET es_residentes = TRUE;

-- 8. USUARIOS ASOCIADOS A SECTORES (Jefes con y sin sector, roles transversales sin sector)
INSERT INTO usuario (
    dni, "nombreUsuario", "nombreCompleto", email, contrasena, 
    habilitado, rol_id, sector_id, "fechaCreacion", "ultimaModificacion"
)
SELECT 
    v.dni, v.usuario, v.nombre, v.email, 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J08.4iS.S', 
    true, r.rol_id, s.sector_id, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM (
    VALUES
        -- Jefes de Servicio asignados a un sector (Quirófano no tiene jefe asignado)
        ('32111222', 'jefe.admin', 'Carlos Gómez (Jefe Admin)', 'carlos.gomez@hospital.com', 'Jefe de Servicio', 'Administración'),
        ('34222333', 'jefe.cocina', 'María Fernández (Jefa Cocina)', 'maria.fernandez@hospital.com', 'Jefe de Servicio', 'Cocina'),
        ('35333444', 'jefe.logistica', 'Esteban Quito (Jefe Logística)', 'esteban.quito@hospital.com', 'Jefe de Servicio', 'Logística'),
        ('36444555', 'jefe.mantenimiento', 'Ana Torres (Jefa Mantenimiento)', 'ana.torres@hospital.com', 'Jefe de Servicio', 'Mantenimiento'),
        ('37555666', 'jefe.recepcion', 'Luis Ramirez (Jefe Recepción)', 'luis.ramirez@hospital.com', 'Jefe de Servicio', 'Recepción'),
        
        -- Jefes de Servicio SIN sector asignado (disponibles para asignar)
        ('30111222', 'jefe.disponible1', 'Gonzalo Morales (Jefe Disponible)', 'gonzalo.morales@hospital.com', 'Jefe de Servicio', NULL),
        ('30222333', 'jefe.disponible2', 'Laura Benítez (Jefa Disponible)',   'laura.benitez@hospital.com',   'Jefe de Servicio', NULL),
        ('30333444', 'jefe.disponible3', 'Martín Rodríguez (Jefe Disponible)','martin.rodriguez@hospital.com','Jefe de Servicio', NULL),

        -- Roles globales y transversales (sector en NULL)
        ('38666777', 'alim.general', 'Sofía Benítez (Alimentación)', 'sofia.benitez@hospital.com', 'Servicio de Alimentación', NULL),
        ('39777888', 'alim.control', 'Jorge Peréz (Alimentación)', 'jorge.perez@hospital.com', 'Servicio de Alimentación', NULL),
        ('40888999', 'comedor.turno1', 'Valeria Rios (Comedor)', 'valeria.rios@hospital.com', 'Sector Comedor', NULL),
        ('41999000', 'comedor.turno2', 'Matías Sosa (Comedor)', 'matias.sosa@hospital.com', 'Sector Comedor', NULL),
        ('42000111', 'comedor.turno3', 'Lucía Acuña (Comedor)', 'lucia.acuna@hospital.com', 'Sector Comedor', NULL)
) AS v(dni, usuario, nombre, email, rol_nombre, sector_nombre)
JOIN rol r ON r.nombre = v.rol_nombre
LEFT JOIN sector s ON s.nombre = v.sector_nombre
ON CONFLICT ("nombreUsuario") DO UPDATE
SET "nombreCompleto" = EXCLUDED."nombreCompleto",
    email = EXCLUDED.email,
    rol_id = EXCLUDED.rol_id,
    sector_id = EXCLUDED.sector_id,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

-- 9. INSTANCIACIÓN DE PERSONAS (Personal Fijo y Residentes con activos e inactivos)
-- Quirófano no tiene ninguna persona asignada
INSERT INTO persona (
    dni, "nombreCompleto", activo, "fechaCreacion", "ultimaModificacion", 
    tipo_id, sector_id, "tipoMenu_id"
)
SELECT 
    p.dni, p.nombre_completo, p.activo_bool, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP,
    tp.tipo_persona_id, s.sector_id, tm.tipo_menu_id
FROM (
    VALUES
        -- Administración: 1 activa y 1 inactiva
        ('25111222', 'Roberto Sánchez', 'Personal Fijo', 'Administración', 'GENERAL', TRUE),
        ('28333444', 'Claudia Mendez',  'Residente',     'Administración', 'VEGETARIANO', FALSE),
        
        -- Cocina
        ('22444555', 'Martín Albarracín', 'Personal Fijo', 'Cocina', 'GENERAL', TRUE),
        ('30555666', 'Jimena Pintos',     'Residente',     'Cocina', 'CELIACO', TRUE),
        
        -- Logística
        ('27777888', 'Fernando Castro',   'Personal Fijo', 'Logística', 'GENERAL', TRUE),
        ('33999000', 'Agustina Varela',   'Residente',     'Logística', 'VEGETARIANO', TRUE),
        
        -- Mantenimiento
        ('20123456', 'Héctor Maidana',    'Personal Fijo', 'Mantenimiento', 'GENERAL', TRUE),
        ('31654321', 'Carla Navarro',     'Residente',     'Mantenimiento', 'GENERAL', TRUE),
        
        -- Recepción
        ('24987654', 'Mariana Rivas',     'Personal Fijo', 'Recepción', 'GENERAL', TRUE),
        ('36123789', 'Lucas Benavidez',   'Residente',     'Recepción', 'VEGETARIANO', TRUE)
) AS p(dni, nombre_completo, tipo_persona_str, sector_nombre, tipo_menu_str, activo_bool)
JOIN sector s ON s.nombre = p.sector_nombre
JOIN LATERAL (
    SELECT tipo_persona_id
    FROM tipo_persona
    WHERE "TipoPersona" = p.tipo_persona_str
    ORDER BY tipo_persona_id
    LIMIT 1
) tp ON TRUE
JOIN tipo_menu tm ON tm.tipo::text = p.tipo_menu_str
ON CONFLICT (dni) DO UPDATE
SET "nombreCompleto" = EXCLUDED."nombreCompleto",
    activo = EXCLUDED.activo,
    tipo_id = EXCLUDED.tipo_id,
    sector_id = EXCLUDED.sector_id,
    "tipoMenu_id" = EXCLUDED."tipoMenu_id",
    "ultimaModificacion" = CURRENT_TIMESTAMP;

-- 10. REGISTRAR HISTORIAL DE SECTOR
-- Permite que SectorService.get_sector_personnel liste al personal mediante el INNER JOIN
INSERT INTO historial_sector (
    persona_dni,
    sector_id,
    fecha_desde,
    fecha_hasta
)
SELECT 
    p.dni,
    p.sector_id,
    CURRENT_DATE,
    NULL
FROM persona p
WHERE p.sector_id IS NOT NULL
ON CONFLICT DO NOTHING;

-- 11. CATÁLOGOS DE MENÚS POR USUARIO
INSERT INTO menu ("tipoMenu_id", "tipoComida", usuario_id)
SELECT tm.tipo_menu_id, c.tipo_comida::tipocomida, u.user_id
FROM usuario u
CROSS JOIN (
    VALUES ('GENERAL', 'DESAYUNO'), ('GENERAL', 'ALMUERZO'), 
           ('VEGETARIANO', 'ALMUERZO'), ('CELIACO', 'CENA')
) AS c(tipo_menu, tipo_comida)
JOIN tipo_menu tm ON tm.tipo::text = c.tipo_menu
WHERE u."nombreUsuario" LIKE 'jefe.%' OR u."nombreUsuario" LIKE 'alim.%'
ON CONFLICT DO NOTHING;

-- 12. CUPOS DEMO PARA PROBAR LA CARGA DE PEDIDOS
-- Residentes queda afuera porque sus almuerzos no consumen cupo.
-- Los valores bajos permiten comprobar fácilmente qué personas quedan como Excepción.
INSERT INTO cuota (
    cupo_maximo, "tipoComida", sector_id, "fechaCreacion", "ultimaModificacion"
)
SELECT
    valores.cupo_maximo,
    valores.tipo_comida::tipocomida,
    s.sector_id,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM (
    VALUES
        ('Administración', 'DESAYUNO', 1),
        ('Administración', 'ALMUERZO', 2),
        ('Administración', 'MERIENDA', 1),
        ('Administración', 'CENA', 1),
        ('Cocina',        'DESAYUNO', 2),
        ('Cocina',        'ALMUERZO', 3),
        ('Cocina',        'MERIENDA', 2),
        ('Cocina',        'CENA', 2),
        ('Logística',     'DESAYUNO', 1),
        ('Logística',     'ALMUERZO', 2),
        ('Logística',     'MERIENDA', 1),
        ('Logística',     'CENA', 1),
        ('Mantenimiento', 'DESAYUNO', 1),
        ('Mantenimiento', 'ALMUERZO', 2),
        ('Mantenimiento', 'MERIENDA', 1),
        ('Mantenimiento', 'CENA', 1),
        ('Recepción',     'DESAYUNO', 1),
        ('Recepción',     'ALMUERZO', 2),
        ('Recepción',     'MERIENDA', 1),
        ('Recepción',     'CENA', 1)
) AS valores(sector_nombre, tipo_comida, cupo_maximo)
JOIN sector s ON s.nombre = valores.sector_nombre
ON CONFLICT (sector_id, "tipoComida") DO UPDATE
SET cupo_maximo = EXCLUDED.cupo_maximo,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

-- 13. EJEMPLOS FORMALES DE PEDIDOS Y AUTORIZACIONES
-- A. Pedidos con solicitudes para probar el flujo completo de autorizaciones
-- 5 pedidos por estado (CONFIRMADO, AUTORIZADO, RECHAZADO): uno por cada sector con jefe y personal.
-- Las fechas arrancan en CURRENT_DATE + 2 para no chocar con los pedidos de Cocina de la sección 14.
INSERT INTO pedido ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT
    CURRENT_DATE + e.dias,
    u.user_id,
    sec.sector_id,
    e.estado::estadopedido,
    CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM (
    VALUES
        ('Administración', 'jefe.admin'),
        ('Cocina', 'jefe.cocina'),
        ('Logística', 'jefe.logistica'),
        ('Mantenimiento', 'jefe.mantenimiento'),
        ('Recepción', 'jefe.recepcion')
) AS j(sector_nombre, jefe_usuario)
CROSS JOIN (
    VALUES ('CONFIRMADO', 2), ('AUTORIZADO', 3), ('RECHAZADO', 4)
) AS e(estado, dias)
JOIN usuario u ON u."nombreUsuario" = j.jefe_usuario
JOIN sector sec ON sec.nombre = j.sector_nombre
ON CONFLICT (sector_id, "Fecha") DO NOTHING;

-- El motivo de rechazo es obligatorio y se muestra en el detalle del pedido.
UPDATE pedido
SET motivo_rechazo = 'Pedido de prueba rechazado por el Servicio de Alimentación.'
WHERE estado = 'RECHAZADO'::estadopedido
  AND motivo_rechazo IS NULL;

-- Autorizaciones correspondientes a los pedidos autorizados y rechazados anteriores
INSERT INTO autorizacion (resultado, fechahora, usuario_id, pedido_id)
SELECT
    CASE WHEN p.estado = 'AUTORIZADO' THEN TRUE ELSE FALSE END,
    CURRENT_TIMESTAMP, u.user_id, p.pedido_id
FROM pedido p
JOIN usuario u ON u."nombreUsuario" = 'alim.general'
WHERE p.estado IN ('AUTORIZADO', 'RECHAZADO')
  AND p."Fecha" IN (CURRENT_DATE + 3, CURRENT_DATE + 4)
ON CONFLICT (pedido_id) DO NOTHING;

-- Solicitudes de cada pedido: una por persona activa del sector y por menú del jefe que coincida con su tipo de menú.
-- Igual que AuthorizationService: AUTORIZADA queda ligada a la autorización y RECHAZADA sin autorización.
-- Igual que RequestService: por pedido y comida, las primeras personas hasta llenar el cupo
-- del sector quedan Regular y el resto Excepción (sin cupo cargado, todas son Excepción).
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT
    p.pedido_id,
    per.dni,
    m.menu_id,
    m."tipoMenu_id",
    CASE WHEN p.estado = 'AUTORIZADO' THEN a.autorizacion_id END,
    (CASE
        WHEN ROW_NUMBER() OVER (PARTITION BY p.pedido_id, m."tipoComida" ORDER BY per.dni)
             <= COALESCE(c.cupo_maximo, 0)
        THEN 'REGULAR' ELSE 'EXCEPCION'
    END)::condicionsolicitud,
    CASE p.estado
        WHEN 'CONFIRMADO' THEN 'PENDIENTE'::estadosolicitud
        WHEN 'AUTORIZADO' THEN 'AUTORIZADA'::estadosolicitud
        ELSE 'RECHAZADA'::estadosolicitud
    END
FROM pedido p
JOIN persona per ON per.sector_id = p.sector_id AND per.activo = TRUE
JOIN menu m ON m.usuario_id = p.usuario_id AND m."tipoMenu_id" = per."tipoMenu_id"
LEFT JOIN cuota c ON c.sector_id = p.sector_id AND c."tipoComida" = m."tipoComida"
LEFT JOIN autorizacion a ON a.pedido_id = p.pedido_id
WHERE p."Fecha" BETWEEN CURRENT_DATE + 2 AND CURRENT_DATE + 4
ON CONFLICT (pedido_id, persona_dni, menu_id) DO NOTHING;

-- B. Pedidos confirmados semanales para probar el listado y la edición durante el mes siguiente.
-- Al ejecutarse en noviembre, por ejemplo, genera fechas hasta el 31 de diciembre.
INSERT INTO pedido ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT
    fechas.fecha::date,
    jefe.user_id,
    s.sector_id,
    'CONFIRMADO'::estadopedido,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM generate_series(
    CURRENT_DATE + 7,
    (date_trunc('month', CURRENT_DATE) + INTERVAL '2 months - 1 day')::date,
    INTERVAL '7 days'
) AS fechas(fecha)
JOIN sector s ON s.nombre = 'Administración'
JOIN usuario jefe ON jefe."nombreUsuario" = 'jefe.admin'
ON CONFLICT (sector_id, "Fecha") DO NOTHING;

-- Cada pedido semanal incluye al personal activo de Administración en las comidas
-- disponibles para su tipo de menú.
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT
    p.pedido_id,
    per.dni,
    m.menu_id,
    m."tipoMenu_id",
    NULL,
    (CASE
        WHEN ROW_NUMBER() OVER (PARTITION BY p.pedido_id, m."tipoComida" ORDER BY per.dni)
             <= COALESCE(c.cupo_maximo, 0)
        THEN 'REGULAR' ELSE 'EXCEPCION'
    END)::condicionsolicitud,
    'PENDIENTE'::estadosolicitud
FROM pedido p
JOIN sector s ON s.sector_id = p.sector_id AND s.nombre = 'Administración'
JOIN persona per ON per.sector_id = s.sector_id AND per.activo = TRUE
JOIN menu m ON m.usuario_id = p.usuario_id AND m."tipoMenu_id" = per."tipoMenu_id"
LEFT JOIN cuota c ON c.sector_id = p.sector_id AND c."tipoComida" = m."tipoComida"
WHERE p.estado = 'CONFIRMADO'::estadopedido
  AND p."Fecha" BETWEEN CURRENT_DATE + 7
      AND (date_trunc('month', CURRENT_DATE) + INTERVAL '2 months - 1 day')::date
ON CONFLICT (pedido_id, persona_dni, menu_id) DO NOTHING;

-- C. Pedido para Quirófano (permite testear la desactivación lógica al borrar el sector)
INSERT INTO pedido ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT 
    CURRENT_DATE,
    u.user_id,
    s.sector_id,
    'CONFIRMADO'::estadopedido,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM sector s
CROSS JOIN usuario u
WHERE s.nombre = 'Quirófano'
  AND u."nombreUsuario" = 'admin'
ON CONFLICT (sector_id, "Fecha") DO NOTHING;

-- 14. SOLICITUDES DEMO PARA PROBAR EL REGISTRO DE ENTREGAS
-- Crea pedidos autorizados para hoy y mañana en Cocina.
INSERT INTO pedido ("Fecha", usuario_id, sector_id, estado, "fechaCreacion", "ultimaModificacion")
SELECT
    fechas.fecha,
    jefe.user_id,
    s.sector_id,
    'AUTORIZADO'::estadopedido,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM (
    VALUES (CURRENT_DATE), (CURRENT_DATE + 1)
) AS fechas(fecha)
JOIN sector s ON s.nombre = 'Cocina'
JOIN usuario jefe ON jefe."nombreUsuario" = 'jefe.cocina'
ON CONFLICT (sector_id, "Fecha") DO UPDATE
SET usuario_id = EXCLUDED.usuario_id,
    estado = EXCLUDED.estado,
    "ultimaModificacion" = CURRENT_TIMESTAMP;

-- Autoriza ambos pedidos para que sus solicitudes sean elegibles.
INSERT INTO autorizacion (resultado, fechahora, usuario_id, pedido_id)
SELECT TRUE, CURRENT_TIMESTAMP, alim.user_id, p.pedido_id
FROM pedido p
JOIN sector s ON s.sector_id = p.sector_id
JOIN usuario alim ON alim."nombreUsuario" = 'alim.general'
WHERE s.nombre = 'Cocina'
  AND p."Fecha" IN (CURRENT_DATE, CURRENT_DATE + 1)
ON CONFLICT (pedido_id) DO UPDATE
SET resultado = TRUE,
    fechahora = CURRENT_TIMESTAMP,
    usuario_id = EXCLUDED.usuario_id;

-- Incluye dos solicitudes autorizadas para hoy/mañana y una ya entregada.
INSERT INTO solicitud_comida (
    pedido_id, persona_dni, menu_id, "tipoMenu_id", autorizacion_id, condicion, estado
)
SELECT
    p.pedido_id,
    casos.persona_dni,
    m.menu_id,
    m."tipoMenu_id",
    a.autorizacion_id,
    'REGULAR'::condicionsolicitud,
    casos.estado::estadosolicitud
FROM (
    VALUES
        (CURRENT_DATE, '22444555', 'GENERAL', 'DESAYUNO', 'AUTORIZADA'),
        (CURRENT_DATE + 1, '22444555', 'GENERAL', 'ALMUERZO', 'AUTORIZADA'),
        (CURRENT_DATE, '30555666', 'CELIACO', 'CENA', 'ENTREGADA')
) AS casos(fecha, persona_dni, tipo_menu, tipo_comida, estado)
JOIN sector s ON s.nombre = 'Cocina'
JOIN pedido p ON p.sector_id = s.sector_id AND p."Fecha" = casos.fecha
JOIN autorizacion a ON a.pedido_id = p.pedido_id AND a.resultado = TRUE
JOIN menu m ON m.usuario_id = p.usuario_id
JOIN tipo_menu tm ON tm.tipo_menu_id = m."tipoMenu_id"
WHERE tm.tipo::text = casos.tipo_menu
  AND m."tipoComida"::text = casos.tipo_comida
  AND EXISTS (
      SELECT 1
      FROM persona persona_demo
      WHERE persona_demo.dni = casos.persona_dni
        AND persona_demo.sector_id = s.sector_id
        AND persona_demo."tipoMenu_id" = tm.tipo_menu_id
  )
ON CONFLICT (pedido_id, persona_dni, menu_id) DO UPDATE
SET menu_id = EXCLUDED.menu_id,
    autorizacion_id = EXCLUDED.autorizacion_id,
    condicion = EXCLUDED.condicion,
    estado = EXCLUDED.estado;

-- Registra la tercera solicitud como entrega existente para probar el caso duplicado.
INSERT INTO entrega (
    autorizacion_id, usuario_id, persona_dni, solicitud_id, responsable_dni,
    responsable_nombre, responsable_apellido,
    fechahora, "fechaCreacion", "ultimaModificacion"
)
SELECT
    sc.autorizacion_id,
    comedor.user_id,
    sc.persona_dni,
    sc.solicitud_id,
    sc.persona_dni,
    NULL::varchar,
    NULL::varchar,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM solicitud_comida sc
JOIN pedido p ON p.pedido_id = sc.pedido_id
JOIN sector s ON s.sector_id = p.sector_id
JOIN usuario comedor ON comedor."nombreUsuario" = 'comedor.turno1'
WHERE s.nombre = 'Cocina'
  AND p."Fecha" = CURRENT_DATE
  AND sc.persona_dni = '30555666'
  AND sc.estado = 'ENTREGADA'::estadosolicitud
  AND NOT EXISTS (
      SELECT 1
      FROM entrega existente
      WHERE existente.solicitud_id = sc.solicitud_id
  );

COMMIT;
