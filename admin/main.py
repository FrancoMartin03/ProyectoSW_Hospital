"""Punto de entrada de la aplicación: carga el archivo .env y crea la app Flask."""
import os
from pathlib import Path

from dotenv import load_dotenv

# 1. El .env se carga ANTES de importar la app, porque src/web/config.py lee
#    os.environ en el momento en que se importa. La ruta se arma desde este archivo
#    para que funcione aunque el comando se ejecute desde otra carpeta.
#    load_dotenv no pisa variables ya definidas en el sistema (override=False).
load_dotenv(Path(__file__).resolve().parent / ".env")

# 2. Import tardío intencional: tiene que ir después de load_dotenv.
from src.web import create_app  # noqa: E402

# 3. La app se crea a nivel de módulo para poder arrancarla con
#    "flask --app main run", "python main.py" o un servidor WSGI ("main:app").
app = create_app(os.environ.get("APP_ENV", "development"))

if __name__ == "__main__":
    app.run(debug=True)
