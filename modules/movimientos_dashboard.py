import flet as ft
from database import obtener_transacciones


def mostrar_dashboard(page: ft.Page, transacciones: list = None):


    # Si no recibimos transacciones → cargar desde SQLite
    datos = transacciones if transacciones else obtener_transacciones()

    contenido = ft.Column(
        scroll="AUTO",
        expand=True
    )

    # Separar ingresos y gastos
    ingresos = [t for t in datos if t.get("tipo") == "Ingreso"]
    gastos = [t for t in datos if t.get("tipo") == "Gasto"]

    # Calcular totales
    total_ingresos = sum(i.get("monto", 0) for i in ingresos)
    total_gastos = sum(g.get("monto", 0) for g in gastos)
    balance = total_ingresos - total_gastos

    balance_text = ft.Text(
        f"Balance: ${balance:,.2f}",
        size=24,
        weight="bold",
        color=ft.Colors.GREEN if balance >= 0 else ft.Colors.RED
    )

    # ===========  INGRESOS ==============
    fuentes = list(dict.fromkeys(i.get("fuente", "Otra") for i in ingresos))
    valores_fuentes = [
        sum(i.get("monto", 0) for i in ingresos if i.get("fuente", "Otra") == f)
        for f in fuentes
    ]

    colores_fuentes = [
        ft.Colors.BLUE, ft.Colors.GREEN, ft.Colors.ORANGE,
        ft.Colors.PURPLE, ft.Colors.CYAN, ft.Colors.BROWN
    ]

    ingresos_sections = [
        ft.PieChartSection(value=v, color=colores_fuentes[i % len(colores_fuentes)])
        for i, v in enumerate(valores_fuentes)
    ]

    ingresos_labels = ft.Column([
        ft.Row([
            ft.Container(width=20, height=20,
                         bgcolor=colores_fuentes[i % len(colores_fuentes)]),
            ft.Text(f"{f}: ${v:,.2f}")
        ], spacing=10)
        for i, (f, v) in enumerate(zip(fuentes, valores_fuentes))
    ], expand=True)

    ingresos_chart = ft.PieChart(
        sections=ingresos_sections,
        expand=True,
        height=250
    )

    ingresos_row = ft.Row(
        [
            ft.Container(ingresos_chart, expand=True),
            ft.Container(ingresos_labels, expand=True),
        ],
        expand=True,
    )

    # ===========  GASTOS ==============
    categorias = list(dict.fromkeys(g.get("categoria", "Sin categoria") for g in gastos))
    valores_categorias = [
        sum(g.get("monto", 0) for g in gastos if g.get("categoria", "Sin categoria") == c)
        for c in categorias
    ]

    colores_categorias = [
        ft.Colors.RED, ft.Colors.ORANGE, ft.Colors.YELLOW,
        ft.Colors.GREEN, ft.Colors.BLUE, ft.Colors.PURPLE,
        ft.Colors.BROWN
    ]

    gastos_sections = [
        ft.PieChartSection(value=v, color=colores_categorias[i % len(colores_categorias)])
        for i, v in enumerate(valores_categorias)
    ]

    gastos_labels = ft.Column([
        ft.Row([
            ft.Container(width=20, height=20,
                         bgcolor=colores_categorias[i % len(colores_categorias)]),
            ft.Text(f"{c}: ${v:,.2f}")
        ], spacing=10)
        for i, (c, v) in enumerate(zip(categorias, valores_categorias))
    ], expand=True)

    gastos_chart = ft.PieChart(
        sections=gastos_sections,
        expand=True,
        height=250
    )

    gastos_row = ft.Row(
        [
            ft.Container(gastos_chart, expand=True),
            ft.Container(gastos_labels, expand=True),
        ],
        expand=True,
    )

    # ===========  LAYOUT FINAL (igual al tuyo) ==============
    contenido.controls.extend([
        balance_text,
        ft.Divider(height=20),

        ft.Text("Ingresos por Tipo", size=20, weight="bold"),
        ingresos_row,
        ft.Divider(height=20),

        ft.Text("Gastos por Categoría", size=20, weight="bold"),
        gastos_row,
    ])

    return contenido
