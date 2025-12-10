import flet as ft
from components.Finanzas_card import crear_tarjeta_finanza
from openpyxl import Workbook
from database import obtener_transacciones, eliminar_transaccion
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime


def mostrar_historial(page: ft.Page):
    contenido = ft.Container(
        padding=10,
        content=ft.Column(scroll="AUTO", expand=True, spacing=10, controls=[])
    )

    lista_ui = ft.Column()

    def actualizar_lista():
        lista_ui.controls.clear()
        for t in obtener_transacciones():
            card = crear_tarjeta_finanza(
                t["id"], t["tipo"], t["descripcion"], t["monto"], t["fecha"],
                eliminar_callback=eliminar_click
            )
            lista_ui.controls.append(card)
        page.update()

    def eliminar_click(id_):
        eliminar_transaccion(id_)
        actualizar_lista()

    file_picker = ft.FilePicker(
        on_result=lambda e: exportar_excel(e)
    )

    file_picker_pdf = ft.FilePicker(
        on_result=lambda e: generar_pdf(e)
    )

    if file_picker not in page.overlay:
        page.overlay.append(file_picker)

    if file_picker_pdf not in page.overlay:
        page.overlay.append(file_picker_pdf)

    def exportar_excel(e):
        if not e.path:
            return

        ruta = e.path
        if not ruta.endswith(".xlsx"):
            ruta += ".xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Historial"
        ws.append(["Tipo", "Descripción", "Monto", "Fecha"])

        for t in obtener_transacciones():
            ws.append([t["tipo"], t["descripcion"], t["monto"], t["fecha"]])

        wb.save(ruta)

        page.snack_bar = ft.SnackBar(content=ft.Text("Exportado correctamente"))
        page.snack_bar.open = True
        page.update()

    def generar_pdf(e):
        if not e.path:
            return

        ruta = e.path
        if not ruta.endswith(".pdf"):
            ruta += ".pdf"

        try:
            # Obtener transacciones y ordenar por fecha
            transacciones = obtener_transacciones()
            transacciones_ordenadas = sorted(
                transacciones,
                key=lambda x: datetime.strptime(x["fecha"], "%Y-%m-%d"),
                reverse=True
            )

            # Calcular totales
            total_ingresos = sum(t["monto"] for t in transacciones if t["tipo"] == "Ingreso")
            total_gastos = sum(t["monto"] for t in transacciones if t["tipo"] == "Gasto")
            balance = total_ingresos - total_gastos

            # Crear PDF
            doc = SimpleDocTemplate(ruta, pagesize=letter)
            elementos = []
            styles = getSampleStyleSheet()

            # Estilo personalizado para el título
            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#0d47a1'),
                spaceAfter=30,
                alignment=TA_CENTER
            )

            # Título
            titulo = Paragraph("<b>REPORTE DE TRANSACCIONES</b>", titulo_style)
            elementos.append(titulo)
            elementos.append(Spacer(1, 0.3 * inch))

            # Tabla de resumen (cabecera)
            datos_resumen = [
                ['TOTAL INGRESOS', 'TOTAL GASTOS', 'BALANCE'],
                [
                    f'${total_ingresos:,.2f}',
                    f'${total_gastos:,.2f}',
                    f'${balance:,.2f}'
                ]
            ]

            tabla_resumen = Table(datos_resumen, colWidths=[2 * inch, 2 * inch, 2 * inch])
            tabla_resumen.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d47a1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (0, 1), colors.HexColor('#4caf50')),
                ('BACKGROUND', (1, 1), (1, 1), colors.HexColor('#f44336')),
                ('BACKGROUND', (2, 1), (2, 1),
                 colors.HexColor('#42a5f5') if balance >= 0 else colors.HexColor('#42a5f5')),
                ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, 1), 14),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('TOPPADDING', (0, 1), (-1, 1), 12),
                ('BOTTOMPADDING', (0, 1), (-1, 1), 12),
            ]))

            elementos.append(tabla_resumen)
            elementos.append(Spacer(1, 0.5 * inch))

            # Subtítulo para tabla de transacciones
            subtitulo_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Heading2'],
                fontSize=16,
                textColor=colors.HexColor('#0d47a1'),
                spaceAfter=20,
                alignment=TA_CENTER
            )
            subtitulo = Paragraph("<b>DETALLE DE TRANSACCIONES</b>", subtitulo_style)
            elementos.append(subtitulo)

            # Tabla de transacciones
            datos_transacciones = [['Tipo', 'Categoría', 'Descripción', 'Fecha', 'Monto']]

            for t in transacciones_ordenadas:
                fecha_formateada = datetime.strptime(t["fecha"], "%Y-%m-%d").strftime("%d/%m/%Y")

                # Formato del monto con signo según el tipo
                if t["tipo"] == "Ingreso":
                    monto_formateado = f'+${t["monto"]:,.2f}'
                else:  # Gasto
                    monto_formateado = f'-${t["monto"]:,.2f}'

                # Determinar la categoría correcta según el tipo
                if t["tipo"] == "Ingreso":
                    categoria_mostrar = t.get("fuente") or t.get("categoria") or "N/A"
                else:  # Gasto
                    categoria_mostrar = t.get("categoria") or t.get("fuente") or "N/A"

                datos_transacciones.append([
                    t["tipo"],
                    categoria_mostrar,
                    t["descripcion"],
                    fecha_formateada,
                    monto_formateado
                ])

            tabla_transacciones = Table(datos_transacciones,
                                        colWidths=[0.9 * inch, 1.3 * inch, 2 * inch, 1 * inch, 1.1 * inch])

            # Estilo de la tabla
            estilo_tabla = [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d47a1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#90caf9')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.white]),
            ]

            # Colorear filas según tipo
            for idx, t in enumerate(transacciones_ordenadas, start=1):
                if t["tipo"] == "Ingreso":
                    estilo_tabla.append(('TEXTCOLOR', (0, idx), (0, idx), colors.HexColor('#4caf50')))
                    estilo_tabla.append(('FONTNAME', (0, idx), (0, idx), 'Helvetica-Bold'))
                    # Color verde para el monto de ingresos
                    estilo_tabla.append(('TEXTCOLOR', (4, idx), (4, idx), colors.HexColor('#4caf50')))
                else:
                    estilo_tabla.append(('TEXTCOLOR', (0, idx), (0, idx), colors.HexColor('#f44336')))
                    estilo_tabla.append(('FONTNAME', (0, idx), (0, idx), 'Helvetica-Bold'))
                    # Color rojo para el monto de gastos
                    estilo_tabla.append(('TEXTCOLOR', (4, idx), (4, idx), colors.HexColor('#f44336')))

                # Alinear monto a la derecha
                estilo_tabla.append(('ALIGN', (4, idx), (4, idx), 'RIGHT'))
                estilo_tabla.append(('FONTNAME', (4, idx), (4, idx), 'Helvetica-Bold'))

            tabla_transacciones.setStyle(TableStyle(estilo_tabla))
            elementos.append(tabla_transacciones)

            # Pie de página con fecha de generación
            elementos.append(Spacer(1, 0.5 * inch))
            fecha_generacion = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            pie_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=TA_RIGHT
            )
            pie = Paragraph(f"<i>Reporte generado el: {fecha_generacion}</i>", pie_style)
            elementos.append(pie)

            # Construir PDF
            doc.build(elementos)

            page.snack_bar = ft.SnackBar(
                content=ft.Text("✅ Reporte PDF generado correctamente"),
                bgcolor=ft.colors.GREEN_700
            )
            page.snack_bar.open = True
            page.update()

        except Exception as ex:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Error al generar PDF: {str(ex)}"),
                bgcolor=ft.Colors.RED_700
            )
            page.snack_bar.open = True
            page.update()

    export_btn = ft.ElevatedButton(
        "Exportar a Excel",
        on_click=lambda e: file_picker.save_file(allowed_extensions=[".xlsx"])
    )

    pdf_btn = ft.ElevatedButton(
        "Generar Reporte PDF",
        on_click=lambda e: file_picker_pdf.save_file(allowed_extensions=[".pdf"]),
        icon=ft.Icons.PICTURE_AS_PDF,
        bgcolor=ft.Colors.RED_700,
        color=ft.Colors.WHITE
    )

    botones_row = ft.Row(
        controls=[export_btn, pdf_btn],
        spacing=10
    )

    contenido.content.controls.extend([
        botones_row,
        ft.Divider(),
        lista_ui
    ])

    actualizar_lista()
    return contenido