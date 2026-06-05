"""
Ventana de eliminación de eventos.

Muestra todos los eventos de un día específico con checkboxes
para selección múltiple.  Permite eliminar en lote con confirmación
previa.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from utils import centrar_ventana, crear_frame_scrollable


class VentanaEliminarEventos:
    """Ventana modal para eliminar uno o varios eventos de un día."""

    def __init__(
        self, parent, año, mes, dia, eventos, db_manager, eliminar_callback=None
    ):
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Eliminar Eventos - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("600x500")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        self.año = año
        self.mes = mes
        self.dia = dia
        self.eventos = eventos
        self.db_manager = db_manager
        self.eliminar_callback = eliminar_callback
        self.vars_checkboxes = []

        self._crear_interfaz()
        centrar_ventana(self.ventana, parent)

    def _crear_interfaz(self):
        """Construye la ventana con la lista de eventos y botones."""
        frame = tk.Frame(self.ventana, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text=f"Eventos para {self.dia:02d}/{self.mes:02d}/{self.año}",
            font=("Arial", 14, "bold"),
        ).pack(pady=(0, 5))

        tk.Label(
            frame,
            text="Seleccione los eventos a eliminar:",
            font=("Arial", 10),
        ).pack(pady=(0, 15))

        scroll_frame, frame_scroll = crear_frame_scrollable(frame)
        scroll_frame.pack(fill="both", expand=True)

        for i, evento in enumerate(self.eventos):
            var = tk.BooleanVar(value=False)
            self.vars_checkboxes.append(var)

            marco = tk.Frame(frame_scroll, relief="groove", borderwidth=1)
            marco.pack(fill="x", pady=4, padx=5)

            tk.Checkbutton(marco, variable=var, font=("Arial", 10, "bold")).pack(
                side="left", padx=5
            )

            info = tk.Frame(marco)
            info.pack(side="left", fill="x", expand=True, padx=5, pady=4)

            # Línea principal: hora + tipo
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

            # Doctor
            if evento.get("doctor"):
                tk.Label(
                    info,
                    text=f"Doctor: {evento['doctor']}",
                    font=("Arial", 9), anchor="w",
                ).pack(fill="x")

            # Enfermeras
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

            # Recursos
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

        # Botones
        frame_btn = tk.Frame(frame)
        frame_btn.pack(fill="x", pady=(15, 0))

        tk.Button(
            frame_btn, text="Seleccionar Todos",
            command=self._seleccionar_todos,
            bg="#2196F3", fg="white",
            font=("Arial", 10), width=15,
        ).pack(side="left", padx=5)

        tk.Button(
            frame_btn, text="Deseleccionar Todos",
            command=self._deseleccionar_todos,
            bg="#FF9800", fg="white",
            font=("Arial", 10), width=15,
        ).pack(side="left", padx=5)

        tk.Frame(frame_btn, width=50).pack(side="left", expand=True)

        tk.Button(
            frame_btn, text="Cancelar",
            command=self.ventana.destroy,
            bg="#f44336", fg="white",
            font=("Arial", 10), width=10,
        ).pack(side="right", padx=5)

        tk.Button(
            frame_btn, text="Eliminar",
            command=self._eliminar_seleccionados,
            bg="#4CAF50", fg="white",
            font=("Arial", 10), width=15,
        ).pack(side="right", padx=5)

    def _seleccionar_todos(self):
        """Marca todos los checkboxes."""
        for var in self.vars_checkboxes:
            var.set(True)

    def _deseleccionar_todos(self):
        """Desmarca todos los checkboxes."""
        for var in self.vars_checkboxes:
            var.set(False)

    def _eliminar_seleccionados(self):
        """Elimina los eventos seleccionados tras confirmación."""
        ids = []
        for i, var in enumerate(self.vars_checkboxes):
            if var.get():
                eid = self.eventos[i].get("id")
                if eid:
                    ids.append(eid)

        if not ids:
            messagebox.showwarning(
                "Advertencia", "No hay eventos seleccionados."
            )
            return

        if not messagebox.askyesno(
            "Confirmar", f"¿Eliminar {len(ids)} evento(s)?"
        ):
            return

        try:
            if self.eliminar_callback:
                self.eliminar_callback(self.año, self.mes, self.dia, ids)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron eliminar: {e}")
        finally:
            self.ventana.destroy()
