# Ampliaciones de la API — Grupo 19

Cambios y endpoints nuevos respecto de la Etapa 1. Solo se anota lo que cambia.
Las marcadas con **(G)** son decisiones del grupo; el resto lo pide el enunciado.

## Convenciones

- Fechas `AAAA-MM-DD`, con formato estricto. Fechas y horas ISO 8601 con microsegundos y zona horaria.
- "Hoy" lo calcula el servidor con la hora de Argentina.
- Paginación: `page` y `per_page` (máximo 25).
- Token `Authorization: Bearer` en todos los endpoints, salvo login, Google, `/api/configuration` y `/api/health`. El 401 va antes que cualquier otra validación.
- **(G)** Errores con formato único:
  ```json
  {"status": 409, "error": "mensaje", "campos": {"campo": "mensaje"}, "detalle": {}}
  ```
  `campos` aparece solo en los 400 de validación y `detalle` solo cuando hay datos extra. Un error inesperado devuelve 500 con un mensaje genérico.

## Cambios en el modelo

- `solicitud_comida.condicion` acepta `NULL`: los almuerzos de residentes no tienen condición.
- `pedido.motivo_rechazo` y `pedido.rechazado_por_id`.
- **(G)** `sector.es_residentes`: identifica al sector Residentes. Solo puede haber uno, por índice único parcial.
- **(G)** Tabla `historial_autorizacion`: un registro por cada solicitud que cambia de estado, con usuario, fecha y hora, operación, estado anterior y estado nuevo.
- `pedido.ultimaModificacion` se usa como versión del pedido. La actualiza todo lo que modifica el pedido o sus solicitudes.
- Migración para bases existentes: `sql/migracion_etapa2_autorizaciones.sql`.

## Autorización de pedidos (Servicio de Alimentación)

Reglas generales:

- Pedido de un día anterior: solo lectura.
- Pedido autorizado: se puede corregir si es de hoy o de una fecha futura y no tiene comidas entregadas.
- Pedido rechazado: no se puede autorizar.
- Las cantidades pedidas no se modifican. Las autorizadas salen de las solicitudes autorizadas, y una entregada cuenta como autorizada **(G)**.
- **(G)** Si se autoriza o se corrige con todo "no autorizado", el pedido queda rechazado. En ese caso el `motivo` es obligatorio y el rechazo es definitivo.

**`GET /api/authorizations`**
- **Entrada nueva:** filtros `sector_id`, `tipo_comida`, `tipo_menu` y `condicion` (`regular`, `excepcion` o `todas`).
- **Salida:** totales pedidos y autorizados por separado, por comida y tipo de menú, con regulares, excepciones y sin condición. Incluye `ultima_modificacion`.
- **(G)** Con filtros de comida, menú o condición, se listan los pedidos que tienen al menos una solicitud que cumple el filtro, y los totales cuentan solo esas solicitudes.
- **Errores:** 400 si un filtro es inválido.

**`GET /api/authorizations/{id}`**
- **Salida nueva:** `ultima_modificacion`, `motivo_rechazo`, `revision` (usuario y fecha de la última revisión) y, por solicitud, `condicion` (puede ser `null`) y `entregada`.
- **(G)** `permisos_ui`: qué acciones permite el pedido y por qué no (`dia_anterior`, `rechazado` o `entregas_registradas`). Lo calcula el servidor.

**`PUT /api/authorizations/{id}`**
- **Entrada:** `ultima_modificacion` y una decisión `{solicitud_id, autorizada}` por **cada** solicitud del pedido. `motivo` (opcional; obligatorio si todas las decisiones son `false`).
- **409:** pedido de un día anterior, rechazado, con comidas entregadas, o `ultima_modificacion` distinta de la actual.
- **(G)** El 409 de versión se valida antes que el 400 de "solicitud que no pertenece al pedido": si el Jefe de Servicio modificó el pedido, las solicitudes cambian de id.
- **(G)** Reenviar las mismas decisiones no genera cambios ni una versión nueva.

**`POST /api/authorizations/{id}/reject`**
- **Entrada:** `motivo`, obligatorio, hasta 255 caracteres. **(G)** También `ultima_modificacion`.
- **409:** pedido de un día anterior, ya rechazado, ya autorizado (se corrige con todo "no autorizado"), o versión distinta.
- El motivo se ve también en `GET /api/requests/{id}`.

**`GET /api/authorization-dates`** (nuevo)
- **Entrada:** `fecha_desde` y `fecha_hasta` obligatorios; `sector_id` y `estado` opcionales.
- **Salida:** por cada fecha con pedidos, la cantidad de pendientes, autorizados y rechazados. **(G)** Además, `fecha_anterior_con_datos` y `fecha_siguiente_con_datos`, para navegar el calendario.
- **(G)** Rango de 93 días como máximo.

**`POST /api/resident-lunches`** (nuevo)
- **Entrada:** `fecha_desde`, `fecha_hasta` opcional, y `excluir` (lista de DNI).
- **Salida:** cantidad de almuerzos generados y lista de omitidos con su motivo: `excluido`, `ya_generado`, `ya_asignado` (con el sector) o `pedido_rechazado` (el pedido de Residentes de esa fecha está rechazado).
- Por cada fecha y cada residente activo, crea un almuerzo ya autorizado, sin condición y sin consumir cupo, en el pedido de Residentes de esa fecha. Si ese pedido no existe, lo crea.
- **(G)** Se omite al residente si ya tiene el almuerzo en otro sector con el pedido pendiente o autorizado. Si ese almuerzo está rechazado o no autorizado, se le genera igual.
- **(G)** Rango de 31 días como máximo.
- **Errores:** 400 si incluye fechas pasadas o si no existe el sector Residentes.

**Cupos (`/api/quotas`)**
- Se elimina el 400 por cantidad menor a lo autorizado.
- Duplicado sector + comida: 409.
- **(G)** No se pueden crear cupos para el sector Residentes (400).

**CSV** (`formato=csv` en `GET /api/authorized-meals` y `GET /api/summaries/authorizations`)
- Rango de fechas obligatorio. `authorized-meals` pasa de una sola fecha a rango.
- Mismos filtros que el JSON y los mismos valores que la pantalla. Codificación UTF-8 con BOM.

## Datos generales

- **(G)** `GET /api/menu-types` y `GET /api/personnel-types`: catálogo completo en JSON, sin paginar.
- **(G)** `GET /api/configuration`: además de lo que pide el enunciado, devuelve `fecha_servidor`.
- **(G)** `GET /api/health`: sin token, para que el modo kiosco detecte si se perdió la conexión.

## A completar por cada módulo

- **Autenticación** (Juan Pablo): login, logout, me y Google con token; expiración y revocación al cerrar sesión.
- **Personal** (Juan Pablo): sector actual en lugar de asignación vigente; sin parámetro `fecha`.
- **Pedidos** (Marcos): residentes entre sectores (409), fechas ocupadas, horario de corte, orden de excepciones, motivo de rechazo en el detalle.
- **Entregas y comidas autorizadas** (Franco): tipo de menú tomado del servidor, responsable del retiro, rango de fechas y CSV.
- **Resúmenes** (Cristian): condición (filtro, agrupamiento y totales), residentes aparte y CSV.
- **Sectores** (Cristian): casilla `es_residentes` en el formulario.