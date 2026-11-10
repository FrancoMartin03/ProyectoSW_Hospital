# Guía: excepciones y validaciones en el backend

> Para todo el equipo (grupo 19) y para refactorizar.
> Objetivo: que **todos los módulos** informen los errores de la misma forma, para que la API
> responda siempre con el código HTTP correcto y el mismo formato JSON, y para cumplir con el
> requisito de "validaciones del servidor en un módulo aparte".

---

## 1. La idea en una figura

```
controlador ──llama──> service ──llama──> validator (formato de los datos, sin base de datos)
                         │
                         │  si algo falla:  raise NotFoundError / ConflictError / ...
                         ▼
             manejador de errores de la API  ──>  HTTP 4xx + JSON con formato único
```

Cada capa tiene su responsabilidad:

| Capa | Hace | **No** hace |
|---|---|---|
| **Validator** (`core/validators/`) | Revisa formato, tipos, requeridos y longitudes. Normaliza (`strip`, `int`, minúsculas). Devuelve `(datos, errores)` | Consultar la base. Lanzar excepciones. Saber de HTTP |
| **Service** (`core/services/`) | Reglas de negocio con la base: existe, es del sector, el estado lo permite, no está duplicado. Ante un problema, **lanza** la excepción que corresponde | Devolver `None` para avisar errores. Devolver códigos HTTP. Usar `ValueError` |
| **Controlador API** (`web/...`) | Lee el request, llama al service y devuelve el resultado con `jsonify` | Atrapar cada excepción con `try/except` (lo hace el manejador) |
| **Controlador Jinja** (aplicación privada) | Llama al service, atrapa `AppError` y muestra `flash(e.mensaje)` | — |
| **Manejador** (`web/handlers/api_errors.py`) | Convierte cualquier `AppError` en la respuesta JSON con su código | — |

**Por qué así:** el mismo service lo usan las vistas Jinja y la API. Si el service supiera de HTTP (devolviera `404` o llamara a `abort`), quedaría atado a una sola de las dos. Con excepciones, el service dice **qué pasó** y cada capa web decide **cómo mostrarlo**.

---

## 2. Las excepciones

Archivo: `admin/src/core/excepciones/excepciones.py`.

```python
"""Excepciones de dominio de la aplicación. Cada una sabe qué código HTTP le corresponde."""
from http import HTTPStatus


class AppError(Exception):
    """Base de todas las excepciones de la aplicación."""

    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, mensaje: str, campos: dict | None = None, detalle: dict | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.campos = campos or {}     # errores por campo: {"nombre": "Debe ingresar un nombre"}
        self.detalle = detalle or {}   # datos extra para el front: {"fechas": [...]}


class ValidationError(AppError):
    """Los datos recibidos son inválidos (400)."""
    status_code = HTTPStatus.BAD_REQUEST


class UnauthorizedError(AppError):
    """Falta el token, es inválido o venció (401)."""
    status_code = HTTPStatus.UNAUTHORIZED


class ForbiddenError(AppError):
    """El usuario no tiene permiso o el recurso es de otro sector (403)."""
    status_code = HTTPStatus.FORBIDDEN


class NotFoundError(AppError):
    """El recurso pedido no existe (404)."""
    status_code = HTTPStatus.NOT_FOUND


class ConflictError(AppError):
    """El estado actual no permite la operación (409)."""
    status_code = HTTPStatus.CONFLICT
```

Es compatible con lo que ya existe: `raise NotFoundError("Pedido no encontrado.")` sigue funcionando igual.

**Transitorio:** `AppError` hereda de `ValueError` (no de `Exception`) para que los controladores que todavía atrapan `ValueError` sigan funcionando mientras se migran los módulos; cuando ninguno lo use, vuelve a heredar de `Exception`.

### Cuál usar

| Situación | Excepción | Ejemplo |
|---|---|---|
| Faltan datos, formato o tipo inválido, valor fuera de rango | `ValidationError` | DNI con letras, cantidad 0, motivo vacío, fecha mal escrita |
| Sin token, token inválido o vencido | `UnauthorizedError` | Solo lo lanza el decorador de la API |
| Rol sin permiso o recurso de otro sector | `ForbiddenError` | Un Jefe pide un pedido de otro sector |
| El recurso no existe | `NotFoundError` | `GET /api/requests/999` |
| Existe, pero su estado o los datos actuales no lo permiten | `ConflictError` | Pedido ya autorizado, DNI duplicado, comida ya entregada, cupo duplicado, versión desactualizada |

**Regla práctica para 400 o 409:**
- si el problema está **en lo que mandó el cliente** (formato, requeridos), es `ValidationError`;
- si lo que mandó está bien, pero **choca con lo que ya hay en la base**, es `ConflictError`.

### Equivalencias con `core/exceptions.py` (el archivo viejo)

| Vieja | Nueva |
|---|---|
| `ForbiddenSectorError` | `ForbiddenError` |
| `AlreadyAuthorizedError` | `ConflictError` |
| `DuplicatedRequestError` | `ConflictError`, con `detalle={"fechas": [{"fecha": ..., "request_id": ...}]}` |
| `ValueError` usado como error de negocio | `ValidationError`, `ConflictError` o `NotFoundError`, según el caso |
| `return None` para avisar "no existe" | `raise NotFoundError(...)` |

Cuando todos los módulos migren, se borra `core/exceptions.py`. Mientras tanto conviven, pero **el código nuevo usa solo las nuevas**.

---

## 3. El manejador de errores de la API

Archivo: `admin/src/web/handlers/api_errors.py`.

```python
"""Traduce las excepciones de dominio a respuestas JSON para los endpoints de la API."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.core.excepciones.excepciones import AppError

logger = logging.getLogger(__name__)

MENSAJES_HTTP = {
    400: "La solicitud es inválida.",
    401: "Debe iniciar sesión para acceder a este recurso.",
    403: "No tiene permisos para realizar esta operación.",
    404: "El recurso solicitado no existe.",
    405: "El método no está permitido para esta URL.",
    415: "El formato del cuerpo de la solicitud no es válido. Envíe JSON.",
}


def registrar_errores_api(blueprint):
    """Registra en el blueprint el manejo uniforme de AppError como JSON."""

    @blueprint.errorhandler(AppError)
    def manejar_app_error(error):
        """Devuelve el error con su código HTTP y el formato común de la API."""
        cuerpo = {"status": int(error.status_code), "error": error.mensaje}
        if error.campos:
            cuerpo["campos"] = error.campos
        if error.detalle:
            cuerpo["detalle"] = error.detalle
        logger.info("%s %s", int(error.status_code), error.mensaje)
        return jsonify(cuerpo), error.status_code

    @blueprint.errorhandler(HTTPException)
    def manejar_http_exception(error):
        """Devuelve en JSON los errores HTTP de Flask/Werkzeug (405, abort(...), etc.)."""
        mensaje = MENSAJES_HTTP.get(error.code, "No se pudo procesar la solicitud.")
        return jsonify({"status": error.code, "error": mensaje}), error.code

    @blueprint.errorhandler(Exception)
    def manejar_error_inesperado(error):
        """Registra el error completo en el log y devuelve un 500 genérico, sin detalles internos."""
        logger.exception("Error inesperado en la API")
        return jsonify({"status": 500,
                        "error": "Ocurrió un error interno. Intentá nuevamente más tarde."}), 500
```

Son tres handlers y Flask usa el más específico: un `AppError` responde con su propio código; una `HTTPException` (405, `abort(...)`) responde con su código; cualquier otra excepción responde un 500 genérico y deja el error completo en el log.

Se registra **solo en los blueprints que devuelven JSON**, justo después de crearlos:

```python
requests_api = Blueprint("requests_api", __name__, url_prefix="/api/requests")
registrar_errores_api(requests_api)
```

Las vistas Jinja no lo registran: ahí el usuario necesita una página con un mensaje, no un JSON (ver sección 6).

---

## 4. Los validators

Carpeta: `admin/src/core/validators/`. Ya existe `sectorvalidator.py`, que sirve de modelo.

### Contrato

```python
def validar_<accion>_<recurso>(data: dict) -> tuple[dict, dict]:
    """Valida y normaliza los datos de entrada. Devuelve (datos_limpios, errores_por_campo)."""
```

- `datos`: los valores **ya normalizados**, sin espacios sobrantes, con `int` en lugar de texto, etc. El service trabaja con estos, nunca con el `data` original.
- `errores`: `{campo: mensaje}`. Si está vacío, los datos son válidos.
- Las claves de `errores` son **los nombres de los campos del JSON o del formulario**, así el front sabe junto a qué input mostrar cada mensaje.
- Los mensajes van en español, terminan en punto y le hablan al usuario final.
- **No consultan la base.** "¿El DNI ya existe?" o "¿el sector está activo?" son reglas del service.

### Dónde se llama: al principio del service

```python
from src.core.validators.sectorvalidator import validar_crear_sector
from src.core.excepciones.excepciones import ValidationError, ConflictError


def create_sector(data: dict):
    """Crea un sector validando formato y unicidad del nombre."""
    datos, errores = validar_crear_sector(data)
    if errores:
        raise ValidationError("Los datos del sector son inválidos.", campos=errores)

    existe = db.session.scalar(                                 # regla con la base
        select(Sector).where(func.lower(Sector.nombre) == datos["nombre"].lower())
    )
    if existe:
        raise ConflictError("Ya existe un sector con ese nombre.",
                            campos={"nombre": "Este nombre ya está en uso."})
    ...
```

Al llamarlo desde el service, **cualquier** camino (Jinja, API o un script) pasa por la misma validación.

### Revisión de `sectorvalidator.py`

Está bien encaminado: devuelve `(datos, errores)`, normaliza y no toca la base. Además, la expresión regular nueva resuelve el problema de la auditoría (con `isalpha()` se rechazaban nombres del enunciado como "Niño Sano 63 Y 16"). Hay cuatro ajustes:

1. **La clave de la descripción no es consistente.** Si viene descripción, se guarda en `datos["descripcion"]`; si no viene, en `datos["desc"] = None`. Tiene que ser siempre la misma clave: `datos["descripcion"] = None`.
2. **`jefes_ids` no verifica que sea una lista.** Si llega `"12"` (texto), el `for` recorre los caracteres `"1"` y `"2"`. Agregar antes del `for`:
   ```python
   if not isinstance(jefes_id, list):
       errores["jefes_ids"] = "Los jefes seleccionados deben enviarse como una lista."
   ```
   Conviene además rechazar `bool`, porque `int(True)` da `1`.
3. **El doble nombre de campo** (`"nombre"` o `"nomb"`, `"descripcion"` o `"desc"`) sirve como transición mientras la aplicación privada siga mandando `nomb`. Para la API documentar solo `nombre` y `descripcion`, y sacar los alias cuando los formularios se actualicen.
4. **Nombre del archivo.** Acordar una convención para todos. Propuesta: `<modulo>_validator.py` (`sector_validator.py`, `authorization_validator.py`, `request_validator.py`, ...).

---

## 5. Ejemplo: antes y después

Este ejemplo usa `PUT /api/requests/{id}` según el código del 28/10, así que el detalle puede haber cambiado. Sirve igual para cualquier módulo.

### Antes

```python
# service
def update_request(request_id, data, sector_usuario):
    pedido = db.session.get(Pedido, request_id)
    if pedido is None:
        return None                                          # el 404 lo adivina el controlador
    if sector_usuario is not None and sector_usuario != pedido.sector_id:
        raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
    if pedido.estado != EstadoPedido.CONFIRMADO:
        raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")
    detalle = data.get('detalle')
    if not detalle:
        raise ValueError("El detalle de comida es requerido.")
    ...

# controlador: un except por cada error, repetido en cada endpoint
    try:
        pedido = RequestService.update_request(request_id, data, sector_usuario)
    except ForbiddenSectorError as e:
        return jsonify({'error': str(e)}), 403
    except AlreadyAuthorizedError as e:
        return jsonify({'error': str(e)}), 409
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404
    return jsonify(pedido), 200
```

### Después

```python
# validator: core/validators/request_validator.py
def validar_modificar_pedido(data: dict) -> tuple[dict, dict]:
    """Valida el cuerpo del PUT de un pedido."""
    errores, datos = {}, {}
    detalle = data.get("detalle")
    if not isinstance(detalle, list) or not detalle:
        errores["detalle"] = "El detalle de comidas es obligatorio."
    else:
        datos["detalle"] = detalle      # más validaciones de formato acá
    return datos, errores


# service
def update_request(request_id, data, sector_usuario):
    """Reemplaza las personas de un pedido confirmado del sector del usuario."""
    datos, errores = validar_modificar_pedido(data)
    if errores:
        raise ValidationError("Los datos del pedido son inválidos.", campos=errores)

    pedido = db.session.get(Pedido, request_id)
    if pedido is None:
        raise NotFoundError("Pedido no encontrado.")
    if sector_usuario is not None and sector_usuario != pedido.sector_id:
        raise ForbiddenError("No tiene permisos para acceder a este pedido.")
    if pedido.estado != EstadoPedido.CONFIRMADO:
        raise ConflictError("El pedido ya fue autorizado o rechazado.")
    ...
    return PedidoDTO.from_entity(pedido)


# controlador API: sin try/except, el manejador se ocupa de los errores
@requests_api.route("/<int:request_id>", methods=["PUT"])
@permission_required("gestionar_pedidos")   # se reemplaza por el decorador de token (B8)
def update_request(request_id):
    """Modifica un pedido confirmado del sector del usuario."""
    data = request.get_json(silent=True) or {}
    pedido = RequestService.update_request(request_id, data, sector_del_usuario())
    return jsonify(pedido), HTTPStatus.OK
```

**Qué se gana:**
- el controlador pasa de unas 40 líneas a 4;
- todos los endpoints responden con el mismo formato;
- el 404 deja de depender de que alguien se acuerde de chequear `None`;
- el front recibe `campos` para marcar cada input con su error.

---

## 6. En las vistas Jinja (aplicación privada)

No usan el manejador JSON. Atrapan **la base** y muestran el mensaje:

```python
from src.core.excepciones.excepciones import AppError


@sector_bp.route("/create", methods=["POST"])
@permission_required("sector_new")
def create():
    """Crea un sector desde el formulario de administración."""
    try:
        SectorService.create_sector(request.form.to_dict())
    except AppError as e:
        flash(e.mensaje, "danger")
        # opcional: pasar e.campos al template para marcar cada input con su error
        return render_template("sectors/crear_sector.html", form_data=request.form,
                               errores=e.campos), int(e.status_code)
    flash("Sector creado correctamente.", "success")
    return redirect(url_for("sector.index"))
```

---

## 7. Reglas para todos

1. **No usar `ValueError` para errores de negocio.** Siempre una de las excepciones de la sección 2.
2. **No devolver `None` para avisar que algo no existe.** Usar `raise NotFoundError(...)`.
3. **No escribir `except Exception: pass`** ni atrapar excepciones para devolver otra genérica. Si hay que deshacer una transacción:
   ```python
   try:
       ...
       db.session.commit()
   except Exception:
       db.session.rollback()
       raise                       # se relanza: el manejador la registra en el log y devuelve un 500 en JSON sin detalles internos
   ```
4. **Capturar `IntegrityError` de SQLAlchemy** cuando haya restricciones únicas (cupos, DNI, nombre de sector) y relanzarlo como `ConflictError`. Así, si dos usuarios guardan lo mismo a la vez, se responde 409 y no 500.
5. **Los mensajes no exponen detalles internos:** nada de `str(exc)` de la base ni stack traces. Esos van al log, no al usuario.
6. **El orden de los chequeos importa:** validación de formato (400), después existencia (404), después permiso o sector (403), después estado (409). Excepción: Autorizaciones pone el 409 de versión antes del 400 de pertenencia, y lo documenta.
7. **Docstring en cada validator y en cada función de service** que se toque.
8. **En la API no se usa `abort()`:** siempre `raise UnauthorizedError` / `ForbiddenError` / `NotFoundError`, etc. `abort()` se reserva para casos de Flask que no son de negocio.

---

## 8. Checklist por módulo

Cada responsable copia esta lista en su merge request y la tilda:

- [ ] El service ya no lanza `ValueError` ni devuelve `None` para errores.
- [ ] Se reemplazaron `ForbiddenSectorError`, `AlreadyAuthorizedError` y `DuplicatedRequestError` por las nuevas.
- [ ] Existe `core/validators/<modulo>_validator.py` con la validación de formato de cada operación de escritura (crear y modificar).
- [ ] El service llama al validator al principio y lanza `ValidationError(..., campos=errores)`.
- [ ] Las restricciones únicas capturan `IntegrityError` y responden `ConflictError`.
- [ ] Los blueprints JSON del módulo tienen `registrar_errores_api(...)` y sus endpoints no tienen `try/except` por cada error.
- [ ] Las vistas Jinja del módulo atrapan `AppError` y muestran `flash(e.mensaje)`.
- [ ] Se probó con curl o Postman un caso de cada código (400, 403, 404, 409) y el cuerpo tiene el formato común.
- [ ] Los errores nuevos de los endpoints del módulo están en "Ampliaciones de la API".

### Orden de adopción

1. **Base común**: `excepciones.py` con `AppError` y `api_errors.py`. Se mergea primero y lo hace una sola persona.
2. **Cada módulo en su rama**: Sectores ya tiene validator y es buen candidato para ir primero como ejemplo. Después Pedidos, Autorizaciones, Personal, Usuarios, Entregas y Resúmenes.
3. **Cuando ningún archivo importe `core/exceptions.py`**, se borra.

---

## Anexo A. Sección para agregar en "Ampliaciones de la API"

> **Formato de errores (todas las rutas `/api/*`)**
>
> Toda respuesta de error devuelve un JSON con esta forma:
>
> ```json
> {
>   "status": 409,
>   "error": "El pedido ya fue autorizado o rechazado.",
>   "campos": {"motivo": "El motivo es obligatorio."},
>   "detalle": {"fechas": [{"fecha": "2026-11-10", "request_id": 41}]}
> }
> ```
>
> - `status` y `error` están siempre.
> - `campos` aparece en los 400 de validación, con un mensaje por cada campo inválido, para mostrarlo junto al input.
> - `detalle` aparece cuando el front necesita datos extra para resolver el error (por ejemplo, los pedidos existentes en un 409 de fechas ocupadas).
>
> Códigos: 400 datos inválidos · 401 token ausente, inválido o vencido · 403 sin permiso o recurso de otro sector · 404 recurso inexistente · 409 conflicto con el estado actual · 503 mantenimiento.

---

## Anexo B. Prompt para el agente (un módulo por vez)

```text
Te adjunto GUIA_errores_y_validaciones.md. Leela entera antes de empezar.

Tarea: migrar SOLO el módulo <NOMBRE DEL MÓDULO> (archivos: <service>, <controlador>,
<validator si existe>) al esquema de excepciones y validaciones de la guía.
Trabajá en admin/, en la rama "refactor-errores-<modulo>" creada desde development.

Actitud: hacé solo lo que pide la guía para este módulo. No toques otros módulos ni la
lógica de negocio: cambiá cómo se informan los errores, no qué se valida.
Si encontrás una regla de negocio que te parece mal, anotala y avisame, pero no la cambies.
Si algo de la guía no coincide con el código real (por ejemplo, ya no existe una función o
la carpeta de excepciones tiene otro nombre), frená y preguntame.

Pasos:
1. Verificá que existan src/core/excepciones/excepciones.py con AppError y
   src/web/handlers/api_errors.py. Si no existen, frená: son la base común y las hace
   otra persona.
2. Listá cada raise, cada return None y cada try/except del módulo, y decime con qué
   excepción nueva lo reemplazarías (tabla "Equivalencias" y "Cuál usar"). Esperá mi OK.
3. Aplicá los cambios: validator al principio del service, excepciones nuevas,
   IntegrityError -> ConflictError, registrar_errores_api en los blueprints JSON,
   AppError + flash en las vistas Jinja. Sin cambiar la lógica.
4. Probá un caso de cada código (400, 403, 404, 409) con el test client de Flask o curl,
   y mostrame el JSON de cada uno.
5. Commit sin push: "refactor: excepciones y validaciones en <modulo>".
6. Explicame en español qué cambiaste en cada archivo y por qué, y completá el checklist
   de la sección 8 de la guía.
```
