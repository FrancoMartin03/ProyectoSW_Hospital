import csv
import io
from flask import Response

def responder_csv(filas, encabezados, nombre_archivo="exportacion.csv"):
    """Genera un Response de Flask streaming con formato CSV y codificación UTF-8."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Escribir encabezados
    writer.writerow(encabezados)
    
    # Escribir cada fila obtenida del servicio
    for fila in filas:
        writer.writerow(list(fila))
        
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"}
    )