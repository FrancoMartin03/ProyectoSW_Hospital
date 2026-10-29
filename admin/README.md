### Instalación de Dependencias

1. Activa tu entorno virtual
2. Para instalar las librerías necesarias ejecuta:
   pip install -r requirements.txt

---------------------------------------------------
### crear archivo .env con la siguiente estructura

Copiar `admin/.env.example` como `admin/.env` y completar los valores. Para generar `SECRET_KEY` y `ACCESS_TOKEN_SECRET`: `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Si falta una variable obligatoria, la aplicación no arranca e indica cuál falta.

### configuración del token
ACCESS_TOKEN_SECRET=secreto_compartido_para_tokens_hs256

`ACCESS_TOKEN_SECRET` debe ser un secreto aleatorio fuerte, compartido por las interfaces que firman JWT HS256. Los tokens deben incluir el ID numérico del usuario en `sub` y una fecha de expiración Unix en `exp`.

El endpoint `GET /api/auth/me` recibe el token en `Authorization: Bearer <token>` y devuelve los datos del usuario autenticado. Los tokens faltantes, inválidos o vencidos reciben HTTP 401.

###

### si es la primera vez que cargas las tablas
### crear la BD en pgAdmin

- Database - Create - DataBase con el nombre de que pusieron en el .env

### Cargar las tablas

//abrir la terminal interactiva
- poetry run flask --app main shell

// escribir esos comandos 
- from src.core.database import reset_db
- reset_db()
- exit()

---------------------------------------------------
### En CADA controller, agregar: 

# import del decorador que valida si el usuario que esta logueado tiene los permisos 
from src.web.handlers.permisos import permission_required

# justo abajo del endpoint, declarar la siguiente linea, con el tipo de permiso que se requiere
@permission_required('tipo_de_permiso') 

# ver ejemplo en userController.py

---------------------------------------------------
### para arrancar el proyecto
## activar el entorno virtual
.\.venv\Scripts\Activate
## ejecutar la linea desde el directorio admin
flask --app main run        (o)        python main.py

Ambas formas cargan `admin/.env` desde `main.py`, aunque se ejecuten desde otra carpeta.
----------------------------------------------------
### MANEJO DE ALERTAS GLOBALES
- En el servicio, lanzar el: "raise ValueError("mensaje de error en especifico")"

- En el controlador lanzar: "flash(str(e), "warning") o flash(str(e), "danger") flash(str(e), "error")"
   - str(e) captura el error que mando el servicio

- Pueden modificar el estilo de alertas en el base.html (abajo), y en style.css

- SEGUIDO DEL Flash, redirigir el template

- Ver ejemplo en userController.py
--------------------------------------------------------
### MODO MANTENIMIENTO
- Para activar el modo mantenimiento:
   - MAINTENACE_MODE = True en config.py
----------------------------------------------------
# Aclaraciones
- El TipoMenu no tiene CRUD porque es un tipo de dato Enum

# Comandos a correr antes de levantar el Backend:
- Hacer el reset_db() y correr el script
- Correr instalar de nuevo el requirements.txt
- agregar en el archivo .env las variables: SECRET_KEY(con el valor del token), ACCESS_TOKEN_SECRET (con el valor del token), CORS_ORIGIN (con el link al localhost donde levanta el frontend). (cada uno con sus valores)