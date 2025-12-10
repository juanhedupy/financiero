import flet as ft

def crear_tarjeta_finanza(id_, tipo, descripcion, monto, fecha, eliminar_callback):
    color = ft.Colors.GREEN if tipo == "Ingreso" else ft.Colors.RED

    return ft.Container(
        padding=15,
        margin=ft.margin.symmetric(horizontal=8, vertical=6),
        bgcolor=ft.Colors.with_opacity(0.15, color),
        border_radius=10,
        expand=False,
        width=float("inf"),
        content=ft.ResponsiveRow(
            controls=[
                ft.Container(
                    col={"xs": 12, "sm": 8, "md": 9, "lg": 9},
                    content=ft.Column(
                        spacing=5,
                        controls=[
                            ft.Text(
                                tipo,
                                size=16,
                                weight="bold",
                                color=color,
                                no_wrap=False
                            ),
                            ft.Text(
                                descripcion,
                                size=14,
                                no_wrap=False
                            ),
                            ft.Row(
                                spacing=5,
                                controls=[
                                    ft.Icon(ft.Icons.DATE_RANGE, size=14, color=ft.Colors.BLUE),
                                    ft.Text(
                                        fecha,
                                        size=13,
                                        color=ft.Colors.BLUE,
                                        no_wrap=True
                                    ),
                                ]
                            )
                        ]
                    )
                ),
                ft.Container(
                    col={"xs": 12, "sm": 4, "md": 3, "lg": 3},
                    alignment=ft.alignment.center_right,
                    content=ft.Column(
                        horizontal_alignment="end",
                        controls=[
                            ft.Text(
                                f"${monto:,.0f}".replace(",", "."),
                                size=16,
                                weight="bold",
                                color=color,
                                no_wrap=False
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color=ft.Colors.RED,
                                tooltip="Eliminar",
                                on_click=lambda e: eliminar_callback(id_)
                            )
                        ]
                    )
                )
            ]
        )
    )
