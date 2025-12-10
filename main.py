import flet as ft
import sys
import os

# Solución simple que funciona en Android y PC
if not hasattr(sys, 'frozen'):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.gestion_ingresos import mostrar_ingresos
from modules.categorizador_gastos import mostrar_gastos
from modules.historial_transacciones import mostrar_historial
from modules.movimientos_dashboard import mostrar_dashboard
from database import inicializar_db



def main(page: ft.Page):
    inicializar_db()  # <<< CREA BD UNA SOLA VEZ

    page.title = "Finanzas App"
    page.window_width = 1000
    page.window_height = 700

    transacciones = []  # Ya no se usa, pero no se retira para no romper tu estructura

    contenido = ft.Container(
        expand=True,
        padding=10,
        content=ft.Column(expand=True, scroll="AUTO")
    )

    botones = ft.Row([
        ft.ElevatedButton("Gestión de Ingresos", on_click=lambda e: cargar_modulo(mostrar_ingresos)),
        ft.ElevatedButton("Gestión de Gastos", on_click=lambda e: cargar_modulo(mostrar_gastos)),
        ft.ElevatedButton("Historial de Transacciones", on_click=lambda e: cargar_modulo(mostrar_historial)),
        ft.ElevatedButton("Dashboard", on_click=lambda e: cargar_modulo(mostrar_dashboard)),
    ], alignment="spaceAround")

    page.add(botones, ft.Divider(), contenido)

    def cargar_modulo(modulo):
        contenido.content.controls.clear()
        contenido.content.controls.append(modulo(page))
        page.update()


ft.app(target=main)

