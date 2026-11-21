# Vue 3 + Vite
## La primera vez que se traen los cambios de la Etapa 2
correr: "npm install"  para instalar las dependencias, es decir que se lee el package.json y listo.

## CREAR ARCHIVOS .env
cada uno va a tener que crear los archivos ".env.development" (donde tenga la variable de entorno al localhost donde corre la API de flask)
y ".env.production" (con la variable de entorno apuntando hacia el servidor.)

# Para permisos:

En cada endpoint agregar el decorador "@token_required" que asegura cada ruta con el JWT

----------------------------------------------------------------------------------------------
# Para el funcionamiento del login (del lado del frontend)
 Agregar variabel de entorno en los archivos .env:
    - VITE_GOOGLE_CLIENT_ID=aca_iria_el_client_ID_de_Google (pasado por JP al discord en canal importante.)

- Para usar el login con su cuenta de google, se tienen que crear el usuario en la app privada (osea el admin lo tiene que hacer) con las credenciales que tienen en google. 

----------------------------------------------------------------------------------------------
##  Sistema de Temas (Oscuro y claro)
- Usar las clases semánticas `hospital-*`. (definidas en style.css)
- **Fondos:** `bg-hospital-primary` (general) y `bg-hospital-secondary` (tarjetas/modales).
- **Bordes:** `border-hospital-border` para inputs y contenedores.
- **Textos:** `text-hospital-text` (principal) y `text-hospital-muted` (secundario).
- **Acentos:** `text-hospital-accent` o `bg-hospital-accent` para botones e íconos.
- **Ver de ejemplo:** el modulo completo de "personnel" o componentes de la carpeta "layout"

----------------------------------------------------------------------------------------------
## Usuarios de prueba
- Servicio Alimentacion: 
    - Mail: jorge.perez@hospital.com
    - Contraseña: User_123!
- Sector Comedor:
    - Mail: lucia.acuna@hospital.com
    - Contraseña: User_123!
- Jefe de Servicio (Sector Administración):
    - Mail: carlos.gomez@hospital.com
    - Contraseña: User_123!
- Administrador (solo en app privada):
    - Mail: admin@hospital.com
    - Contraseña: admin123

