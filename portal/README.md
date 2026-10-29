# Vue 3 + Vite
## La primera vez que se traen los cambios de la Etapa 2
correr: "npm install"  para instalar las dependencias, es decir que se lee el package.json y listo.

## CREAR ARCHIVOS .env
cada uno va a tener que crear los archivos ".env.development" (donde tenga la variable de entorno al localhost donde corre la API de flask)
y ".env.production" (con la variable de entorno apuntando hacia el servidor.)

## Comandos Útiles

```bash

## Levantar el servidor de desarrollo local
npm run dev

# Compilar para producción (servidor de la cátedra)
npm run build

------------------------------------------------------
En cada endpoint agregar el decorador "@token_required" que asegura cada ruta con el JWT


------------------------------------------------------------------
