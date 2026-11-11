import csv
import io
from flask import Response

def responder_csv(filas, encabezados, nombre_archivo="exportacion.csv"):
    """Genera un Response de Flask con formato CSV, codificación UTF-8 y soporte BOM para Excel."""
    output = io.StringIO()
    writer = csv.writer(output, delimiter=',', quoting=csv.QUOTE_MINIMAL)
    
    # Escribir la cabecera de columnas
    writer.writerow(encabezados)
    
    # Escribir cada fila 
    for fila in filas:
        # Extraemos los valores ya sea que vengan como RowMapping, tupla o diccionario
        if hasattr(fila, "_mapping"):
            valores = list(fila._mapping.values())
        elif isinstance(fila, (tuple, list)):
            valores = list(fila)
        else:
            valores = list(dict(fila).values())
            
        writer.writerow(valores)
        
    # Añadimos el BOM (\ufeff) al inicio para que Excel detecte UTF-8 correctamente
    csv_data = '\ufeff' + output.getvalue()
    
    return Response(
        csv_data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"}
    )