"""
Componente de calendario interactivo.

Renderiza un calendario mensual usando Tkinter.  Permite navegar
entre meses (2020‑2030), seleccionar días, crear eventos con doble
clic, ver tooltips con resumen de eventos, y usar el botón
"Día Siguiente" que fuerza la gestión de eventos pendientes.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from calendar import monthcalendar, month_name
from datetime import datetime
from datetime import datetime, timedelta


class CalendarioBasico:
    """Calendario mensual interactivo con soporte para eventos."""

    def __init__(
        self,
        root,
        on_double_click_callback=None,
        eventos_iniciales=None,
        on_month_change_callback=None,
    ):
        self.root = root
        self.root.title("Hospital")
        self.root.geometry("800x650")

        self.mes_actual = datetime.now().month
        self.año_actual = datetime.now().year
        self.dia_seleccionado = None
        self.dia_inicio = None
        self.dia_sgte_pos = None
        self.dias_visitados = set()
        self.dia_con_borde = None
        self.label_anterior = None
        self.labels_dias = {}
        self.eventos_dias = eventos_iniciales or {}
        self.on_double_click_callback = on_double_click_callback
        self.on_month_change_callback = on_month_change_callback
        self.on_dia_siguiente_con_eventos_callback = None
        self.on_state_change_callback = None

        # Tooltip flotante (global, se reutiliza)
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.withdraw()
        self.tooltip.overrideredirect(True)
        self.tooltip.attributes("-topmost", True)
        self.tooltip_label = tk.Label(
            self.tooltip,
            bg="lightyellow",
            relief="solid",
            borderwidth=1,
            font=("Arial", 9),
            justify="left",
        )
        self.tooltip_label.pack()

        self._crear_interfaz()
        self.mostrar_calendario(self.mes_actual, self.año_actual)

    # ── Interfaz estática ──────────────────────────────────────────────

    def _crear_interfaz(self):
        """Crea los controles de navegación y el contenedor del calendario."""
        tk.Label(
            self.root,
            text="Hospital Regional",
            font=("Arial", 20, "bold"),
            bg="#1e3a5f",
            fg="white",
        ).pack(fill="x", padx=10, pady=10)

        frame_ctrl = tk.Frame(self.root, bg="#f0f8ff")
        frame_ctrl.pack(fill="x", padx=20, pady=10)

        # Selector de mes
        tk.Label(frame_ctrl, text="Mes:", font=("Arial", 12), bg="#f0f8ff").pack(
            side="left", padx=5
        )
        self.combo_mes = ttk.Combobox(
            frame_ctrl,
            values=[month_name[i] for i in range(1, 13)],
            state="readonly",
            width=15,
            font=("Arial", 10),
        )
        self.combo_mes.pack(side="left", padx=5)
        self.combo_mes.set(month_name[self.mes_actual])
        self.combo_mes.bind("<<ComboboxSelected>>", self._cambiar_mes)

        # Selector de año
        tk.Label(frame_ctrl, text="Año:", font=("Arial", 12), bg="#f0f8ff").pack(
            side="left", padx=20
        )
        self.combo_año = ttk.Combobox(
            frame_ctrl,
            values=list(range(2020, 2031)),
            state="readonly",
            width=10,
            font=("Arial", 10),
        )
        self.combo_año.pack(side="left", padx=5)
        self.combo_año.set(self.año_actual)
        self.combo_año.bind("<<ComboboxSelected>>", self._cambiar_mes)

        # Botón Día Siguiente
        frame_btn = tk.Frame(self.root, bg="#f0f8ff")
        frame_btn.pack(fill="x", padx=20, pady=5)
        tk.Button(
            frame_btn,
            text="Día Siguiente →",
            command=self._dia_siguiente,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            height=2,
        ).pack(side="right", padx=5)

        # Contenedor del calendario
        self.frame_calendario = tk.Frame(self.root, bg="#f0f8ff")
        self.frame_calendario.pack(fill="both", expand=True, padx=20, pady=10)

        # Etiqueta del día seleccionado
        self.label_seleccion = tk.Label(
            self.root,
            text="Día seleccionado: Ninguno",
            font=("Arial", 12, "bold"),
            bg="#f0f8ff",
            fg="#1e3a5f",
        )
        self.label_seleccion.pack(pady=10)

    # ── Renderizado del calendario ─────────────────────────────────────

    def mostrar_calendario(self, mes, año):
        """Dibuja el calendario del *mes/año* en el contenedor."""
        for w in self.frame_calendario.winfo_children():
            w.destroy()
        self.labels_dias = {}

        calendario = monthcalendar(año, mes)

        # Título del mes
        tk.Label(
            self.frame_calendario,
            text=f"{month_name[mes]} {año}",
            font=("Arial", 16, "bold"),
            bg="#4682b4",
            fg="white",
        ).grid(row=0, column=0, columnspan=7, sticky="ew", pady=(0, 10))

        # Cabecera de días de la semana
        dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        for i, d in enumerate(dias_semana):
            tk.Label(
                self.frame_calendario,
                text=d,
                font=("Arial", 10, "bold"),
                bg="#e6f2ff",
                fg="#1e3a5f",
                width=11,
                height=2,
                relief="ridge",
            ).grid(row=1, column=i, padx=0.5, pady=0.5, sticky="nsew")

        for i in range(7):
            self.frame_calendario.grid_columnconfigure(i, weight=1)

        # Frame para los días
        self.frame_dias = tk.Frame(self.frame_calendario, bg="#f0f8ff")
        self.frame_dias.grid(row=2, column=0, columnspan=7, sticky="nsew")
        for i in range(7):
            self.frame_dias.grid_columnconfigure(i, weight=1)

        for sem_num, semana in enumerate(calendario):
            for dia_num, dia in enumerate(semana):
                if dia == 0:
                    label = tk.Label(
                        self.frame_dias,
                        text="",
                        bg="white",
                        width=11,
                        height=4,
                        relief="ridge",
                    )
                else:
                    key = (año, mes, dia)
                    tiene_eventos = (
                        key in self.eventos_dias and self.eventos_dias[key]
                    )
                    bg_color = "#1e3a5f" if tiene_eventos else "white"
                    fg_color = "white" if tiene_eventos else "black"

                    label = tk.Label(
                        self.frame_dias,
                        text=str(dia),
                        font=("Arial", 10, "normal"),
                        bg=bg_color,
                        fg=fg_color,
                        width=11,
                        height=4,
                        relief="ridge",
                        cursor="hand2",
                    )

                    self.labels_dias[(año, mes, dia)] = label
                    label.bind(
                        "<Button-1>",
                        lambda e, m=mes, a=año, d=dia: self.seleccionar_dia(m, a, d),
                    )
                    label.bind(
                        "<Button-3>",
                        lambda e, m=mes, a=año, d=dia: self.seleccionar_dia_inicio(m, a, d),
                    )
                    label.bind(
                        "<Double-Button-1>",
                        lambda e, m=mes, a=año, d=dia: self.doble_click_dia(m, a, d),
                    )
                    label.bind(
                        "<Enter>",
                        lambda e, m=mes, a=año, d=dia: self.mostrar_tooltip(e, a, m, d),
                    )
                    label.bind("<Leave>", self.ocultar_tooltip)

                label.grid(row=sem_num, column=dia_num, padx=0.5, pady=0.5, sticky="nsew")

        if self.dia_inicio:
            ai, mi, di = self.dia_inicio
            if mi == mes and ai == año:
                self.actualizar_color_dia(ai, mi, di)
        for av, mv, dv in list(self.dias_visitados):
            if mv == mes and av == año:
                self.actualizar_color_dia(av, mv, dv)
        if self.dia_sgte_pos:
            a, m, d = self.dia_sgte_pos
            if m == mes and a == año:
                self._aplicar_borde_verde(a, m, d)

    # ── Gestión de eventos en el calendario ────────────────────────────

    def agregar_evento_dia(self, año, mes, dia, datos_evento):
        """Registra un nuevo evento en la estructura en memoria y actualiza
        el color del día."""
        key = (año, mes, dia)
        if key not in self.eventos_dias:
            self.eventos_dias[key] = []
        self.eventos_dias[key].append(datos_evento)
        self.actualizar_color_dia(año, mes, dia)

    def actualizar_color_dia(self, año, mes, dia):
        """Pinta el día según su estado: visitado (púrpura), con eventos (azul) o vacío."""
        key = (año, mes, dia)
        label = self.labels_dias.get(key)
        if label is None:
            return
        es_visitado = (año, mes, dia) in self.dias_visitados
        eventos_key = (año, mes, dia)
        tiene_eventos = eventos_key in self.eventos_dias and self.eventos_dias[eventos_key]

        if es_visitado:
            label.config(bg="#CE93D8", fg="white", font=("Arial", 10, "bold"))
        elif tiene_eventos:
            label.config(bg="#1e3a5f", fg="white", font=("Arial", 10, "bold"))
        else:
            label.config(bg="white", fg="black", font=("Arial", 10, "normal"))

    def _quitar_borde_verde(self):
        if self.dia_con_borde:
            a, m, d = self.dia_con_borde
            label = self.labels_dias.get((a, m, d))
            if label:
                label.config(highlightthickness=0)
            self.dia_con_borde = None

    def _aplicar_borde_verde(self, año, mes, dia):
        self._quitar_borde_verde()
        label = self.labels_dias.get((año, mes, dia))
        if label:
            label.config(highlightbackground="#00b894", highlightcolor="#00b894", highlightthickness=2)
            self.dia_con_borde = (año, mes, dia)

    # ── Tooltip ────────────────────────────────────────────────────────

    def mostrar_tooltip(self, event, año, mes, dia):
        """Muestra un tooltip con el resumen de eventos del día.
        No muestra nada si todos los eventos del día ya transcurrieron."""
        key = (año, mes, dia)
        if key not in self.eventos_dias or not self.eventos_dias[key]:
            self.ocultar_tooltip()
            return

        # Ocultar tooltip si todos los eventos del día ya finalizaron
        ahora = datetime.now()
        todos_terminados = all(
            self._evento_terminado(ev, año, mes, dia, ahora)
            for ev in self.eventos_dias[key]
        )
        if todos_terminados:
            self.ocultar_tooltip()
            return

        texto = f"Eventos para {dia:02d}/{mes:02d}:\n"
        for ev in self.eventos_dias[key][:3]:
            hora = f"{ev.get('hora_inicio', '--:--')}-{ev.get('hora_fin', '--:--')}"
            texto += f"\n• {ev.get('evento', 'Evento')} ({hora})"
            if "doctor" in ev:
                texto += f" - {ev['doctor']}"
        if len(self.eventos_dias[key]) > 3:
            texto += f"\n\n... y {len(self.eventos_dias[key]) - 3} más"

        self.tooltip_label.config(text=texto)
        # Posiciona el tooltip relativo al cursor (no a la esquina de la celda)
        # para evitar que se superponga a la celda actual y genere un ciclo
        # infinito mostrar/ocultar al pasar el mouse por la parte inferior.
        x = event.x_root + 15
        y = event.y_root + 15
        self.tooltip.geometry(f"+{x}+{y}")
        self.tooltip.deiconify()

    def _evento_terminado(self, ev, año, mes, dia, ahora):
        """Verifica si un evento específico ya finalizó comparando
        su fecha+hora de fin con el momento actual."""
        try:
            h_fin = ev.get("hora_fin", "23:59")
            h, m = h_fin.split(":")
            fin = datetime(año, mes, dia, int(h), int(m))
            return fin <= ahora
        except (ValueError, TypeError):
            return False

    def ocultar_tooltip(self, event=None):
        """Esconde el tooltip."""
        self.tooltip.withdraw()

    # ── Selección de día ───────────────────────────────────────────────

    def seleccionar_dia(self, mes, año, dia):
        """Establece el día seleccionado internamente sin pintarlo."""
        if self.dia_seleccionado:
            a_prev, m_prev, d_prev = self.dia_seleccionado
            lbl = self.labels_dias.get((a_prev, m_prev, d_prev))
            if lbl:
                self.actualizar_color_dia(a_prev, m_prev, d_prev)

        self.dia_seleccionado = (año, mes, dia)
        self.label_seleccion.config(
            text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}"
        )

    def seleccionar_dia_inicio(self, mes, año, dia):
        """Marca el día como punto de partida con clic derecho (borde verde).
        Solo se puede marcar una vez; una vez fijado no se puede cambiar."""
        if self.dia_inicio:
            messagebox.showwarning(
                "Inicio ya fijado",
                "El día de inicio ya está marcado. No se puede cambiar."
            )
            return
        self.dia_inicio = (año, mes, dia)
        self.dia_sgte_pos = (año, mes, dia)
        self.actualizar_color_dia(año, mes, dia)
        self._aplicar_borde_verde(año, mes, dia)
        self.label_seleccion.config(
            text=f"Inicio: {dia:02d}/{mes:02d}/{año}  →  Día actual"
        )
        if self.on_state_change_callback:
            self.on_state_change_callback()

    def doble_click_dia(self, mes, año, dia):
        """Callback de doble clic → abre la ventana de creación de evento."""
        self.dia_seleccionado = (año, mes, dia)
        self.label_seleccion.config(
            text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}"
        )
        if self.on_double_click_callback:
            self.on_double_click_callback(año, mes, dia)

    # ── Navegación ─────────────────────────────────────────────────────

    def _cambiar_mes(self, event=None):
        """Cambia la vista al mes/año seleccionado en los combos.
        El renderizado lo hace el callback on_month_change_callback con datos frescos."""
        mes = list(month_name).index(self.combo_mes.get())
        año = int(self.combo_año.get())
        self.mes_actual = mes
        self.año_actual = año
        if self.on_month_change_callback:
            self.on_month_change_callback(mes, año)
        else:
            self.mostrar_calendario(mes, año)
        self.dia_seleccionado = None
        self.label_seleccion.config(text="Día seleccionado: Ninguno")

    def _dia_siguiente(self):
        """Avanza al día siguiente, colorea el día actual como visitado
        y abre gestión de eliminación si hay eventos."""
        if not self.dia_inicio and not self.dia_sgte_pos:
            messagebox.showinfo("Información", "Seleccione un día primero")
            return

        if self.dia_inicio and self.dia_sgte_pos is None:
            self.dia_sgte_pos = self.dia_inicio

        if not self.dia_sgte_pos:
            return

        año, mes, dia = self.dia_sgte_pos
        try:
            fecha_act = datetime(año, mes, dia)
            fecha_sig = fecha_act + timedelta(days=1)
            n_año, n_mes, n_dia = fecha_sig.year, fecha_sig.month, fecha_sig.day

            key = (año, mes, dia)
            if key in self.eventos_dias and self.eventos_dias[key]:
                if self.on_dia_siguiente_con_eventos_callback:
                    self.on_dia_siguiente_con_eventos_callback(
                        año, mes, dia, self.eventos_dias[key]
                    )

            self._quitar_borde_verde()
            self.dias_visitados.add((año, mes, dia))
            self.actualizar_color_dia(año, mes, dia)

            self.dia_sgte_pos = (n_año, n_mes, n_dia)
            self._aplicar_borde_verde(n_año, n_mes, n_dia)
            self.label_seleccion.config(
                text=f"Día actual: {n_dia:02d}/{n_mes:02d}/{n_año}"
            )

            if n_mes == self.mes_actual and n_año == self.año_actual:
                self.actualizar_color_dia(n_año, n_mes, n_dia)
                self._aplicar_borde_verde(n_año, n_mes, n_dia)
            else:
                self.mes_actual = n_mes
                self.año_actual = n_año
                self.combo_mes.set(month_name[n_mes])
                self.combo_año.set(n_año)
                if self.on_month_change_callback:
                    self.on_month_change_callback(n_mes, n_año)
                else:
                    self.mostrar_calendario(n_mes, n_año)
        except ValueError as e:
            messagebox.showerror("Error", f"No se pudo avanzar: {e}")
        if self.on_state_change_callback:
            self.on_state_change_callback()
