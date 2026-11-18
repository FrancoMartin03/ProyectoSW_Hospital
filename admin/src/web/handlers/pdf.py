import io
from datetime import datetime
from flask import Response
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, String, Circle, Path, Line
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie


# Paleta de colores corporativa
COLOR_OSCURO = colors.HexColor("#0D3330")       # --bg-secondary (dark)
COLOR_AZUL_OSC = colors.HexColor("#0F4C5C")     # Azul petróleo oscuro
COLOR_PRIMARIO = colors.HexColor("#126981")     # --accent (light)
COLOR_VERDE = colors.HexColor("#10896B")        # Verde esmeralda
COLOR_ACENTO = colors.HexColor("#3BF4C7")       # --accent (dark)
COLOR_FONDO_PAG = colors.HexColor("#F4F8F9")    # Fondo suave de página
COLOR_SUAVE = colors.HexColor("#CBE6EC")        # --accent-soft (light)
COLOR_ZEBRA = colors.HexColor("#E7EDF0")        # --bg-card (light)
COLOR_BORDE = colors.HexColor("#CBD5E1")        # Borde sutil
COLOR_TEXTO = colors.HexColor("#14262C")        # --text-main (light)
COLOR_MUTED = colors.HexColor("#4A5458")        # --text-muted (light)


def _extraer_valores(fila):
    """Extrae los valores de una fila de SQLAlchemy, tupla o dict de forma segura."""
    if hasattr(fila, "_mapping"):
        return list(fila._mapping.values())
    elif isinstance(fila, (tuple, list)):
        return list(fila)
    return list(dict(fila).values())


def _dibujar_fondo_y_pie(canvas, doc):
    """Dibuja el fondo suave, las ondas decorativas superior/inferior y el pie de página."""
    canvas.saveState()
    w, h = landscape(letter)

    # Fondo general muy suave
    canvas.setFillColor(COLOR_FONDO_PAG)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)

    # Onda decorativa superior derecha
    p_sup = canvas.beginPath()
    p_sup.moveTo(w - 260, h)
    p_sup.curveTo(w - 190, h - 25, w - 130, h - 65, w, h - 45)
    p_sup.lineTo(w, h)
    p_sup.close()
    canvas.setFillColor(COLOR_SUAVE)
    canvas.drawPath(p_sup, fill=1, stroke=0)

    p_sup2 = canvas.beginPath()
    p_sup2.moveTo(w - 180, h)
    p_sup2.curveTo(w - 120, h - 35, w - 60, h - 50, w, h - 20)
    p_sup2.lineTo(w, h)
    p_sup2.close()
    canvas.setFillColor(COLOR_VERDE)
    canvas.drawPath(p_sup2, fill=1, stroke=0)

    # Onda decorativa inferior derecha
    p_inf = canvas.beginPath()
    p_inf.moveTo(w - 160, 0)
    p_inf.curveTo(w - 100, 35, w - 50, 15, w, 45)
    p_inf.lineTo(w, 0)
    p_inf.close()
    canvas.setFillColor(COLOR_OSCURO)
    canvas.drawPath(p_inf, fill=1, stroke=0)

    # Pie de página con ícono de pulso
    canvas.setStrokeColor(COLOR_VERDE)
    canvas.setLineWidth(1.2)
    pulso = canvas.beginPath()
    pulso.moveTo(30, 22)
    pulso.lineTo(40, 22)
    pulso.lineTo(44, 28)
    pulso.lineTo(48, 16)
    pulso.lineTo(52, 25)
    pulso.lineTo(56, 22)
    pulso.lineTo(66, 22)
    canvas.drawPath(pulso, fill=0, stroke=1)

    canvas.setFont("Helvetica-Oblique", 8)
    canvas.setFillColor(COLOR_MUTED)
    canvas.drawString(72, 19, "Servicio de Alimentacion")
    canvas.drawRightString(w - 180, 19, f"Página {doc.page}")

    canvas.restoreState()


def _crear_logo_vectorial():
    """Dibuja el isotipo médico/institucional redondeado."""
    d = Drawing(46, 46)
    d.add(Rect(0, 0, 46, 46, rx=10, ry=10, fillColor=COLOR_OSCURO, strokeColor=COLOR_PRIMARIO, strokeWidth=1.5))
    # Cruz institucional
    d.add(Rect(19, 10, 8, 26, rx=2, ry=2, fillColor=COLOR_ACENTO, strokeWidth=0))
    d.add(Rect(10, 19, 26, 8, rx=2, ry=2, fillColor=COLOR_ACENTO, strokeWidth=0))
    # Línea de pulso blanca sobre la cruz
    pulso = Path(strokeColor=colors.white, strokeWidth=1.5, fillColor=None)
    pulso.moveTo(12, 23)
    pulso.lineTo(18, 23)
    pulso.lineTo(21, 29)
    pulso.lineTo(25, 17)
    pulso.lineTo(28, 23)
    pulso.lineTo(34, 23)
    d.add(pulso)
    return d


def _crear_tarjeta_kpi(titulo_kpi, valor, color_borde, ancho=172):
    """Genera una tarjeta KPI con borde izquierdo de color, círculo con ícono y valor."""
    d = Drawing(ancho, 54)
    # Fondo tarjeta
    d.add(Rect(0, 0, ancho, 54, rx=6, ry=6, fillColor=colors.white, strokeColor=COLOR_BORDE, strokeWidth=0.6))
    # Borde izquierdo de color
    d.add(Rect(0, 0, 4, 54, rx=2, ry=2, fillColor=color_borde, strokeWidth=0))
    # Círculo de ícono
    d.add(Circle(26, 27, 14, fillColor=COLOR_ZEBRA, strokeColor=color_borde, strokeWidth=0.8))
    d.add(Circle(26, 27, 6, fillColor=color_borde, strokeWidth=0))
    # Textos
    d.add(String(48, 34, str(titulo_kpi)[:22], fontName="Helvetica", fontSize=8, fillColor=COLOR_MUTED))
    val_str = f"{int(valor):,}".replace(",", ".") if isinstance(valor, (int, float)) else str(valor)
    d.add(String(48, 14, val_str, fontName="Helvetica-Bold", fontSize=16, fillColor=COLOR_OSCURO))
    return d


def _crear_panel_barras(totales_columnas, encabezados_num, ancho=430, alto=185):
    """Panel izquierdo con cabecera oscura y gráfico de barras verticales."""
    d = Drawing(ancho, alto)
    # Contenedor blanco
    d.add(Rect(0, 0, ancho, alto, rx=6, ry=6, fillColor=colors.white, strokeColor=COLOR_BORDE, strokeWidth=0.75))
    # Cabecera oscura
    d.add(Rect(0, alto - 26, ancho, 26, rx=6, ry=6, fillColor=COLOR_OSCURO, strokeWidth=0))
    d.add(Rect(0, alto - 26, ancho, 10, fillColor=COLOR_OSCURO, strokeWidth=0))
    d.add(String(12, alto - 17, "Distribución Comparativa por Grupo", fontName="Helvetica-Bold", fontSize=9.5, fillColor=colors.white))

    if not totales_columnas:
        d.add(String(ancho / 2 - 40, alto / 2, "Sin datos numéricos", fontName="Helvetica", fontSize=9, fillColor=COLOR_MUTED))
        return d

    bc = VerticalBarChart()
    bc.x = 40
    bc.y = 28
    bc.height = alto - 72
    bc.width = ancho - 60
    bc.data = [totales_columnas]
    bc.strokeColor = colors.white
    bc.valueAxis.valueMin = 0
    bc.valueAxis.labels.fontName = "Helvetica"
    bc.valueAxis.labels.fontSize = 7.5
    bc.valueAxis.labels.fillColor = COLOR_MUTED
    bc.valueAxis.strokeColor = COLOR_BORDE
    bc.valueAxis.visibleGrid = True
    bc.valueAxis.gridStrokeColor = COLOR_ZEBRA

    bc.categoryAxis.categoryNames = [str(h)[:18] for h in encabezados_num]
    bc.categoryAxis.labels.fontName = "Helvetica"
    bc.categoryAxis.labels.fontSize = 7.5
    bc.categoryAxis.labels.fillColor = COLOR_TEXTO
    bc.categoryAxis.strokeColor = COLOR_BORDE

    bc.barWidth = 28
    bc.groupSpacing = 18

    paleta = [COLOR_AZUL_OSC, COLOR_PRIMARIO, COLOR_VERDE, COLOR_OSCURO]
    for idx in range(len(totales_columnas)):
        bc.bars[(0, idx)].fillColor = paleta[idx % len(paleta)]
        bc.bars[(0, idx)].strokeWidth = 0

    bc.barLabelFormat = "%d"
    bc.barLabels.nudge = 6
    bc.barLabels.fontName = "Helvetica-Bold"
    bc.barLabels.fontSize = 8
    bc.barLabels.fillColor = COLOR_OSCURO

    d.add(bc)
    return d


def _crear_panel_dona(totales_columnas, encabezados_num, ancho=285, alto=185):
    """Panel derecho con cabecera oscura, gráfico de dona y leyenda con porcentajes."""
    d = Drawing(ancho, alto)
    d.add(Rect(0, 0, ancho, alto, rx=6, ry=6, fillColor=colors.white, strokeColor=COLOR_BORDE, strokeWidth=0.75))
    d.add(Rect(0, alto - 26, ancho, 26, rx=6, ry=6, fillColor=COLOR_OSCURO, strokeWidth=0))
    d.add(Rect(0, alto - 26, ancho, 10, fillColor=COLOR_OSCURO, strokeWidth=0))
    d.add(String(12, alto - 17, "Resumen General", fontName="Helvetica-Bold", fontSize=9.5, fillColor=colors.white))

    # Excluimos la última columna si es un "Total" general para no duplicar el 100%
    if len(totales_columnas) > 1:
        datos_dona = totales_columnas[:-1]
        labels_dona = encabezados_num[:-1]
    else:
        datos_dona = totales_columnas
        labels_dona = encabezados_num

    suma_total = sum(datos_dona)
    if suma_total <= 0:
        d.add(String(ancho / 2 - 35, alto / 2, "Sin valores", fontName="Helvetica", fontSize=9, fillColor=COLOR_MUTED))
        return d

    pie = Pie()
    pie.x = 22
    pie.y = 32
    pie.width = 96
    pie.height = 96
    pie.data = datos_dona
    pie.sideLabels = False
    pie.slices.strokeColor = colors.white
    pie.slices.strokeWidth = 1.5

    paleta = [COLOR_AZUL_OSC, COLOR_PRIMARIO, COLOR_VERDE, COLOR_ACENTO]
    for i in range(len(datos_dona)):
        pie.slices[i].fillColor = paleta[i % len(paleta)]

    d.add(pie)

    # Agujero blanco central para convertirlo en dona
    cx = pie.x + pie.width / 2
    cy = pie.y + pie.height / 2
    d.add(Circle(cx, cy, 26, fillColor=colors.white, strokeWidth=0))
    d.add(String(cx, cy + 2, f"{int(suma_total):,}".replace(",", "."), fontName="Helvetica-Bold", fontSize=13, fillColor=COLOR_OSCURO, textAnchor="middle"))
    d.add(String(cx, cy - 10, "Total", fontName="Helvetica", fontSize=7.5, fillColor=COLOR_MUTED, textAnchor="middle"))

    # Leyenda lateral derecha con porcentajes
    y_leyenda = 122
    for i, (lbl, val) in enumerate(zip(labels_dona, datos_dona)):
        pct = (val / suma_total) * 100 if suma_total > 0 else 0
        d.add(Circle(138, y_leyenda + 3, 3.5, fillColor=paleta[i % len(paleta)], strokeWidth=0))
        d.add(String(146, y_leyenda, str(lbl)[:20], fontName="Helvetica", fontSize=7.5, fillColor=COLOR_MUTED))
        d.add(String(146, y_leyenda - 10, f"{int(val):,} ({pct:.1f}%)".replace(",", "."), fontName="Helvetica-Bold", fontSize=8, fillColor=COLOR_OSCURO))
        y_leyenda -= 28

    return d


def responder_pdf(filas, encabezados, nombre_archivo="exportacion.pdf", titulo="Reporte de Resúmenes", secciones_extra=None):
    """Genera un Response de Flask con diseño ejecutivo tipo Dashboard en PDF."""
    buffer = io.BytesIO()
    ancho_util = landscape(letter)[0] - 60  # 792 - 60 = 732 pt

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        title=titulo,
        author="Sistema de Reportes",
        rightMargin=30,
        leftMargin=30,
        topMargin=25,
        bottomMargin=40
    )

    elements = []
    styles = getSampleStyleSheet()
    filas_procesadas = [_extraer_valores(f) for f in filas]

    # 1. ENCABEZADO (Logo + Título + Fecha + Registros)
    titulo_style = ParagraphStyle(
        "TitDash", parent=styles["Heading1"],
        fontName="Helvetica-Bold", fontSize=18, textColor=COLOR_OSCURO, spaceAfter=2, leading=20
    )
    sub_style = ParagraphStyle(
        "SubDash", parent=styles["Normal"],
        fontName="Helvetica", fontSize=8.5, textColor=COLOR_MUTED
    )

    logo = _crear_logo_vectorial()
    bloque_titulo = [
        Paragraph(titulo, titulo_style),
        Paragraph(f"Fecha de emisión: {datetime.now().strftime('%d/%m/%Y %H:%M')}   |   Registros: {len(filas_procesadas)}", sub_style)
    ]

    header_tbl = Table([[logo, bloque_titulo]], colWidths=[58, ancho_util - 58])
    header_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(header_tbl)
    elements.append(Spacer(1, 8))

    # Calculamos totales dinámicos de las columnas numéricas (desde columna 1 en adelante)
    encabezados_num = encabezados[1:] if len(encabezados) > 1 else []
    totales_columnas = []
    for col_idx in range(1, len(encabezados)):
        suma = sum(
            float(f[col_idx]) for f in filas_procesadas
            if col_idx < len(f) and isinstance(f[col_idx], (int, float))
        )
        totales_columnas.append(suma)

    # 2. FILA DE TARJETAS KPI
    if encabezados_num:
        num_kpis = min(len(encabezados_num), 4)
        ancho_kpi = (ancho_util - (num_kpis - 1) * 10) / num_kpis
        colores_kpi = [COLOR_VERDE, COLOR_PRIMARIO, COLOR_ACENTO, COLOR_AZUL_OSC]

        tarjetas = [
            _crear_tarjeta_kpi(encabezados_num[i], totales_columnas[i], colores_kpi[i % len(colores_kpi)], ancho=ancho_kpi)
            for i in range(num_kpis)
        ]
        kpi_row = Table([tarjetas], colWidths=[ancho_kpi + 8] * num_kpis)
        kpi_row.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        elements.append(kpi_row)
        elements.append(Spacer(1, 12))

    # 3. PANELES GRÁFICOS LADO A LADO (Barras + Dona)
    if encabezados_num:
        panel_izq = _crear_panel_barras(totales_columnas[:4], encabezados_num[:4], ancho=430, alto=185)
        panel_der = _crear_panel_dona(totales_columnas[:4], encabezados_num[:4], ancho=290, alto=185)

        graficos_tbl = Table([[panel_izq, panel_der]], colWidths=[442, 290])
        graficos_tbl.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(graficos_tbl)
        elements.append(Spacer(1, 12))

    # 4. TABLA DETALLE POR GRUPO
    hdr_banner = ParagraphStyle("BannerTbl", fontName="Helvetica-Bold", fontSize=9.5, textColor=colors.white)
    hdr_col = ParagraphStyle("HdrCol", fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.white, alignment=1)
    hdr_col_izq = ParagraphStyle("HdrColIzq", fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.white, alignment=0)
    cell_izq = ParagraphStyle("CellIzq", fontName="Helvetica", fontSize=8.5, textColor=COLOR_TEXTO, alignment=0)
    cell_cen = ParagraphStyle("CellCen", fontName="Helvetica", fontSize=8.5, textColor=COLOR_TEXTO, alignment=1)
    tot_izq = ParagraphStyle("TotIzq", fontName="Helvetica-Bold", fontSize=8.5, textColor=COLOR_OSCURO, alignment=0)
    tot_cen = ParagraphStyle("TotCen", fontName="Helvetica-Bold", fontSize=8.5, textColor=COLOR_OSCURO, alignment=1)

    num_cols = len(encabezados)
    data = [
        [Paragraph("Detalle por Grupo", hdr_banner)] + [""] * (num_cols - 1),
        [Paragraph(str(h), hdr_col_izq if i == 0 else hdr_col) for i, h in enumerate(encabezados)]
    ]

    for fila in filas_procesadas:
        row_cells = []
        for idx, val in enumerate(fila):
            if hasattr(val, "strftime"):
                val = val.strftime("%Y-%m-%d")
            if isinstance(val, (int, float)) and idx > 0:
                txt = f"{int(val):,}".replace(",", ".") if isinstance(val, int) else f"{val:,.2f}"
                row_cells.append(Paragraph(txt, cell_cen))
            else:
                row_cells.append(Paragraph(str(val if val is not None else "-"), cell_izq))
        data.append(row_cells)

    if filas_procesadas:
        fila_tot = [Paragraph("TOTAL GENERAL", tot_izq)]
        for suma in totales_columnas:
            fila_tot.append(Paragraph(f"{int(suma):,}".replace(",", "."), tot_cen))
        data.append(fila_tot)

    ancho_grupo = 160
    ancho_col = (ancho_util - ancho_grupo) / max(num_cols - 1, 1)
    col_widths = [ancho_grupo] + [ancho_col] * (num_cols - 1)

    table = Table(data, colWidths=col_widths, repeatRows=2)
    t_style = [
        ("SPAN", (0, 0), (-1, 0)),
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_OSCURO),
        ("BACKGROUND", (0, 1), (-1, 1), COLOR_AZUL_OSC),
        ("TOPPADDING", (0, 0), (-1, 1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, 1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 0.75, COLOR_BORDE),
        ("INNERGRID", (0, 1), (-1, -1), 0.4, COLOR_ZEBRA),
    ]

    for i in range(2, len(data) - (1 if filas_procesadas else 0)):
        bg = colors.white if i % 2 == 0 else COLOR_FONDO_PAG
        t_style.append(("BACKGROUND", (0, i), (-1, i), bg))
        t_style.append(("TOPPADDING", (0, i), (-1, i), 5))
        t_style.append(("BOTTOMPADDING", (0, i), (-1, i), 5))

    if filas_procesadas:
        t_style.extend([
            ("BACKGROUND", (0, -1), (-1, -1), COLOR_ZEBRA),
            ("LINEABOVE", (0, -1), (-1, -1), 1, COLOR_BORDE),
            ("TOPPADDING", (0, -1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ])

    table.setStyle(TableStyle(t_style))
    elements.append(table)
    # 5. TABLAS EXTRA (Detalle por Tipo de Comida y Tipo de Menú)
    if secciones_extra:
        for titulo_sec, sec in secciones_extra:
            sec_headers = sec.get("encabezados", [])
            sec_filas = [_extraer_valores(f) for f in sec.get("filas", [])]
            if not sec_headers or not sec_filas:
                continue

            elements.append(Spacer(1, 14))
            s_cols = len(sec_headers)
            s_data = [
                [Paragraph(titulo_sec, hdr_banner)] + [""] * (s_cols - 1),
                [Paragraph(str(h), hdr_col_izq if i == 0 else hdr_col) for i, h in enumerate(sec_headers)]
            ]

            for f_s in sec_filas:
                r_cells = []
                for idx, val in enumerate(f_s):
                    if isinstance(val, (int, float)) and idx > 0:
                        txt = f"{int(val):,}".replace(",", ".") if isinstance(val, int) else f"{val:,.2f}"
                        r_cells.append(Paragraph(txt, cell_cen))
                    else:
                        r_cells.append(Paragraph(str(val if val is not None else "-"), cell_izq))
                s_data.append(r_cells)

            s_tot = [Paragraph("TOTAL", tot_izq)]
            for col_idx in range(1, s_cols):
                suma_s = sum(float(f[col_idx]) for f in sec_filas if col_idx < len(f) and isinstance(f[col_idx], (int, float)))
                s_tot.append(Paragraph(f"{int(suma_s):,}".replace(",", "."), tot_cen))
            s_data.append(s_tot)

            s_ancho_col = (ancho_util - ancho_grupo) / max(s_cols - 1, 1)
            s_widths = [ancho_grupo] + [s_ancho_col] * (s_cols - 1)
            s_table = Table(s_data, colWidths=s_widths, repeatRows=2)

            s_style = [
                ("SPAN", (0, 0), (-1, 0)),
                ("BACKGROUND", (0, 0), (-1, 0), COLOR_OSCURO),
                ("BACKGROUND", (0, 1), (-1, 1), COLOR_AZUL_OSC),
                ("TOPPADDING", (0, 0), (-1, 1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, 1), 6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOX", (0, 0), (-1, -1), 0.75, COLOR_BORDE),
                ("INNERGRID", (0, 1), (-1, -1), 0.4, COLOR_ZEBRA),
                ("BACKGROUND", (0, -1), (-1, -1), COLOR_ZEBRA),
                ("LINEABOVE", (0, -1), (-1, -1), 1, COLOR_BORDE),
                ("TOPPADDING", (0, -1), (-1, -1), 6),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
            ]
            for i in range(2, len(s_data) - 1):
                s_style.append(("BACKGROUND", (0, i), (-1, i), colors.white if i % 2 == 0 else COLOR_FONDO_PAG))
                s_style.append(("TOPPADDING", (0, i), (-1, i), 5))
                s_style.append(("BOTTOMPADDING", (0, i), (-1, i), 5))

            s_table.setStyle(TableStyle(s_style))
            elements.append(s_table)
    doc.build(elements, onFirstPage=_dibujar_fondo_y_pie, onLaterPages=_dibujar_fondo_y_pie)
    buffer.seek(0)

    return Response(
        buffer.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"}
    )