import flet as ft
from components.Finanzas_card import crear_tarjeta_finanza
from database import guardar_transaccion, obtener_transacciones, eliminar_transaccion


def mostrar_ingresos(page: ft.Page):

    contenido = ft.Container(
        padding=10,
        content=ft.Column(scroll="AUTO", expand=True, spacing=10, controls=[])
    )

    fuente_dropdown = ft.Dropdown(
        label="Fuente",
        width=150,
        options=[
            ft.dropdown.Option("Salario"),
            ft.dropdown.Option("Otros"),
            ft.dropdown.Option("Inversiones"),
            ft.dropdown.Option("Bonos")
        ]
    )

    descripcion = ft.TextField(label="Descripción", width=200)
    monto = ft.TextField(label="Monto", width=120, keyboard_type=ft.KeyboardType.NUMBER)
    fecha = ft.TextField(label="Fecha", width=150, read_only=True)

    date_picker = ft.DatePicker(
        on_change=lambda e: (
            setattr(fecha, "value", date_picker.value.strftime("%Y-%m-%d")),
            page.update()
        )
    )

    if date_picker not in page.overlay:
        page.overlay.append(date_picker)

    fecha_btn = ft.IconButton(
        icon=ft.Icons.DATE_RANGE,
        on_click=lambda e: (setattr(date_picker, "open", True), page.update())
    )

    lista_ui = ft.Column()

    def actualizar_lista():
        lista_ui.controls.clear()
        for t in obtener_transacciones():
            if t["tipo"] == "Ingreso":
                card = crear_tarjeta_finanza(
                    t["id"], t["tipo"], t["descripcion"], t["monto"], t["fecha"],
                    eliminar_callback=eliminar_click
                )
                lista_ui.controls.append(card)
        page.update()

    def eliminar_click(id_):
        eliminar_transaccion(id_)
        actualizar_lista()

    def agregar_click(e):
        if not descripcion.value or not monto.value or not fecha.value or not fuente_dropdown.value:
            page.snack_bar = ft.SnackBar(content=ft.Text("Todos los campos son obligatorios"))
            page.snack_bar.open = True
            page.update()
            return

        guardar_transaccion(
            tipo="Ingreso",
            descripcion=descripcion.value,
            monto=float(monto.value),
            fecha=fecha.value,
            fuente=fuente_dropdown.value,
            categoria=None
        )

        descripcion.value = ""
        monto.value = ""
        fecha.value = ""
        fuente_dropdown.value = None

        actualizar_lista()

    agregar_btn = ft.ElevatedButton("Agregar Ingreso", on_click=agregar_click)

    fila = ft.Row(
        [fuente_dropdown, descripcion, monto, fecha, fecha_btn, agregar_btn],
        spacing=10, wrap=True, run_spacing=10
    )

    contenido.content.controls.extend([fila, lista_ui])
    actualizar_lista()
    return contenido
