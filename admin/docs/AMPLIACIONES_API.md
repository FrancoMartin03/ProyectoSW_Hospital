# Ampliaciones de la API - Grupo 19

Lo que cambia respecto de la Etapa 1. Aclaramos qué decidimos nosotros.

## Convenciones
- Fechas `AAAA-MM-DD`. Fechas con hora en ISO 8601, con microsegundos y zona horaria.
- "Hoy" lo calcula el servidor con la hora de Argentina.
- Paginación con `page` y `per_page` (máximo 25).
- Todo pide `Authorization: Bearer` salvo login, Google, `/api/configuration` y `/api/health`. El 401 va primero.
- Decidimos usar un solo formato de error:
  ```json
  {"status": 409, "error": "mensaje", "campos": {"campo": "mensaje"}, "detalle": {}}
  ```
  `campos` solo viene en los 400 de validación y `detalle` cuando hay datos extra. Un error inesperado da 500 con un mensaje genérico.

## Cambios en el modelo
- `solicitud_comida.condicion` acepta `NULL`: los almuerzos de residentes no tienen condición.
- Nuevos `pedido.motivo_rechazo` y `pedido.rechazado_por_id`.
- Agregamos `sector.es_residentes` para marcar el sector Residentes (uno solo, con índice único).
- Agregamos la tabla `historial_autorizacion`: un registro por solicitud que cambia de estado (usuario, fecha y hora, operación, estado anterior y nuevo).
- `pedido.ultimaModificacion` sirve de control de versión: cambia con cualquier cambio del pedido o sus solicitudes.
- Migración para bases existentes: `sql/migracion_etapa2_autorizaciones.sql`.

## Reglas de autorización
- Pedido de un día anterior: solo lectura.
- Pedido autorizado: se puede corregir si es de hoy o futuro y no tiene comidas entregadas.
- Pedido rechazado: no se puede autorizar.
- Las cantidades pedidas no cambian. Las autorizadas salen de las solicitudes autorizadas (decidimos contar también las entregadas).
- Decidimos que si se autoriza o corrige todo como "no autorizado", el pedido quede rechazado, con `motivo` obligatorio y sin vuelta atrás.

## GET /api/authorizations
- Filtros nuevos: `sector_id`, `tipo_comida`, `tipo_menu` y `condicion` (`regular`, `excepcion` o `todas`).
- Devuelve `ultima_modificacion` y los totales pedidos y autorizados por separado, por comida y menú, con regulares, excepciones y sin condición.
- Decidimos que, con filtro de comida, menú o condición, salgan los pedidos con alguna solicitud que cumpla y los totales cuenten solo esas.
- Filtro inválido: 400.

## GET /api/authorizations/{id}
- Agrega `ultima_modificacion`, `motivo_rechazo`, `revision` (quién revisó y cuándo) y, por solicitud, `condicion` (puede ser `null`) y `entregada`.
- Agregamos `permisos_ui`: qué se puede hacer con el pedido y, si no, por qué (`dia_anterior`, `rechazado` o `entregas_registradas`). Lo calcula el servidor.

## PUT /api/authorizations/{id}
- Recibe `ultima_modificacion` y una decisión `{solicitud_id, autorizada}` por cada solicitud del pedido. `motivo` solo es obligatorio si todas son `false`.
- 409 si el pedido es de un día anterior, está rechazado, tiene entregas o cambió la versión.
- El 409 de versión va antes que el 400 de "solicitud que no pertenece al pedido". Lo decidimos así porque si el Jefe de Servicio cambió el pedido, las solicitudes pueden tener otros ids.
- Mandar las mismas decisiones otra vez no cambia nada ni genera versión nueva.

## POST /api/authorizations/{id}/reject
- Ahora el motivo es obligatorio (máximo 255 caracteres).
- También pide `ultima_modificacion`, como el PUT, para no rechazar un pedido que alguien acaba de cambiar (lo agregamos nosotros).
- No se puede rechazar un pedido de un día anterior ni uno ya rechazado (409).
- Si el pedido ya estaba autorizado, no se rechaza (409): se corrige marcando todo como no autorizado.
- El motivo también aparece en `GET /api/requests/{id}`.

## GET /api/authorization-dates (nuevo)
- Lo agregamos porque el calendario necesita saber qué días tienen pedidos.
- Pide `fecha_desde` y `fecha_hasta`; acepta `sector_id` y `estado`.
- Por cada fecha con pedidos devuelve cuántos hay pendientes, autorizados y rechazados.
- Decidimos sumar `fecha_anterior_con_datos` y `fecha_siguiente_con_datos` para que las flechas salten a días con pedidos, y limitar el rango a 93 días.

## POST /api/resident-lunches (nuevo)
- Recibe `fecha_desde`, `fecha_hasta` (opcional) y `excluir`.
- `excluir` es una lista de DNI: es el `person_id` del enunciado, porque en el sistema la persona se identifica por su DNI.
- Por cada fecha y residente activo crea un almuerzo autorizado, sin condición ni cupo, en el pedido de Residentes de esa fecha (si no existe, lo crea).
- Devuelve cuántos generó y los omitidos con su motivo: `excluido`, `ya_generado`, `ya_asignado` (con el sector) o `pedido_rechazado`.
- Decidimos omitir al residente que ya tiene almuerzo en otro sector con pedido pendiente o autorizado; si está rechazado o no autorizado, se le genera igual.
- Rango de 31 días como máximo (decisión nuestra).
- 400 si hay fechas pasadas o no existe el sector Residentes.

## Pedidos (`/api/requests`)

Cambios comunes implementados:

- **Autenticación nueva:** JWT enviado en `Authorization: Bearer <token>`; identidad y sector obtenidos del usuario autenticado.
- **(G)** Permisos por acción en lugar de `gestionar_pedidos`. El Jefe de Servicio conserva las cinco acciones sobre su sector; el Administrador conserva el acceso administrativo previo.
- **Salida de errores:** validaciones y errores de negocio usan el formato común. Los errores de formato devuelven 400 con `campos`; los recursos inexistentes, 404.
- Migración para bases existentes: `sql/migracion_permisos_pedidos.sql` (idempotente). Conserva el permiso anterior por compatibilidad, pero la API nueva exige los granulares.

**`GET /api/requests/`**
- **(G)** **Permiso nuevo:** `request_index`.
- **Salida nueva:** errores 400 con `campos` para fechas que no respetan `AAAA-MM-DD`, rangos invertidos u opciones de filtro inválidas.

**`GET /api/requests/{id}`**
- **(G)** **Permiso nuevo:** `request_show`.
- **Salida nueva:** `motivo_rechazo` en el nivel principal del detalle; puede ser `null`. La `condicion` de cada solicitud también puede ser `null` para los almuerzos especiales de residentes.

**`POST /api/requests/`**
- **(G)** **Permiso nuevo:** `request_new`.
- **Entrada nueva:** `excluir_fechas`, lista opcional de fechas `AAAA-MM-DD` dentro de `desde` y `hasta`. Si se omite, no se excluye ningún día. No admite repetidos ni excluir todo el período.
- **Cambio:** las cargas diarias, semanales y mensuales generan un pedido por cada día del rango seleccionado, menos las exclusiones. Semanal ya no avanza cada siete días ni mensual repite un día por mes. Sin `hasta`, el rango es de un solo día.
- **409:** si alguna fecha seleccionada ya tiene pedido para el sector, no se registra ningún día de la carga. `detalle.fechas` incluye `{fecha, request_id}` por cada conflicto. Las fechas excluidas no se consultan ni se crean.
- **400:** exclusiones inválidas (con `campos`) o selección que incluye fechas pasadas. La fecha actual se calcula en la zona horaria de la aplicación; solo se comprueban los días seleccionados.
- **Salida nueva:** errores 400 con `campos` para cuerpos JSON malformados, fechas inválidas o detalle con comidas/DNIs repetidos o de formato inválido.
- **Errores:** la selección administrativa de un sector inexistente devuelve 404, en lugar de terminar como un error inesperado.

Ejemplo del detalle de un conflicto para actualizar el calendario y abrir el pedido existente:

```json
{
  "status": 409,
  "error": "Ya existe un pedido para el sector en alguna fecha seleccionada.",
  "detalle": {
    "fechas": [{"fecha": "2026-12-03", "request_id": 42}]
  }
}
```

**`PUT /api/requests/{id}`**
- **(G)** **Permiso nuevo:** `request_update`.
- **Salida nueva:** errores 400 con `campos` para un detalle inválido, como en la creación.

**`DELETE /api/requests/{id}`**
- **(G)** **Permiso nuevo:** `request_destroy`.

## Cupos (`/api/quotas`)

Cambios comunes:

- **Autenticación nueva:** JWT enviado en `Authorization: Bearer <token>`, en lugar de la sesión.
- **(G)** Permisos por acción en lugar de `ver_cupos` y `gestionar_cupos`.
- **Salida de errores:** se unifica el formato JSON de los errores de validación y negocio: `status`, `error` y `campos` cuando corresponde.


**`GET /api/quotas/`**
- **(G)** **Permiso nuevo:** `quota_index`.
- **Salida nueva:** `pages`, cantidad total de páginas calculada a partir de `total` y `per_page`, con mínimo 1 incluso si no hay cupos.

**`GET /api/quotas/{id}`**
- **(G)** **Permiso nuevo:** `quota_show`.

**`POST /api/quotas/`**
- **(G)** **Permiso nuevo:** `quota_new`.
- **Salida nueva:** los errores 400 de validación de campos incluyen `campos`, con los mensajes asociados a cada campo inválido.
- **409:** duplicado sector + comida, incluida la violación de la restricción única al guardar (antes 400).
- **(G)** **Errores:** 400 si el sector está marcado como Residentes.

**`PUT /api/quotas/{id}`**
- **(G)** **Permiso nuevo:** `quota_update`.
- **Salida nueva:** los errores 400 de validación de campos incluyen `campos`, como en la creación.
- Se elimina el 400 por cantidad menor a lo autorizado. Cambiar el cupo no recalcula las solicitudes existentes.
- **409:** duplicado sector + comida, incluida la violación de la restricción única al guardar (antes 400).
- **(G)** **Errores:** 400 si el sector está marcado como Residentes.

**`DELETE /api/quotas/{id}`**
- **(G)** **Permiso nuevo:** `quota_destroy`.

##  Login (/api/auth) (nuevo)
- Implementamos login/logout con JWT (usando /web/api/tokens) el cual se almacena en el localStorage (ya que si el navegador se cierra, el servidor se baja, en comparacion a almacenarlo en sessionStorage o la cookie, este sigue siendo valido) con una duracion de 12 horas (720 minutos).
- Tambien implementamos el login con OAuth ( POST /api/auth/google ) con el siguiente funcionamiento:
   - El usuario selecciona el "Login con Google", y selecciona su cuenta.
   - Seguido de eso, Google emite un ticket (JWT firmado) y lo devuelve al cliente en el navegador.
   - El frontend toma ese token y hace la peticion al endpoint /api/auth/google mandando la credencial.
   - El backend recibe el token y usa las librerias de google para verificar que es autentico, osea la firma y fecha de expiracion
le corresponde al cliente configurado en GOOGLE_CLIENT_ID (en el archivo .env)
   - Cuando se verifica el correo extraido del token, el sitema hace validaciones a la BD, como por ejemplo: que el usuario este 
registrado, y/o este habilitado.
   - Por ultimo, si todo esta OK, el backend genera el JWT de la sesion y lo devuelve junto con los datos del usuario para que el 
frontend almacene la sesion y muestre el incio de la web
- Dichas credenciales de las variables de entorno como GOOGLE_CLIENT_ID y GOOGLE_CLIENT_SECRET se obtuvieron desde Google Console, registrando una aplicacion web y configurando las rutas para conectarse con google (en este caso desde el front: localHost:5173 y desde la url del frontend en el servidor).

##  Configuracion de CORS en config.py (nuevo)
- Se agrego la configuracion de CORS, que basicamente configura desde qué dominios el portal Vue puede llamar a la API.

## /web/api/decorator.py 
- Se implemento decorador para validar la sesion, es decir se valida que el token sea correcto para acceder a cierto modulo. Asi solo alcanza con escribir debajo de cada endpoint de la api: "@token_required"
- Ademas se implemento el mismo decorador que en la app privada, pero en este caso no se valida con flask-session sino que valida que el usuario logueado (almacenado sus datos en localStorage) tenga el permiso necesario para realizar cierta accion. Funcionando simplemente con: "@permission_required("permiso_de_ejemplo)".

## Exportacion a PDF, CSV y EXCEL
- Se agrego la posibilidad de exportar los resumenes a dichos formatos de archivos, implementando cada tipo en /web/handlers/csv.py, /web/handlers/excel.py y /web/handlers/pdf.py

## CSV
- Con `formato=csv` en `GET /api/authorized-meals` y `GET /api/summaries/authorization`.
- El rango de fechas es obligatorio; `authorized-meals` pasa de una fecha a un rango.
- Mismos filtros que el JSON y mismos valores que la pantalla. UTF-8 con BOM.

## Endpoints generales (decisiones nuestras)
- `GET /api/menu-types` y `GET /api/personnel-types`: catálogo completo, sin paginar.
- `GET /api/configuration`: suma `fecha_servidor` a lo que pide el enunciado.
- `GET /api/health`: sin token, para que el modo kiosco detecte si se cortó la conexión.

## Cambios en otros módulos
- Personal: cada persona tiene su sector actual (`sector_id`) en vez de una asignación vigente, y el listado no usa el parámetro `fecha`.
- Pedidos: si el sector ya tiene un pedido en alguna de las fechas, da 409. Las primeras personas de cada comida, hasta llenar el cupo, quedan como Regular y el resto como Excepción.
- Entregas: se puede indicar un responsable del retiro (`responsable_dni`); si ese DNI no existe, da 400.
- Resúmenes: la condición se usa como filtro y como agrupamiento, y los totales separan regulares, excepciones y residentes.
