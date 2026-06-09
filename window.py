"""
Ventana de creación/detalle de eventos.

Permite al usuario seleccionar tipo de evento, horario, doctor,
enfermeras y recursos.  Valúa restricciones del dominio (co-requisitos
y exclusión mutua) antes de guardar, e incluye el botón "Buscar Hueco"
para sugerir automáticamente el próximo horario disponible.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from utils import centrar_ventana, crear_frame_scrollable
from constraints import validar_restricciones
from database import DURACION_DEFECTO, DURACION_POR_TIPO, HORA_APERTURA, HORA_CIERRE


class VentanaDetalle:
    """Ventana modal para crear un nuevo evento en una fecha dada."""

    def __init__(self, parent, año, mes, dia, db_manager):
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Detalles - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("650x600")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        self.año = año
        self.mes = mes
        self.dia = dia
        self.db_manager = db_manager

        self._construir_interfaz()
        centrar_ventana(self.ventana, parent)

    # ── Construcción de la interfaz ─────────────────────────────────────

    def _construir_interfaz(self):
        frame, self.frame_scroll = crear_frame_scrollable(self.ventana)
        frame.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            self.frame_scroll,
            text=f"Detalles para {self.dia:02d}/{self.mes:02d}/{self.año}",
            font=("Arial", 14, "bold"),
        ).pack(pady=(0, 15))

        # ── Tipo de evento ──────────────────────────────────────────
        self._crear_combo(self.frame_scroll, "Evento:", "label_evento", 0)

        eventos = [
            "Consulta general", "Cirugía programada", "Emergencia",
            "Chequeo rutinario", "Terapia", "Examenes Medicos",
        ]
        self.combo_evento = ttk.Combobox(
            self.frame_scroll, values=eventos, state="readonly", width=40, font=("Arial", 10)
        )
        self.combo_evento.set("Seleccione un evento")
        self.combo_evento.pack(fill="x", pady=(0, 10))
        self.combo_evento.bind("<<ComboboxSelected>>", self._cambiar_evento)

        # ── Horario ─────────────────────────────────────────────────
        self._crear_combo(self.frame_scroll, "Horario:", None, 0)

        frame_horario = tk.Frame(self.frame_scroll)
        frame_horario.pack(fill="x", pady=(0, 10))

        horas = [f"{h:02d}" for h in range(HORA_APERTURA, HORA_CIERRE)]
        minutos = ["00", "30"]

        tk.Label(frame_horario, text="Inicio:", font=("Arial", 10)).pack(
            side="left", padx=(0, 3)
        )
        self.combo_hora_ini = ttk.Combobox(
            frame_horario, values=horas, width=5, state="normal", font=("Arial", 10)
        )
        self.combo_hora_ini.set("08")
        self.combo_hora_ini.pack(side="left")

        tk.Label(frame_horario, text=":", font=("Arial", 10)).pack(side="left")
        self.combo_min_ini = ttk.Combobox(
            frame_horario, values=minutos, width=5, state="normal", font=("Arial", 10)
        )
        self.combo_min_ini.set("00")
        self.combo_min_ini.pack(side="left", padx=(0, 15))

        tk.Label(frame_horario, text="Fin:", font=("Arial", 10)).pack(
            side="left", padx=(0, 3)
        )
        self.combo_hora_fin = ttk.Combobox(
            frame_horario, values=horas, width=5, state="normal", font=("Arial", 10)
        )
        self.combo_hora_fin.set("09")
        self.combo_hora_fin.pack(side="left")

        tk.Label(frame_horario, text=":", font=("Arial", 10)).pack(side="left")
        self.combo_min_fin = ttk.Combobox(
            frame_horario, values=minutos, width=5, state="normal", font=("Arial", 10)
        )
        self.combo_min_fin.set("00")
        self.combo_min_fin.pack(side="left")

        # Vincular cambios de horario (preserva selecciones actuales)
        for c in (self.combo_hora_ini, self.combo_min_ini,
                  self.combo_hora_fin, self.combo_min_fin):
            c.bind("<<ComboboxSelected>>", self._cambiar_horario)

        # ── Botón Buscar Hueco ──────────────────────────────────────
        self.btn_buscar_hueco = tk.Button(
            self.frame_scroll,
            text="🔍 Buscar Hueco Disponible",
            command=self._buscar_hueco,
            bg="#FF9800", fg="white",
            font=("Arial", 10, "bold"),
        )
        self.btn_buscar_hueco.pack(pady=(0, 12))

        # ── Doctor ──────────────────────────────────────────────────
        self._crear_combo(self.frame_scroll, "Doctor:", "label_doctor", 1)
        self.combo_doctor = ttk.Combobox(
            self.frame_scroll, state="readonly", width=40, font=("Arial", 10)
        )
        self.combo_doctor.pack(fill="x", pady=(0, 10))

        # ── Enfermera(s) ────────────────────────────────────────────
        self.frame_enfermeras = tk.Frame(self.frame_scroll)
        self.frame_enfermeras.pack(fill="x", pady=(0, 10))

        self._crear_combo(self.frame_enfermeras, "Enfermera:", "label_enfermeras", 1)
        self.combo_enfermera = ttk.Combobox(
            self.frame_enfermeras, state="readonly", width=40, font=("Arial", 10)
        )
        self.combo_enfermera.pack(fill="x", pady=(0, 3))

        self.frame_segunda_enfermera = tk.Frame(self.frame_enfermeras)
        self.label_segunda_enfermera = tk.Label(
            self.frame_segunda_enfermera, text="Segunda enfermera:",
            font=("Arial", 10, "bold"),
        )
        self.combo_segunda_enfermera = ttk.Combobox(
            self.frame_segunda_enfermera, state="readonly", width=40, font=("Arial", 10)
        )

        # ── Recursos ────────────────────────────────────────────────
        self._crear_combo(self.frame_scroll, "Recursos:", "label_recursos", 1)
        self.combo_recursos = ttk.Combobox(
            self.frame_scroll, state="readonly", width=40, font=("Arial", 10)
        )
        self.combo_recursos.pack(fill="x", pady=(0, 10))

        self.frame_segundo_recurso = tk.Frame(self.frame_scroll)
        self.label_segundo_recurso = tk.Label(
            self.frame_segundo_recurso, text="Segundo recurso:",
            font=("Arial", 10, "bold"),
        )
        self.combo_segundo_recurso = ttk.Combobox(
            self.frame_segundo_recurso, state="readonly", width=40, font=("Arial", 10)
        )

        # ── Botones ─────────────────────────────────────────────────
        frame_botones = tk.Frame(self.frame_scroll)
        frame_botones.pack(fill="x", pady=(15, 0))

        tk.Button(
            frame_botones, text="Guardar",
            command=self._guardar,
            bg="#4CAF50", fg="white",
            font=("Arial", 10), width=10,
        ).pack(side="right", padx=5)

        tk.Button(
            frame_botones, text="Cerrar",
            command=self.ventana.destroy,
            bg="#f44336", fg="white",
            font=("Arial", 10), width=10,
        ).pack(side="right", padx=5)

        # Poblar combos inicialmente (recursos se filtran al seleccionar evento)
        self._actualizar_disponibilidad()
        self.combo_recursos.set("Seleccione un evento primero")
        self.combo_recursos.config(values=[])

    def _crear_combo(self, parent, texto, attr_name, label_type):
        """Crea un Label dentro del parent y lo guarda como self.<attr_name>."""
        lbl = tk.Label(parent, text=texto, font=("Arial", 10, "bold"))
        lbl.pack(anchor="w", pady=(0, 3))
        if attr_name is not None:
            setattr(self, attr_name, lbl)

    # ── Lógica de tipo de evento ───────────────────────────────────────

    def _cambiar_evento(self, event=None):
        """Reconfigura la UI según el tipo de evento seleccionado."""
        evento = self.combo_evento.get()
        self.frame_segunda_enfermera.pack_forget()
        self.frame_segundo_recurso.pack_forget()

        self._actualizar_disponibilidad()

        if evento == "Cirugía programada":
            self._mostrar_frame_enfermeras()
            self.label_enfermeras.config(text="Primera enfermera:")
            self._mostrar_segunda_enfermera()
            self._filtrar_recursos_por_patron("Quirófano", "No hay quirófanos disponibles")

        elif evento == "Emergencia":
            self._mostrar_frame_enfermeras()
            self.label_enfermeras.config(text="Primera enfermera:")
            self._mostrar_segunda_enfermera()
            self._mostrar_segundo_recurso(
                "Ambulancia", "No hay ambulancias disponibles", "ambulancia"
            )
            self._filtrar_recursos_por_patron(
                ["Quirófano", "Sala de emergencias"],
                "No hay recursos disponibles",
            )

        elif evento == "Examenes Medicos":
            self._mostrar_frame_enfermeras()
            self.label_enfermeras.config(text="Enfermera:")
            self._mostrar_segundo_recurso(
                "Equipo", "No hay equipos disponibles", "equipo"
            )
            self._filtrar_recursos_por_patron("Consultorio", "No hay consultorios disponibles")

        elif evento == "Terapia":
            self.frame_enfermeras.pack_forget()
            self._filtrar_recursos_por_patron(
                ["Consultorio", "Sala de emergencias"],
                "No hay recursos disponibles",
            )

        else:
            self._mostrar_frame_enfermeras()
            self.label_enfermeras.config(text="Enfermera:")
            self._filtrar_recursos_por_patron("Consultorio", "No hay consultorios disponibles")

    def _mostrar_frame_enfermeras(self):
        """Asegura que el frame de enfermeras esté visible en el orden correcto."""
        if not self.frame_enfermeras.winfo_ismapped():
            self.frame_enfermeras.pack(
                fill="x", pady=(0, 10), before=self.label_recursos
            )

    def _actualizar_disponibilidad(self, event=None):
        """Refresca las listas de doctores, enfermeras y recursos
        según la fecha y el horario seleccionado."""
        h_ini = f"{self.combo_hora_ini.get()}:{self.combo_min_ini.get()}"
        h_fin = f"{self.combo_hora_fin.get()}:{self.combo_min_fin.get()}"

        doctores = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "doctor", h_ini, h_fin
        )
        enfermeras = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "enfermera", h_ini, h_fin
        )
        recursos = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "recurso", h_ini, h_fin
        )

        self._poblar_combo(self.combo_doctor, doctores, "Seleccione un doctor")
        self._poblar_combo(
            self.combo_enfermera, enfermeras, "Seleccione enfermera"
        )
        self._poblar_combo(
            self.combo_segunda_enfermera, enfermeras, "Seleccione segunda enfermera"
        )
        self._poblar_combo(self.combo_recursos, recursos, "Seleccione recurso")
        self._poblar_combo(
            self.combo_segundo_recurso, recursos, "Seleccione segundo recurso"
        )

    @staticmethod
    def _poblar_combo(combo, valores, placeholder):
        """Llena un Combobox con valores y un placeholder."""
        if valores:
            combo.config(values=valores, state="readonly")
            combo.set(placeholder)
        else:
            combo.config(values=[], state="disabled")
            combo.set("No disponible")

    def _filtrar_recursos_por_patron(self, patrones, msg_no_disponible):
        """Filtra la lista de recursos disponibles por uno o varios patrones."""
        if isinstance(patrones, str):
            patrones = [patrones]
        valores = self.combo_recursos.cget("values")
        if isinstance(valores, str):
            valores = ()
        filtrados = [v for v in valores if any(p in v for p in patrones)]
        if filtrados:
            self.combo_recursos.config(values=filtrados, state="readonly")
            self.combo_recursos.set(f"Seleccione {patrones[0].lower()}")
        else:
            self.combo_recursos.config(values=[msg_no_disponible], state="disabled")
            self.combo_recursos.set(msg_no_disponible)

    def _cambiar_horario(self, event=None):
        """Actualiza disponibilidad al cambiar el horario sin perder las selecciones actuales
        de doctor, enfermeras y recursos."""
        # Guardar selecciones actuales
        doc_sel = self.combo_doctor.get()
        enf_sel = self.combo_enfermera.get()
        enf2_sel = self.combo_segunda_enfermera.get()
        rec_sel = self.combo_recursos.get()
        rec2_sel = self.combo_segundo_recurso.get()

        self._actualizar_disponibilidad()

        # Restaurar selecciones si siguen disponibles
        self._restaurar_seleccion(self.combo_doctor, doc_sel)
        self._restaurar_seleccion(self.combo_enfermera, enf_sel)

        # Re-aplicar filtros según tipo de evento (igual que _cambiar_evento)
        evento = self.combo_evento.get()
        if evento == "Cirugía programada":
            self._mostrar_segunda_enfermera()
            self._filtrar_recursos_por_patron("Quirófano", "No hay quirófanos disponibles")
        elif evento == "Emergencia":
            self._mostrar_segunda_enfermera()
            self._mostrar_segundo_recurso(
                "Ambulancia", "No hay ambulancias disponibles", "ambulancia"
            )
            self._filtrar_recursos_por_patron(
                ["Quirófano", "Sala de emergencias"],
                "No hay recursos disponibles",
            )
        elif evento == "Examenes Medicos":
            self._mostrar_segundo_recurso(
                "Equipo", "No hay equipos disponibles", "equipo"
            )
            self._filtrar_recursos_por_patron("Consultorio", "No hay consultorios disponibles")
        elif evento == "Terapia":
            self._filtrar_recursos_por_patron(
                ["Consultorio", "Sala de emergencias"],
                "No hay recursos disponibles",
            )
        elif evento != "Seleccione un evento":
            self._filtrar_recursos_por_patron("Consultorio", "No hay consultorios disponibles")

        self._restaurar_seleccion(self.combo_segunda_enfermera, enf2_sel)
        self._restaurar_seleccion(self.combo_recursos, rec_sel)
        self._restaurar_seleccion(self.combo_segundo_recurso, rec2_sel)

    @staticmethod
    def _restaurar_seleccion(combo, valor):
        """Restaura la selección previa de un combo si el valor sigue disponible."""
        if not valor or valor in ("No disponible", ""):
            return
        valores = combo.cget("values")
        if isinstance(valores, str):
            return
        if valor in valores:
            combo.set(valor)

    def _mostrar_segunda_enfermera(self):
        """Muestra el campo para segunda enfermera."""
        self.label_segunda_enfermera.pack(anchor="w", pady=(3, 3))
        self.combo_segunda_enfermera.pack(fill="x", pady=(0, 3))
        self.frame_segunda_enfermera.pack(fill="x", pady=(0, 10))
        enf = self.combo_enfermera.cget("values")
        if isinstance(enf, tuple) and len(enf) > 1:
            self.combo_segunda_enfermera.config(values=enf, state="readonly")
            self.combo_segunda_enfermera.set("Seleccione segunda enfermera")

    def _mostrar_segundo_recurso(self, patron, msg, tipo):
        """Muestra el campo para segundo recurso."""
        self.label_segundo_recurso.pack(anchor="w", pady=(3, 3))
        valores = self.combo_segundo_recurso.cget("values")
        if isinstance(valores, str):
            valores = ()
        filtrados = [v for v in valores if patron in v] if valores else []
        if filtrados:
            self.combo_segundo_recurso.config(values=filtrados, state="readonly")
            self.combo_segundo_recurso.set(f"Seleccione {tipo}")
        else:
            self.combo_segundo_recurso.config(values=[msg], state="disabled")
            self.combo_segundo_recurso.set(msg)
        self.combo_segundo_recurso.pack(fill="x", pady=(0, 3))
        self.frame_segundo_recurso.pack(fill="x", pady=(0, 10))

    # ── Buscar Hueco ────────────────────────────────────────────────────

    def _buscar_hueco(self):
        """Busca el próximo horario donde se pueda programar este evento
        analizando los huecos entre eventos ya existentes."""
        evento = self.combo_evento.get()
        if evento == "Seleccione un evento":
            messagebox.showwarning(
                "Buscar Hueco",
                "Seleccione un tipo de evento primero."
            )
            return

        from constraints import recursos_requeridos_por_tipo
        req = recursos_requeridos_por_tipo(evento)

        def _recursos_por_patron(patrones):
            """Consulta la BD y retorna los nombres de recursos que coinciden."""
            if isinstance(patrones, str):
                patrones = [patrones]
            condiciones = " OR ".join("nombre LIKE ?" for _ in patrones)
            params = [f"%{p}%" for p in patrones]
            cursor.execute(
                f"SELECT nombre FROM configuraciones WHERE tipo = 'recurso' "
                f"AND ({condiciones}) AND disponible = 1",
                params,
            )
            return [row[0] for row in cursor.fetchall()]

        conn = self.db_manager.get_connection()
        cursor = conn.cursor()

        recursos_necesarios = []
        if req["recursos_patron"]:
            recursos_necesarios.extend(_recursos_por_patron(req["recursos_patron"]))
        # Incluir también el recurso secundario (ej. Ambulancia, Equipo)
        if req.get("recursos_patron_secundario"):
            recursos_necesarios.extend(
                _recursos_por_patron(req["recursos_patron_secundario"])
            )

        conn.close()

        desde = datetime(self.año, self.mes, self.dia, 8, 0)
        resultado = self.db_manager.buscar_hueco_disponible(
            recursos_necesarios=recursos_necesarios,
            enfermeras_necesarias=req["enfermeras"],
            desde_fecha=desde,
            tipo_evento=evento,
        )

        if resultado is None:
            messagebox.showinfo(
                "Buscar Hueco",
                "No se encontró un horario disponible en los próximos 60 días.\n"
                "Intente con otro tipo de evento o libere recursos.",
            )
            return

        a, m, d, h_ini, h_fin = resultado
        self.combo_hora_ini.set(h_ini[:2])
        self.combo_min_ini.set(h_ini[3:])
        self.combo_hora_fin.set(h_fin[:2])
        self.combo_min_fin.set(h_fin[3:])

        if self.año != a or self.mes != m or self.dia != d:
            messagebox.showinfo(
                "Hueco Encontrado",
                f"El próximo horario disponible es el {d:02d}/{m:02d}/{a} "
                f"de {h_ini} a {h_fin}.\n"
                "Por favor seleccione ese día en el calendario.",
            )
        else:
            messagebox.showinfo(
                "Hueco Encontrado",
                f"Horario sugerido: {h_ini} - {h_fin}",
            )

        self._cambiar_horario()

    # ── Validación y guardado ───────────────────────────────────────────

    def _guardar(self):
        """Valida los datos y las restricciones, y guarda el evento."""
        evento = self.combo_evento.get()
        if evento == "Seleccione un evento":
            messagebox.showerror("Error", "Seleccione un tipo de evento.")
            return

        doctor = self.combo_doctor.get()
        if doctor in ("Seleccione un doctor", "No disponible", ""):
            messagebox.showerror("Error", "Seleccione un doctor.")
            return

        h_ini_raw = self.combo_hora_ini.get().strip()
        min_ini_raw = self.combo_min_ini.get().strip()
        h_fin_raw = self.combo_hora_fin.get().strip()
        min_fin_raw = self.combo_min_fin.get().strip()

        # Validar formato de horas y minutos
        if not (h_ini_raw.isdigit() and h_fin_raw.isdigit()):
            messagebox.showerror(
                "Error", "Las horas deben ser valores numéricos (08-19)."
            )
            return
        h_ini_int, h_fin_int = int(h_ini_raw), int(h_fin_raw)
        if not (HORA_APERTURA <= h_ini_int <= HORA_CIERRE - 1
                and HORA_APERTURA <= h_fin_int <= HORA_CIERRE - 1):
            messagebox.showerror(
                "Error",
                f"Las horas deben estar entre {HORA_APERTURA:02d}:00 "
                f"y {HORA_CIERRE - 1:02d}:59."
            )
            return
        if min_ini_raw not in ("00", "30") or min_fin_raw not in ("00", "30"):
            messagebox.showerror(
                "Error", "Los minutos deben ser 00 o 30."
            )
            return

        h_ini = f"{h_ini_int:02d}:{min_ini_raw}"
        h_fin = f"{h_fin_int:02d}:{min_fin_raw}"

        # Actualizar los combos con el valor formateado
        self.combo_hora_ini.set(f"{h_ini_int:02d}")
        self.combo_min_ini.set(min_ini_raw)
        self.combo_hora_fin.set(f"{h_fin_int:02d}")
        self.combo_min_fin.set(min_fin_raw)

        if h_ini >= h_fin:
            messagebox.showerror(
                "Error", "La hora de inicio debe ser anterior a la hora de fin."
            )
            return

        # Validar duración mínima según el tipo de evento
        duracion_minima = DURACION_POR_TIPO.get(evento)
        if duracion_minima:
            h_ini_num = int(h_ini[:2]) * 60 + int(h_ini[3:])
            h_fin_num = int(h_fin[:2]) * 60 + int(h_fin[3:])
            duracion = h_fin_num - h_ini_num
            if duracion < duracion_minima:
                messagebox.showerror(
                    "Error",
                    f"La duración mínima para '{evento}' es de {duracion_minima} minutos.\n"
                    f"Duración actual: {duracion} minutos."
                )
                return

        # Recolectar datos del evento para validación
        datos_evento = {
            "evento": evento,
            "doctor": doctor,
            "hora_inicio": h_ini,
            "hora_fin": h_fin,
            "notas": "",
        }

        enfermera = self.combo_enfermera.get()
        if evento == "Terapia":
            pass
        elif evento in ("Cirugía programada", "Emergencia"):
            enf2 = self.combo_segunda_enfermera.get()
            if enfermera in ("No disponible", "Seleccione enfermera", ""):
                messagebox.showerror("Error", "Seleccione la primera enfermera.")
                return
            if enf2 in ("No disponible", "Seleccione segunda enfermera", ""):
                messagebox.showerror("Error", "Seleccione la segunda enfermera.")
                return
            if enfermera == enf2:
                messagebox.showerror("Error", "Las enfermeras deben ser diferentes.")
                return
            datos_evento["enfermeras"] = [enfermera, enf2]
        else:
            if enfermera in ("No disponible", "Seleccione enfermera", ""):
                messagebox.showerror("Error", "Seleccione una enfermera.")
                return
            datos_evento["enfermera"] = enfermera

        recurso = self.combo_recursos.get()
        if recurso in ("No disponible", "Seleccione recurso", ""):
            messagebox.showerror("Error", "Seleccione el recurso principal.")
            return

        if evento == "Emergencia":
            rec2 = self.combo_segundo_recurso.get()
            if rec2 in ("No disponible", ""):
                messagebox.showerror("Error", "Seleccione la ambulancia.")
                return
            datos_evento["recursos"] = [recurso, rec2]
        elif evento == "Examenes Medicos":
            rec2 = self.combo_segundo_recurso.get()
            if rec2 in ("No disponible", ""):
                messagebox.showerror("Error", "Seleccione el equipo médico.")
                return
            datos_evento["recursos"] = [recurso, rec2]
        else:
            datos_evento["recursos"] = [recurso]

        # Validar restricciones del dominio
        valido, errores = validar_restricciones(datos_evento)
        if not valido:
            mensaje = "El evento viola las siguientes reglas:\n\n"
            mensaje += "\n".join(f"• {e}" for e in errores)
            messagebox.showerror("Restricciones", mensaje)
            return

        self.evento_guardado = datos_evento
        self.ventana.destroy()
