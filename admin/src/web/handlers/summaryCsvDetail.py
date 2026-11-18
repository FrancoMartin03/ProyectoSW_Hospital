from src.core.services.summaryService import SummaryService
from src.web.handlers.csv import responder_csv
from src.web.handlers.excel import responder_xlsx
from src.web.handlers.pdf import responder_pdf

def obtener_detalles_comida_y_menu(filters, tipo_resumen="requests"):
    """
    Obtiene los encabezados y filas agrupadas por Tipo de comida y por Tipo de menú
    respetando los filtros aplicados y la pestaña activa.
    """
    metodos_resumen = {
        "requests": (
            SummaryService.get_requests_summary,
            [
                "Tipo de comida",
                "Totales Regulares",
                "Totales Excepciones",
                "Totales Residentes",
                "Total Solicitudes",
            ],
            [
                "Tipo de menú",
                "Totales Regulares",
                "Totales Excepciones",
                "Totales Residentes",
                "Total Solicitudes",
            ],
        ),
        "authorizations": (
            SummaryService.get_authorizations_summary,
            [
                "Tipo de comida",
                "Total Pedidos",
                "Total Autorizados",
                "Diferencia",
                "Autorizados Regulares",
                "Autorizados Excepciones",
                "Autorizados Residentes",
            ],
            [
                "Tipo de menú",
                "Total Pedidos",
                "Total Autorizados",
                "Diferencia",
                "Autorizados Regulares",
                "Autorizados Excepciones",
                "Autorizados Residentes",
            ],
        ),
        "deliveries": (
            SummaryService.get_deliveries_summary,
            [
                "Tipo de comida",
                "Total Autorizados",
                "Total Entregas",
                "Diferencia",
                "Entregas Regulares",
                "Entregas Excepciones",
                "Entregas Residentes",
            ],
            [
                "Tipo de menú",
                "Total Autorizados",
                "Total Entregas",
                "Diferencia",
                "Entregas Regulares",
                "Entregas Excepciones",
                "Entregas Residentes",
            ],
        ),
        "comparison": (
            SummaryService.get_general_comparison_summary,
            [
                "Tipo de comida",
                "Pedidas Regulares",
                "Pedidas Excepciones",
                "Pedidas Residentes",
                "Total Pedidas",
                "Total Autorizadas",
                "Dif. Pedidas - Autorizadas",
                "Total Entregadas",
                "Dif. Autorizadas - Entregadas",
            ],
            [
                "Tipo de menú",
                "Pedidas Regulares",
                "Pedidas Excepciones",
                "Pedidas Residentes",
                "Total Pedidas",
                "Total Autorizadas",
                "Dif. Pedidas - Autorizadas",
                "Total Entregadas",
                "Dif. Autorizadas - Entregadas",
            ],
        ),
    }

    metodo, headers_comida, headers_menu = metodos_resumen.get(
        tipo_resumen, metodos_resumen["requests"]
    )

    filas_comida = metodo(agrupamiento="tipo_comida", filters=filters, formato="csv")
    filas_menu = metodo(agrupamiento="tipo_menu", filters=filters, formato="csv")

    return {
        "comida": {"encabezados": headers_comida, "filas": filas_comida},
        "menu": {"encabezados": headers_menu, "filas": filas_menu},
    }


def _obtener_detalles_comida_y_menu(filters, tipo_resumen="requests"):
    metodos_resumen = {
        "requests": (
            SummaryService.get_requests_summary,
            ["Tipo de comida", "Totales Regulares", "Totales Excepciones", "Totales Residentes", "Total Solicitudes"],
            ["Tipo de menú", "Totales Regulares", "Totales Excepciones", "Totales Residentes", "Total Solicitudes"],
        ),
        "authorizations": (
            SummaryService.get_authorizations_summary,
            ["Tipo de comida", "Total Pedidos", "Total Autorizados", "Diferencia", "Autorizados Regulares", "Autorizados Excepciones", "Autorizados Residentes"],
            ["Tipo de menú", "Total Pedidos", "Total Autorizados", "Diferencia", "Autorizados Regulares", "Autorizados Excepciones", "Autorizados Residentes"],
        ),
        "deliveries": (
            SummaryService.get_deliveries_summary,
            ["Tipo de comida", "Total Autorizados", "Total Entregas", "Diferencia", "Entregas Regulares", "Entregas Excepciones", "Entregas Residentes"],
            ["Tipo de menú", "Total Autorizados", "Total Entregas", "Diferencia", "Entregas Regulares", "Entregas Excepciones", "Entregas Residentes"],
        ),
        "comparison": (
            SummaryService.get_general_comparison_summary,
            [
                "Tipo de comida", "Pedidas Regulares", "Pedidas Excepciones", "Pedidas Residentes",
                "Total Pedidas", "Total Autorizadas", "Dif. Pedidas - Autorizadas",
                "Total Entregadas", "Dif. Autorizadas - Entregadas"
            ],
            [
                "Tipo de menú", "Pedidas Regulares", "Pedidas Excepciones", "Pedidas Residentes",
                "Total Pedidas", "Total Autorizadas", "Dif. Pedidas - Autorizadas",
                "Total Entregadas", "Dif. Autorizadas - Entregadas"
            ],
        ),
    }

    metodo, headers_comida, headers_menu = metodos_resumen.get(tipo_resumen, metodos_resumen["requests"])

    return {
        "comida": {
            "encabezados": headers_comida,
            "filas": metodo(agrupamiento="tipo_comida", filters=filters, formato="csv"),
        },
        "menu": {
            "encabezados": headers_menu,
            "filas": metodo(agrupamiento="tipo_menu", filters=filters, formato="csv"),
        },
    }


def exportar_resumen(formato, result, encabezados, filters, tipo_resumen, nombre_base):
    """Despacha la exportación en CSV, XLSX o PDF incluyendo el desglose por comida y tipo de menú."""
    detalles = _obtener_detalles_comida_y_menu(filters, tipo_resumen=tipo_resumen)

    if formato == "csv":
        filas_csv = list(result)
        filas_csv.extend([[], ["DETALLE DE TOTALES POR TIPO DE COMIDA"], detalles["comida"]["encabezados"], *detalles["comida"]["filas"]])
        filas_csv.extend([[], ["DETALLE DE TOTALES POR TIPO DE MENÚ"], detalles["menu"]["encabezados"], *detalles["menu"]["filas"]])
        return responder_csv(filas_csv, encabezados, f"{nombre_base}.csv")

    secciones_extra = [
        ("Detalle de Totales por Tipo de Comida", detalles["comida"]),
        ("Detalle de Totales por Tipo de Menú", detalles["menu"]),
    ]

    if formato == "xlsx":
        return responder_xlsx(result, encabezados, f"{nombre_base}.xlsx", secciones_extra=secciones_extra)

    return responder_pdf(result, encabezados, f"{nombre_base}.pdf", secciones_extra=secciones_extra)