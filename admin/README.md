### Instalación de Dependencias

1. Activa tu entorno virtual
2. Para instalar las librerías necesarias ejecuta:
   pip install -r requirements.txt

---------------------------------------------------
### crear archivo .env con la siguiente estructura

DB_USER=postgres
DB_PASSWORD= TU_CONTRASEÑA_DE_PGADMIN
DB_HOST=localhost
DB_PORT=5432
DB_NAME=proyecto_grupo19
SECRET_KEY=clave_secreta

### si es la primera vez que cargas las tablas
### crear la BD en pgAdmin

- Database - Create - DataBase con el nombre de que pusieron en el .env

### Cargar las tablas

//abrir la terminal interactiva
- poetry run flask --app main shell
//escribir esos comandos 
- from src.core.database import reset_db
- from src.core.users.user import Usuario
- reset_db()
- exit()