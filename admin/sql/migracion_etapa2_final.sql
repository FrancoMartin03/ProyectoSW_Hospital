-- =====================================================================
-- MIGRACIÓN PRODUCCIÓN INCREMENTAL: después de migracion_produccion_etapa2.sql
-- Base: origin/development f0bb486 (la de la migración anterior) -> origin/development 843f3bb
-- ---------------------------------------------------------------------
-- Idempotente: se puede correr varias veces.
-- No borra filas ni pisa datos existentes. Solo:
--   * entrega: agrega responsable_nombre/apellido, quita la FK de responsable_dni a persona
--     (ahora el responsable puede no estar registrado) y lo pone NOT NULL si no hay nulos,
--   * crea system_configuration (modo mantenimiento y horario de corte) o le agrega lo que falte,
--   * inserta los permisos por acción nuevos y su asignación a roles (ON CONFLICT DO NOTHING).
-- Los permisos viejos (gestionar_cupos, ver_cupos, listar_entregas, ...) no se borran ni se
-- desasignan: el código ya no los usa.
-- No inserta usuarios, personas, pedidos ni entregas de demo.
-- =====================================================================
BEGIN;

-- ---------------------------------------------------------------------
-- 1. entrega: responsable de retiro no registrado en el sistema
-- ---------------------------------------------------------------------
ALTER TABLE entrega ADD COLUMN IF NOT EXISTS responsable_nombre VARCHAR(100);
ALTER TABLE entrega ADD COLUMN IF NOT EXISTS responsable_apellido VARCHAR(100);

DO $$
DECLARE
    c record;
BEGIN
    -- Quita cualquier FK sobre responsable_dni (el modelo ya no la tiene)
    FOR c IN
        SELECT con.conname
        FROM pg_constraint con
        JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = ANY (con.conkey)
        WHERE con.conrelid = 'entrega'::regclass AND con.contype = 'f'
          AND a.attname = 'responsable_dni'
    LOOP
        EXECUTE format('ALTER TABLE entrega DROP CONSTRAINT %I', c.conname);
        RAISE NOTICE 'entrega: FK % quitada', c.conname;
    END LOOP;

    -- NOT NULL solo si ninguna fila lo tiene vacío; no se inventan datos
    IF EXISTS (SELECT 1 FROM entrega WHERE responsable_dni IS NULL) THEN
        RAISE NOTICE 'entrega: hay filas con responsable_dni NULL; se deja nullable (revisar a mano).';
    ELSE
        ALTER TABLE entrega ALTER COLUMN responsable_dni SET NOT NULL;
    END IF;
END $$;

-- ---------------------------------------------------------------------
-- 2. system_configuration (modelo SystemConfiguration)
--    La app crea la fila al primer uso; acá no se inserta ninguna.
--    Los ADD COLUMN cubren el caso de que la tabla ya exista de un deploy intermedio
--    (antes del horario de corte); el DEFAULT completa las filas existentes.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS system_configuration (
    id                  SERIAL PRIMARY KEY,
    maintenance_mode    BOOLEAN      NOT NULL DEFAULT FALSE,
    maintenance_message VARCHAR(255) NOT NULL DEFAULT 'El sistema se encuentra en mantenimiento programado.',
    horario_corte       TIME         NOT NULL DEFAULT '18:00'
);
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS maintenance_mode BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS maintenance_message VARCHAR(255) NOT NULL
    DEFAULT 'El sistema se encuentra en mantenimiento programado.';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS horario_corte TIME NOT NULL DEFAULT '18:00';

-- ---------------------------------------------------------------------
-- 3. Permisos por acción nuevos (los de admin/sql/login_jp.sql que no estaban en la Etapa 2)
-- ---------------------------------------------------------------------
INSERT INTO permiso ("nombrePermiso") VALUES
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
    ('delivery_register'),
    ('delivery_index'),
    ('delivery_index_detail'),
    ('delivery_summary'),
    ('delivery_register_add'),
    ('summary_comparison_show'),
    ('authmeals_index'),
    ('authmeals_index_detail')
ON CONFLICT ("nombrePermiso") DO NOTHING;

-- ---------------------------------------------------------------------
-- 4. Asignación a roles (solo agrega; no quita asignaciones existentes)
--    Las listas son las de login_jp.sql; lo que el rol ya tenía queda igual.
-- ---------------------------------------------------------------------

-- A. Administrador: todos los permisos
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE r.nombre = 'Administrador'
ON CONFLICT DO NOTHING;

-- B. Jefe de Servicio: pedidos completos y consulta de cupos
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE r.nombre = 'Jefe de Servicio'
  AND p."nombrePermiso" IN (
      'request_index', 'request_show', 'request_new', 'request_update', 'request_destroy',
      'quota_index', 'quota_show'
  )
ON CONFLICT DO NOTHING;

-- C. Servicio de Alimentación: cupos, entregas (consulta), comidas autorizadas y comparativa
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE r.nombre = 'Servicio de Alimentación'
  AND p."nombrePermiso" IN (
      'quota_index', 'quota_show', 'quota_new', 'quota_update', 'quota_destroy',
      'delivery_index', 'delivery_index_detail', 'delivery_summary',
      'authmeals_index', 'authmeals_index_detail',
      'summary_comparison_show'
  )
ON CONFLICT DO NOTHING;

-- D. Sector Comedor: registro y consulta de entregas, comidas autorizadas y consulta de cupos
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.rol_id, p.permiso_id
FROM rol r CROSS JOIN permiso p
WHERE r.nombre = 'Sector Comedor'
  AND p."nombrePermiso" IN (
      'delivery_register', 'delivery_register_add', 'delivery_index','listar_personal',
      'delivery_index_detail', 'delivery_summary',
      'authmeals_index', 'authmeals_index_detail',
      'quota_index', 'quota_show'
  )
ON CONFLICT DO NOTHING;

-- ---------------------------------------------------------------------
-- 5. system_configuration: registros por página y horarios de cada comida
--    Mismos defaults que el modelo (los del kiosco). Si "hasta" < "desde", la comida
--    cruza la medianoche (cena 19:00-05:00). El DEFAULT completa la fila existente.
-- ---------------------------------------------------------------------
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS per_page INTEGER NOT NULL DEFAULT 10;
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS desayuno_desde TIME NOT NULL DEFAULT '05:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS desayuno_hasta TIME NOT NULL DEFAULT '11:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS almuerzo_desde TIME NOT NULL DEFAULT '11:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS almuerzo_hasta TIME NOT NULL DEFAULT '15:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS merienda_desde TIME NOT NULL DEFAULT '15:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS merienda_hasta TIME NOT NULL DEFAULT '19:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS cena_desde TIME NOT NULL DEFAULT '19:00';
ALTER TABLE system_configuration ADD COLUMN IF NOT EXISTS cena_hasta TIME NOT NULL DEFAULT '05:00';

COMMIT;

-- ---------------------------------------------------------------------
-- Verificación (correr después, son solo SELECT):
-- SELECT r.nombre, count(*) FROM rol_permiso rp JOIN rol r USING (rol_id) GROUP BY 1 ORDER BY 1;
-- SELECT column_name, is_nullable FROM information_schema.columns
--  WHERE table_name = 'entrega' AND column_name LIKE 'responsable%';
-- SELECT conname FROM pg_constraint WHERE conrelid = 'entrega'::regclass AND contype = 'f';
-- SELECT * FROM system_configuration;  -- incluye per_page y los horarios de comidas
-- ---------------------------------------------------------------------
