# Ampliaciones de la API - Grupo 19

Lo que cambia respecto de la Etapa 1. Aclaramos qué decidimos nosotros.

## Convenciones
- Fechas `AAAA-MM-DD`. Fechas con hora en ISO 8601, con microsegundos y zona horaria.
- "Hoy" lo calcula el servidor con la hora de Argentina.
- Paginación con `page` y `per_page` (máximo 25).
- Todo pide `Authorization: Bearer` salvo login, Google, refresh, `/api/configuration` y `/api/health`. El 401 va primero.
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

## Cupos (/api/quotas)
- Sacamos el 400 por cantidad menor a lo autorizado.
- Cupo repetido para el mismo sector y comida: 409.
- Decidimos no permitir cupos para el sector Residentes (400).

##  Login (/api/auth) (nuevo)
- Implementamos login/logout con JWT (usando /web/api/tokens) el cual se almacena en el localStorage (ya que si el navegador se cierra, el servidor se baja, en comparacion a almacenarlo en sessionStorage o la cookie, este sigue siendo valido) con una duracion de 30 minutos (`ACCESS_TOKEN_EXPIRES_MINUTES`), renovable con un refresh token de 12 horas (`REFRESH_TOKEN_EXPIRES_MINUTES`, ver `POST /api/auth/refresh`).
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
- Login y Google ahora también devuelven `refresh_token`; el resto de la respuesta no cambia.

## POST /api/auth/refresh (nuevo)
- **Rol(es):** cualquier usuario con sesión iniciada en el portal. No pide `Authorization: Bearer`.
- **Entrada:** `{"refresh_token": "<jwt>"}`.
- **Salida (200):** lo mismo que el login: `access_token`, `refresh_token`, `token_type`, `expires_at` y `user`.
- **Reglas:**
  - Los tokens llevan el claim `type` (`access` o `refresh`). Un token sin `type` se toma como `access`, para no invalidar los emitidos antes del cambio.
  - Rotación: el refresh token usado se revoca y se entrega uno nuevo. Cada refresh token sirve una sola vez.
  - Un refresh token no sirve como token de acceso (`token_required` responde 401 "Token de acceso inválido.") ni un token de acceso sirve para refrescar.
  - Se aplica el mismo chequeo de cuenta que en el login (usuario habilitado).
- **Errores:**
  - 400 si falta `refresh_token`.
  - 401 si es inválido, expiró, ya fue revocado o no es de tipo `refresh`.
  - 403 si el usuario ya no está habilitado.

## POST /api/auth/logout (cambio)
- **Rol(es):** usuario autenticado (`Authorization: Bearer`).
- **Entrada:** opcional `{"refresh_token": "<jwt>"}`. Sin body funciona como antes.
- **Salida (204):** sin contenido.
- **Reglas:** revoca el token de acceso. Si viene `refresh_token`, es válido y es del mismo usuario, también lo revoca. Si es inválido o de otro usuario, se ignora y el logout sigue.
- **Errores:** 401 si el token de acceso falta, es inválido, expiró o está revocado.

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
