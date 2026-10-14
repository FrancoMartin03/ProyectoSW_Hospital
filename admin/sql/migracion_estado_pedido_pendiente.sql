-- Ejecutar una sola vez en cada base existente antes de desplegar la aplicación
-- que usa EstadoPedido.PENDIENTE.
ALTER TYPE estadopedido RENAME VALUE 'CONFIRMADO' TO 'PENDIENTE';
