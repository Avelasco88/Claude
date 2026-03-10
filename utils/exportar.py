"""
Export utilities: Excel (openpyxl) and PDF (reportlab).
"""
from datetime import datetime


# ─────────────── EXCEL ───────────────

def export_excel(data: list, path: str):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reporte Entrenamientos"

    # Title
    ws.merge_cells('A1:J1')
    title_cell = ws['A1']
    title_cell.value = "Reporte de Control de Entrenamientos"
    title_cell.font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
    title_cell.fill = PatternFill('solid', fgColor='1e3a5f')
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 28

    # Subtitle
    ws.merge_cells('A2:J2')
    sub = ws['A2']
    sub.value = f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    sub.font = Font(name='Calibri', size=10, italic=True, color='666666')
    sub.alignment = Alignment(horizontal='center')

    # Headers
    headers = ['Nombre', 'Apellido', 'Departamento', 'Cargo',
               'Entrenamiento', 'Categoría', 'Fecha Realización',
               'Fecha Vencimiento', 'Calificación', 'Estatus']
    header_fill = PatternFill('solid', fgColor='2d5a8e')
    header_font = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
    thin = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC'),
    )

    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin
    ws.row_dimensions[3].height = 20

    # Data rows
    fill_alt = PatternFill('solid', fgColor='F0F4F8')
    fill_white = PatternFill('solid', fgColor='FFFFFF')
    red_font = Font(name='Calibri', size=10, color='C62828')
    green_font = Font(name='Calibri', size=10, color='2E7D32')
    normal_font = Font(name='Calibri', size=10)

    for row_idx, r in enumerate(data, 4):
        fill = fill_alt if row_idx % 2 == 0 else fill_white
        vals = [
            r['nombre'], r['apellido'], r['departamento'], r.get('cargo', ''),
            r['entrenamiento'], r.get('categoria', ''),
            r['fecha_realizacion'], r['fecha_vencimiento'],
            r.get('calificacion', ''), r['estatus']
        ]
        for col_idx, val in enumerate(vals, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.fill = fill
            cell.border = thin
            cell.alignment = Alignment(horizontal='center', vertical='center')
            if col_idx == 10:  # Estatus
                cell.font = red_font if val == 'Vencido' else green_font
            else:
                cell.font = normal_font

    # Column widths
    col_widths = [14, 14, 18, 18, 28, 14, 16, 16, 12, 10]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # Freeze panes
    ws.freeze_panes = 'A4'

    wb.save(path)


# ─────────────── PDF ───────────────

def export_pdf(data: list, path: str, status_filter: str = 'Todos', dept_filter: str = 'Todos'):
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                    Paragraph, Spacer)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                             leftMargin=1.5*cm, rightMargin=1.5*cm,
                             topMargin=1.5*cm, bottomMargin=1.5*cm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=16, textColor=colors.HexColor('#1e3a5f'),
                                  spaceAfter=4)
    sub_style = ParagraphStyle('Sub', parent=styles['Normal'],
                                fontSize=9, textColor=colors.gray, spaceAfter=12)
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8)

    elements = []
    elements.append(Paragraph("Control de Entrenamientos — Reporte", title_style))
    elements.append(Paragraph(
        f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}  |  "
        f"Estatus: {status_filter}  |  Departamento: {dept_filter}  |  "
        f"Total registros: {len(data)}",
        sub_style
    ))

    headers = ['Empleado', 'Depto.', 'Cargo', 'Entrenamiento',
               'Categoría', 'Realizado', 'Vence', 'Calif.', 'Estatus']
    table_data = [headers]

    for r in data:
        full_name = f"{r['nombre']} {r['apellido']}"
        table_data.append([
            full_name, r['departamento'], r.get('cargo', ''),
            r['entrenamiento'], r.get('categoria', ''),
            r['fecha_realizacion'], r['fecha_vencimiento'],
            str(r.get('calificacion', '') or ''),
            r['estatus']
        ])

    col_widths = [3.8*cm, 2.8*cm, 3*cm, 5.5*cm, 2.5*cm, 2.2*cm, 2.2*cm, 1.6*cm, 2*cm]
    table = Table(table_data, colWidths=col_widths, repeatRows=1)

    style = TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a5f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUND', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F4F8')]),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CCCCCC')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ])

    # Color-code Estatus column
    for row_idx, r in enumerate(data, 1):
        if r['estatus'] == 'Vencido':
            style.add('TEXTCOLOR', (8, row_idx), (8, row_idx), colors.HexColor('#C62828'))
            style.add('FONTNAME', (8, row_idx), (8, row_idx), 'Helvetica-Bold')
        else:
            style.add('TEXTCOLOR', (8, row_idx), (8, row_idx), colors.HexColor('#2E7D32'))

    table.setStyle(style)
    elements.append(table)
    elements.append(Spacer(1, 0.5*cm))

    doc.build(elements)
