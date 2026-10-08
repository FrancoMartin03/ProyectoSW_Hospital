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
    ('autorizar_pedidos'),
    ('registrar_entregas'),
    ('ver_reportes')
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
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_pedidos', 'ver_reportes')
ON CONFLICT DO NOTHING;

-- C. Servicio de Alimentación: Gestión de cupos, autorización de pedidos y reportes consolidados
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Servicio de Alimentación' 
  AND p."nombrePermiso" IN ('gestionar_personal', 'gestionar_cupos', 'autorizar_pedidos', 'ver_reportes')
ON CONFLICT DO NOTHING;

-- D. Sector Comedor: Consulta de autorizaciones, registro físico de entregas y resúmenes
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r, permiso p
WHERE r.nombre = 'Sector Comedor' 
  AND p."nombrePermiso" IN ('registrar_entregas', 'ver_reportes')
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