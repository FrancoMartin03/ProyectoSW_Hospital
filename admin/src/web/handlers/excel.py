import io
from datetime import datetime
from flask import Response
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def responder_xlsx(filas, encabezados, nombre_archivo="exportacion.xlsx", titulo="Reporte de Resúmenes", secciones_extra=None):
    """Genera un Response de Flask con un archivo XLSX estilizado con la paleta del sistema."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Resumen"

    # Paleta de colores basada en el css
    COLOR_HEADER_BG = "0D3330"      # --bg-secondary (dark)
    COLOR_ACCENT = "3BF4C7"         # --accent (dark)
    COLOR_SUBHEADER_BG = "126981"   # --accent (light)
    COLOR_ZEBRA_BG = "E7EDF0"       # --bg-card (light)
    COLOR_TOTAL_BG = "CBE6EC"       # --accent-soft (light)
    COLOR_BORDER = "B4C3CA"         # --border-color (light)
    COLOR_TEXT_DARK = "14262C"      # --text-main (light)
    COLOR_TEXT_MUTED = "4A5458"     # --text-muted (light)

    borde_suave = Side(border_style="thin", color=COLOR_BORDER)
    borde_celda = Border(left=borde_suave, right=borde_suave, top=borde_suave, bottom=borde_suave)
    borde_total = Border(top=Side(border_style="medium", color=COLOR_HEADER_BG), bottom=Side(border_style="double", color=COLOR_HEADER_BG))

    num_cols = len(encabezados)
    ultima_col_letra = get_column_letter(num_cols)

    # 1. Fila de Título (Fila 1)
    ws.merge_cells(f"A1:{ultima_col_letra}1")
    celda_titulo = ws["A1"]
    celda_titulo.value = titulo.upper()
    celda_titulo.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    celda_titulo.fill = PatternFill(start_color=COLOR_HEADER_BG, end_color=COLOR_HEADER_BG, fill_type="solid")
    celda_titulo.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    # 2. Subtítulo / Fecha de exportación (Fila 2)
    ws.merge_cells(f"A2:{ultima_col_letra}2")
    celda_sub = ws["A2"]
    celda_sub.value = f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    celda_sub.font = Font(name="Calibri", size=9, italic=True, color=COLOR_TEXT_MUTED)
    celda_sub.fill = PatternFill(start_color=COLOR_ZEBRA_BG, end_color=COLOR_ZEBRA_BG, fill_type="solid")
    celda_sub.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 18

    # 3. Encabezados de tabla (Fila 4)
    fila_header = 4
    ws.row_dimensions[fila_header].height = 24
    fill_header = PatternFill(start_color=COLOR_SUBHEADER_BG, end_color=COLOR_SUBHEADER_BG, fill_type="solid")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for col_idx, texto_header in enumerate(encabezados, start=1):
        celda = ws.cell(row=fila_header, column=col_idx, value=texto_header)
        celda.font = font_header
        celda.fill = fill_header
        celda.alignment = Alignment(horizontal="center" if col_idx > 1 else "left", vertical="center", wrap_text=True)
        celda.border = Border(
            left=borde_suave,
            right=borde_suave,
            top=borde_suave,
            bottom=Side(border_style="medium", color=COLOR_ACCENT)
        )

    # 4. Filas de datos (desde Fila 5)
    fila_actual = fila_header + 1
    fill_zebra = PatternFill(start_color=COLOR_ZEBRA_BG, end_color=COLOR_ZEBRA_BG, fill_type="solid")
    fill_blanco = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    font_dato = Font(name="Calibri", size=10, color=COLOR_TEXT_DARK)

    for idx, fila in enumerate(filas):
        if hasattr(fila, "_mapping"):
            valores = list(fila._mapping.values())
        elif isinstance(fila, (tuple, list)):
            valores = list(fila)
        else:
            valores = list(dict(fila).values())

        ws.row_dimensions[fila_actual].height = 20
        es_par = (idx % 2 == 1)

        for col_idx, val in enumerate(valores, start=1):
            # Formatear fechas si vienen como datetime/date desde date_trunc
            if hasattr(val, "strftime"):
                val = val.strftime("%Y-%m-%d")

            celda = ws.cell(row=fila_actual, column=col_idx, value=val)
            celda.font = font_dato
            celda.fill = fill_zebra if es_par else fill_blanco
            celda.border = borde_celda

            if isinstance(val, (int, float)):
                celda.alignment = Alignment(horizontal="right", vertical="center")
                celda.number_format = "#,##0"
            else:
                celda.alignment = Alignment(horizontal="left", vertical="center")

        fila_actual += 1

    # 5. Fila de Totales automática (solo si hay datos)
    if filas:
        ws.row_dimensions[fila_actual].height = 22
        fill_total = PatternFill(start_color=COLOR_TOTAL_BG, end_color=COLOR_TOTAL_BG, fill_type="solid")
        font_total = Font(name="Calibri", size=10, bold=True, color=COLOR_TEXT_DARK)

        celda_lbl = ws.cell(row=fila_actual, column=1, value="TOTAL GENERAL")
        celda_lbl.font = font_total
        celda_lbl.fill = fill_total
        celda_lbl.alignment = Alignment(horizontal="left", vertical="center")
        celda_lbl.border = borde_total

        for col_idx in range(2, num_cols + 1):
            col_letra = get_column_letter(col_idx)
            celda_sum = ws.cell(
                row=fila_actual,
                column=col_idx,
                value=f"=SUM({col_letra}{fila_header + 1}:{col_letra}{fila_actual - 1})"
            )
            celda_sum.font = font_total
            celda_sum.fill = fill_total
            celda_sum.alignment = Alignment(horizontal="right", vertical="center")
            celda_sum.number_format = "#,##0"
            celda_sum.border = borde_total
        # 5b. Secciones extra (Detalle por Tipo de Comida y Tipo de Menú)
    if secciones_extra:
        fila_actual += 2
        for titulo_sec, sec in secciones_extra:
            sec_headers = sec.get("encabezados", [])
            sec_filas = sec.get("filas", [])
            if not sec_headers:
                continue

            sec_last_col = get_column_letter(len(sec_headers))
            ws.merge_cells(f"A{fila_actual}:{sec_last_col}{fila_actual}")
            c_sec = ws.cell(row=fila_actual, column=1, value=titulo_sec.upper())
            c_sec.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            c_sec.fill = PatternFill(start_color=COLOR_HEADER_BG, end_color=COLOR_HEADER_BG, fill_type="solid")
            c_sec.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            ws.row_dimensions[fila_actual].height = 24
            fila_actual += 1

            sec_header_row = fila_actual
            ws.row_dimensions[sec_header_row].height = 22
            for col_idx, texto_h in enumerate(sec_headers, start=1):
                c_h = ws.cell(row=sec_header_row, column=col_idx, value=texto_h)
                c_h.font = font_header
                c_h.fill = fill_header
                c_h.alignment = Alignment(horizontal="center" if col_idx > 1 else "left", vertical="center")
                c_h.border = borde_celda
            fila_actual += 1

            for idx_s, f_s in enumerate(sec_filas):
                vals = list(f_s._mapping.values()) if hasattr(f_s, "_mapping") else list(f_s)
                ws.row_dimensions[fila_actual].height = 20
                for col_idx, val in enumerate(vals, start=1):
                    celda = ws.cell(row=fila_actual, column=col_idx, value=val)
                    celda.font = font_dato
                    celda.fill = fill_zebra if (idx_s % 2 == 1) else fill_blanco
                    celda.border = borde_celda
                    if isinstance(val, (int, float)):
                        celda.alignment = Alignment(horizontal="right", vertical="center")
                        celda.number_format = "#,##0"
                    else:
                        celda.alignment = Alignment(horizontal="left", vertical="center")
                fila_actual += 1

            if sec_filas:
                ws.row_dimensions[fila_actual].height = 22
                fill_total = PatternFill(start_color=COLOR_TOTAL_BG, end_color=COLOR_TOTAL_BG, fill_type="solid")
                font_total = Font(name="Calibri", size=10, bold=True, color=COLOR_TEXT_DARK)
                c_lbl = ws.cell(row=fila_actual, column=1, value="TOTAL")
                c_lbl.font = font_total
                c_lbl.fill = fill_total
                c_lbl.alignment = Alignment(horizontal="left", vertical="center")
                c_lbl.border = borde_total

                for col_idx in range(2, len(sec_headers) + 1):
                    col_letra = get_column_letter(col_idx)
                    c_sum = ws.cell(
                        row=fila_actual,
                        column=col_idx,
                        value=f"=SUM({col_letra}{sec_header_row + 1}:{col_letra}{fila_actual - 1})"
                    )
                    c_sum.font = font_total
                    c_sum.fill = fill_total
                    c_sum.alignment = Alignment(horizontal="right", vertical="center")
                    c_sum.number_format = "#,##0"
                    c_sum.border = borde_total
                fila_actual += 2

    # 6. Autoajuste de ancho de columnas y congelar encabezados
    for col_idx in range(1, num_cols + 1):
        col_letra = get_column_letter(col_idx)
        max_len = len(str(encabezados[col_idx - 1]))
        for row_idx in range(fila_header + 1, fila_actual):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is not None:
                max_len = max(max_len, len(str(val)))
        ws.column_dimensions[col_letra].width = min(max_len + 5, 45)

    ws.freeze_panes = f"A{fila_header + 1}"
    ws.views.sheetView[0].showGridLines = True

    # Guardar en buffer y devolver Response
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"}
    )