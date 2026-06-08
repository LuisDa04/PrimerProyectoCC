"""
Ventana informativa de eventos del día.

Muestra los eventos de una fecha específica con un solo botón
"Continuar" para cerrar.  Sin checkboxes ni opciones de borrado.
"""

import tkinter as tk
from tkinter import messagebox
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


class VentanaEventosPendientes:
    """
    Ventana modal que muestra los eventos NO consumidos (días no visitados
    con el botón "Día Siguiente") y permite eliminar individualmente cada uno.
    """

    def __init__(self, parent, db_manager, dias_visitados, on_refresh_callback=None):
        self.parent = parent
        self.db_manager = db_manager
        self.dias_visitados = dias_visitados
        self.on_refresh_callback = on_refresh_callback

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Eventos Pendientes")
        self.ventana.geometry("720x550")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        self._crear_interfaz()
        centrar_ventana(self.ventana, parent)

    def _crear_interfaz(self):
        """Construye la ventana con la lista de eventos y botón cerrar."""
        tk.Label(
            self.ventana,
            text="Eventos Pendientes (no consumidos)",
            font=("Arial", 14, "bold"),
        ).pack(pady=(15, 5))

        # Área scrollable con los eventos
        frame_scroll_frame, self.frame_scroll = crear_frame_scrollable(
            tk.Frame(self.ventana)
        )
        frame_scroll_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self._cargar_eventos()

        # Botón cerrar
        frame_btn = tk.Frame(self.ventana)
        frame_btn.pack(fill="x", pady=(5, 15))
        tk.Button(
            frame_btn,
            text="Cerrar",
            command=self.ventana.destroy,
            bg="#4CAF50", fg="white",
            font=("Arial", 10, "bold"),
            width=12,
        ).pack()

    def _cargar_eventos(self):
        """Carga y muestra los eventos no consumidos desde la BD."""
        for w in self.frame_scroll.winfo_children():
            w.destroy()

        eventos = self.db_manager.obtener_eventos_no_consumados(self.dias_visitados)

        if not eventos:
            tk.Label(
                self.frame_scroll,
                text="No hay eventos pendientes.",
                font=("Arial", 12),
                fg="gray",
            ).pack(expand=True, pady=50)
            return

        tk.Label(
            self.frame_scroll,
            text=f"Total: {len(eventos)} evento(s) pendiente(s)",
            font=("Arial", 10),
            fg="#666",
        ).pack(anchor="w", pady=(0, 10))

        for ev in eventos:
            self._crear_tarjeta_evento(ev)

    def _crear_tarjeta_evento(self, ev):
        """Crea una tarjeta visual con los datos del evento y botón eliminar."""
        marco = tk.Frame(
            self.frame_scroll, relief="groove", borderwidth=1, padx=10, pady=8
        )
        marco.pack(fill="x", pady=4)

        # Fecha  |  Hora  |  Tipo de evento
        fecha_str = f"{ev['dia']:02d}/{ev['mes']:02d}/{ev['año']}"
        hora_str = (
            f"{ev.get('hora_inicio', '--:--')} - {ev.get('hora_fin', '--:--')}"
        )
        tk.Label(
            marco,
            text=f"{fecha_str}  |  {hora_str}  |  {ev.get('evento', '?')}",
            font=("Arial", 10, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        # Botón eliminar
        tk.Button(
            marco,
            text="Eliminar",
            command=lambda e=ev: self._eliminar_evento(e),
            bg="#f44336", fg="white",
            font=("Arial", 9),
            width=8,
        ).grid(row=0, column=1, padx=(15, 0))

        # Detalles (doctor, enfermeras, recursos)
        detalles = []
        if ev.get("doctor"):
            detalles.append(f"Dr: {ev['doctor']}")
        if "enfermeras" in ev and ev["enfermeras"]:
            detalles.append(f"Enf: {', '.join(ev['enfermeras'])}")
        elif ev.get("enfermera"):
            detalles.append(f"Enf: {ev['enfermera']}")
        if "recursos" in ev and ev["recursos"]:
            detalles.append(f"Rec: {', '.join(ev['recursos'])}")
        elif ev.get("recurso"):
            detalles.append(f"Rec: {ev['recurso']}")

        if detalles:
            tk.Label(
                marco,
                text=" | ".join(detalles),
                font=("Arial", 9),
                fg="#555",
                anchor="w",
            ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(3, 0))

        marco.grid_columnconfigure(0, weight=1)

    def _eliminar_evento(self, ev):
        """Elimina un evento de la BD y actualiza la lista + calendario."""
        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar el evento '{ev.get('evento', '?')}' "
            f"del {ev['dia']:02d}/{ev['mes']:02d}/{ev['año']}?\n\n"
            "Esta acción no se puede deshacer.",
        ):
            return

        if self.db_manager.eliminar_evento_por_id(ev["id"]):
            # Refrescar la lista y el calendario
            self._cargar_eventos()
            if self.on_refresh_callback:
                self.on_refresh_callback()
        else:
            messagebox.showerror("Error", "No se pudo eliminar el evento.")
