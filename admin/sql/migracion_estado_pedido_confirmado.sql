-- Revierte el nombre del estado inicial del pedido al valor definido por el dominio.
ALTER TYPE estadopedido RENAME VALUE 'PENDIENTE' TO 'CONFIRMADO';