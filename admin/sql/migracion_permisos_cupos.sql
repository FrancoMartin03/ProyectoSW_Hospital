-- Permisos por acción para la API de cupos. No modifica cupos ni usuarios.
-- Ejecutar antes de usar el controller con los permisos quota_*.
-- Puede repetirse: no duplica permisos ni asignaciones.
-- Conserva permisos antiguos para compatibilidad con otras ramas.
BEGIN;

INSERT INTO permiso ("nombrePermiso") VALUES
    ('quota_index'), ('quota_show'), ('quota_new'), ('quota_update'), ('quota_destroy')
ON CONFLICT ("nombrePermiso") DO NOTHING;

INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE (
    r.nombre IN ('Administrador', 'Servicio de Alimentación')
    AND p."nombrePermiso" IN (
        'quota_index', 'quota_show', 'quota_new', 'quota_update', 'quota_destroy'
    )
) OR (
    r.nombre IN ('Jefe de Servicio', 'Sector Comedor')
    AND p."nombrePermiso" IN ('quota_index', 'quota_show')
)
ON CONFLICT DO NOTHING;

COMMIT;
