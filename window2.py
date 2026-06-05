"""
Ventana informativa de eventos del día.

Muestra los eventos de una fecha específica con un solo botón
"Continuar" para cerrar.  Sin checkboxes ni opciones de borrado.
"""

import tkinter as tk
from utils import centrar_ventana, crear_frame_scrollable


class VentanaInfoEventos:
    """Ventana modal informativa con los eventos de un día."""

    def __init__(self, parent, año, mes, dia, eventos):
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Eventos - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("550x400")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        self.año = año
        self.mes = mes
        self.dia = dia
        self.eventos = eventos

        self._crear_interfaz()
        centrar_ventana(self.ventana, parent)

    def _crear_interfaz(self):
        frame = tk.Frame(self.ventana, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text=f"Eventos del {self.dia:02d}/{self.mes:02d}/{self.año}",
            font=("Arial", 14, "bold"),
        ).pack(pady=(0, 5))

        if not self.eventos:
            tk.Label(
                frame,
                text="No hay eventos este día.",
                font=("Arial", 11),
                fg="gray",
            ).pack(expand=True)
        else:
            tk.Label(
                frame,
                text="Eventos registrados:",
                font=("Arial", 10),
            ).pack(pady=(0, 10))

            scroll_frame, frame_scroll = crear_frame_scrollable(frame)
            scroll_frame.pack(fill="both", expand=True)

            for evento in self.eventos:
                marco = tk.Frame(frame_scroll, relief="groove", borderwidth=1)
                marco.pack(fill="x", pady=4, padx=5)

                info = tk.Frame(marco)
                info.pack(fill="x", expand=True, padx=8, pady=6)

                hora = (
                    f"{evento.get('hora_inicio', '--:--')} - "
                    f"{evento.get('hora_fin', '--:--')}"
                )
                tk.Label(
                    info,
                    text=f"{evento.get('evento', '?')}  ({hora})",
                    font=("Arial", 10, "bold"),
                    anchor="w",
                ).pack(fill="x")

                if evento.get("doctor"):
                    tk.Label(
                        info,
                        text=f"Doctor: {evento['doctor']}",
                        font=("Arial", 9), anchor="w",
                    ).pack(fill="x")

                if "enfermeras" in evento and evento["enfermeras"]:
                    tk.Label(
                        info,
                        text=f"Enfermeras: {', '.join(evento['enfermeras'])}",
                        font=("Arial", 9), anchor="w",
                    ).pack(fill="x")
                elif evento.get("enfermera"):
                    tk.Label(
                        info,
                        text=f"Enfermera: {evento['enfermera']}",
                        font=("Arial", 9), anchor="w",
                    ).pack(fill="x")

                if "recursos" in evento and evento["recursos"]:
                    tk.Label(
                        info,
                        text=f"Recursos: {', '.join(evento['recursos'])}",
                        font=("Arial", 9), anchor="w",
                    ).pack(fill="x")
                elif evento.get("recurso"):
                    tk.Label(
                        info,
                        text=f"Recurso: {evento['recurso']}",
                        font=("Arial", 9), anchor="w",
                    ).pack(fill="x")

        frame_btn = tk.Frame(frame)
        frame_btn.pack(fill="x", pady=(15, 0))

        tk.Button(
            frame_btn, text="Continuar",
            command=self.ventana.destroy,
            bg="#4CAF50", fg="white",
            font=("Arial", 11, "bold"),
            width=15,
        ).pack()
