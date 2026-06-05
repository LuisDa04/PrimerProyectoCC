"""
Ventana de agenda de recurso.

Muestra el calendario completo de un doctor, enfermera o recurso
hospitalario, listando todos los eventos en los que participa
ordenados por fecha y hora.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from utils import centrar_ventana, crear_frame_scrollable


class VentanaAgendaRecurso:
    """
    Ventana modal que lista los eventos de un recurso específico.
    El usuario selecciona el tipo de recurso (doctor/enfermera/recurso)
    y luego el nombre, y la ventana muestra su agenda completa.
    """

    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db_manager = db_manager

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Agenda del Recurso")
        self.ventana.geometry("700x500")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        self._crear_interfaz()
        centrar_ventana(self.ventana, parent)

    def _crear_interfaz(self):
        # Selector de tipo de recurso
        frame_sel = tk.Frame(self.ventana, padx=15, pady=15)
        frame_sel.pack(fill="x")

        tk.Label(frame_sel, text="Tipo:", font=("Arial", 10, "bold")).pack(
            side="left", padx=5
        )
        self.combo_tipo = ttk.Combobox(
            frame_sel,
            values=["doctor", "enfermera", "recurso"],
            state="readonly",
            width=15,
            font=("Arial", 10),
        )
        self.combo_tipo.set("doctor")
        self.combo_tipo.pack(side="left", padx=5)
        self.combo_tipo.bind("<<ComboboxSelected>>", self._actualizar_lista_nombres)

        tk.Label(frame_sel, text="Nombre:", font=("Arial", 10, "bold")).pack(
            side="left", padx=15
        )
        self.combo_nombre = ttk.Combobox(
            frame_sel, state="readonly", width=25, font=("Arial", 10)
        )
        self.combo_nombre.pack(side="left", padx=5)

        btn_ver = tk.Button(
            frame_sel,
            text="Ver Agenda",
            command=self._cargar_agenda,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10),
        )
        btn_ver.pack(side="left", padx=15)

        self._actualizar_lista_nombres()

        # Marco para la lista de eventos
        frame_lista = tk.Frame(self.ventana, padx=15, pady=5)
        frame_lista.pack(fill="both", expand=True)

        frame_scroll_frame, self.frame_scroll = crear_frame_scrollable(frame_lista)
        frame_scroll_frame.pack(fill="both", expand=True)

        # Botón cerrar
        frame_btn = tk.Frame(self.ventana, pady=10)
        frame_btn.pack(fill="x")
        tk.Button(
            frame_btn,
            text="Cerrar",
            command=self.ventana.destroy,
            bg="#f44336",
            fg="white",
            font=("Arial", 10),
            width=10,
        ).pack()

    def _actualizar_lista_nombres(self, event=None):
        """Recarga el combobox de nombres según el tipo seleccionado."""
        tipo = self.combo_tipo.get()
        recursos = self.db_manager.listar_todos_recursos()
        nombres = [r["nombre"] for r in recursos if r["tipo"] == tipo]
        self.combo_nombre.config(values=nombres)
        if nombres:
            self.combo_nombre.set(nombres[0])

    def _cargar_agenda(self):
        """Busca y muestra los eventos del recurso seleccionado."""
        nombre = self.combo_nombre.get()
        tipo = self.combo_tipo.get()
        if not nombre:
            messagebox.showwarning("Advertencia", "Seleccione un recurso.")
            return

        eventos = self.db_manager.obtener_agenda_recurso(nombre, tipo)

        # Limpiar frame anterior
        for w in self.frame_scroll.winfo_children():
            w.destroy()

        if not eventos:
            tk.Label(
                self.frame_scroll,
                text="No hay eventos registrados para este recurso.",
                font=("Arial", 11),
                fg="gray",
            ).pack(pady=30)
            return

        # Encabezado
        tk.Label(
            self.frame_scroll,
            text=f"Agenda de {nombre} ({len(eventos)} evento(s))",
            font=("Arial", 12, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        for ev in eventos:
            marco = tk.Frame(
                self.frame_scroll, relief="groove", borderwidth=1, padx=8, pady=5
            )
            marco.pack(fill="x", pady=3)

            linea1 = (
                f"{ev.get('dia', '?'):02d}/{ev.get('mes', '?'):02d}/{ev.get('año', '?')}  "
                f"{ev.get('hora_inicio', '--:--')} - {ev.get('hora_fin', '--:--')}  |  "
                f"{ev.get('evento', '?')}"
            )
            tk.Label(marco, text=linea1, font=("Arial", 10, "bold"), anchor="w").pack(
                fill="x"
            )

            detalles = []
            if ev.get("doctor"):
                detalles.append(f"Doctor: {ev['doctor']}")
            if "enfermeras" in ev:
                detalles.append(f"Enfermeras: {', '.join(ev['enfermeras'])}")
            elif ev.get("enfermera"):
                detalles.append(f"Enfermera: {ev['enfermera']}")
            if "recursos" in ev:
                detalles.append(f"Recursos: {', '.join(ev['recursos'])}")
            elif ev.get("recurso"):
                detalles.append(f"Recurso: {ev['recurso']}")

            if detalles:
                tk.Label(
                    marco, text=" | ".join(detalles), font=("Arial", 9), anchor="w"
                ).pack(fill="x")
