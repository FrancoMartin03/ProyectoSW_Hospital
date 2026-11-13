-- Permisos por acción de pedidos para bases existentes. No modifica pedidos ni usuarios.
-- Mantiene acceso previo de Administrador y Jefe de Servicio; conserva el permiso antiguo.
-- Ejecutar antes de usar los endpoints protegidos con request_*.
BEGIN;
INSERT INTO permiso ("nombrePermiso") VALUES
    ('request_index'), ('request_show'), ('request_new'), ('request_update'), ('request_destroy')
ON CONFLICT ("nombrePermiso") DO NOTHING;

INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE r.nombre IN ('Administrador', 'Jefe de Servicio')
  AND p."nombrePermiso" IN (
      'request_index', 'request_show', 'request_new', 'request_update', 'request_destroy'
  )
ON CONFLICT DO NOTHING;
COMMIT;
