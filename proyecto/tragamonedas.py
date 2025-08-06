import flet as ft
import random
import time
import threading

def main(page: ft.Page):
    # Configurar la ventana
    page.title = "Máquina Tragamonedas"
    page.window_resizable = True  # Permitir redimensionar la ventana
    page.window_maximizable = True  # Permitir maximizar la ventana
    page.window_width = 900
    page.window_height = 700
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    # Lista de símbolos disponibles
    simbolos = ["🍒", "🍋", "🍉", "⭐", "🔔"]

    # Tabla de premios
    premios = {
        ("🍒", "🍒", "🍒"): "$100",
        ("🍋", "🍋", "🍋"): "$200",
        ("🍉", "🍉", "🍉"): "$300",
        ("⭐", "⭐", "⭐"): "$500",
        ("🔔", "🔔", "🔔"): "$1000 (JACKPOT GRAN PREMIO)",
        ("🍒", "🍒", None): "$10",
        ("🍋", "🍋", None): "$20",
        ("🍉", "🍉", None): "$30",
        ("⭐", "⭐", None): "$50",
        ("🔔", "🔔", None): "$100",
    }

    # Historial de resultados
    historial = []

    # Función para generar símbolos aleatorios
    def generarSimbolos():
        return [random.choice(simbolos) for _ in range(3)]

    # Función para animar los símbolos con desaceleración
    def animacion():
        for i in range(15):
            slots = generarSimbolos()
            slot_1.value, slot_2.value, slot_3.value = slots
            page.update()
            time.sleep(0.1 + i * 0.02)  # Aumentar el tiempo en cada iteración

    # Función que se ejecuta al presionar "Reintentar"
    def girar_slots(e):
        resultado.value = ""
        threading.Thread(target=resultadoAnimacion).start()

    # Función para manejar el resultado final y actualizar el historial
    def resultadoAnimacion():
        animacion()
        final_simbolos = generarSimbolos()
        slot_1.value, slot_2.value, slot_3.value = final_simbolos
        final_tuple = tuple(final_simbolos)
        
        # Buscar premios para combinaciones de 3 símbolos
        if final_tuple in premios:
            premio = premios[final_tuple]
            resultado.value = f"¡Ganaste! Premio: {premio} 🎉"
            resultado.color = "green"
        else:
            # Buscar premios para combinaciones de 2 símbolos con comodín
            for (simbolo1, simbolo2, comodin), premio in premios.items():
                if simbolo1 == final_simbolos[0] and simbolo2 == final_simbolos[1] and comodin is None:
                    resultado.value = f"¡Ganaste! Premio: {premio} 🎉"
                    resultado.color = "green"
                    break
            else:
                resultado.value = "Sigue intentando... 😅"
                resultado.color = "red"

        # Agregar el resultado al historial
        historial.append(f"Resultado: {final_simbolos} - {'Ganaste' if 'Ganaste' in resultado.value else 'Perdiste'}")
        actualizar_historial()
        page.update()

    # Función para actualizar la lista del historial
    def actualizar_historial():
        historial_container.content = ft.Column([
            ft.Text(item, size=14) for item in historial[-5:]  # Mostrar los últimos 5 resultados
        ])
        page.update()

    # Función para cerrar la aplicación
    def salir(e):
        page.window_close()

    # Contenedores de los símbolos
    slot_1 = ft.Text(value="🍒", size=70, text_align="center")
    slot_2 = ft.Text(value="🍋", size=70, text_align="center")
    slot_3 = ft.Text(value="🍉", size=70, text_align="center")

    slot_box_1 = ft.Container(
        content=slot_1,
        border=ft.border.all(2, "black"),
        padding=15,
        width=120,
        height=120,
        alignment=ft.alignment.center,
    )
    slot_box_2 = ft.Container(
        content=slot_2,
        border=ft.border.all(2, "black"),
        padding=15,
        width=120,
        height=120,
        alignment=ft.alignment.center,
    )
    slot_box_3 = ft.Container(
        content=slot_3,
        border=ft.border.all(2, "black"),
        padding=15,
        width=120,
        height=120,
        alignment=ft.alignment.center,
    )

    # Resultado y botones
    resultado = ft.Text(value="", size=20, color="blue", text_align="center")
    botonReintentar = ft.ElevatedButton("Reintentar", on_click=girar_slots)
    botonSalir = ft.ElevatedButton("Salir", on_click=salir)

    # Contenedor del historial
    historial_container = ft.Container(
        content=ft.Column([]),
        border=ft.border.all(2, "gray"),
        padding=10,
        width=350,
        height=200,
        alignment=ft.alignment.top_left,
    )

    # Tabla de premios
    tabla_premios = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Combinación", size=12)),
            ft.DataColumn(ft.Text("Premio", size=12)),
        ],
        rows=[
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍒 🍒 🍒", size=12)), ft.DataCell(ft.Text("$100", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍋 🍋 🍋", size=12)), ft.DataCell(ft.Text("$200", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍉 🍉 🍉", size=12)), ft.DataCell(ft.Text("$300", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("⭐ ⭐ ⭐", size=12)), ft.DataCell(ft.Text("$500", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🔔 🔔 🔔", size=12)), ft.DataCell(ft.Text("$1000 (JACKPOT GRAN PREMIO)", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍒 🍒 _", size=12)), ft.DataCell(ft.Text("$10", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍋 🍋 _", size=12)), ft.DataCell(ft.Text("$20", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🍉 🍉 _", size=12)), ft.DataCell(ft.Text("$30", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("⭐ ⭐ _", size=12)), ft.DataCell(ft.Text("$50", size=12))
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("🔔 🔔 _", size=12)), ft.DataCell(ft.Text("$100", size=12))
            ]),
        ],
        width=270,
    )

    # Agregar elementos a la página
    page.add(
        ft.Row([
            ft.Column([
                ft.Row(
                    [slot_box_1, slot_box_2, slot_box_3],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                resultado,
                ft.Row(
                    [botonReintentar, botonSalir],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Text("Historial de Resultados", size=18, weight="bold"),
                historial_container,
            ],
            width=400),
            tabla_premios
        ],
        alignment=ft.MainAxisAlignment.CENTER)
    )

ft.app(target=main)
