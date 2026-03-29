import tkinter as tk
from tkinter import ttk, messagebox

class VentanaDetalle:
    def __init__(self, parent, año, mes, dia, db_manager):
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Detalles - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("550x400")  # Reducido de 500 a 400 (menos alto)
        
        # Hacer la ventana modal
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Variables
        self.año = año
        self.mes = mes
        self.dia = dia
        self.db_manager = db_manager
        
        # Obtener recursos disponibles desde la base de datos
        self.actualizar_recursos_disponibles()
        
        # Variables para múltiples enfermeras
        self.enfermeras_seleccionadas = []
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Centrar la ventana
        self.centrar_ventana(parent)
    
    def actualizar_recursos_disponibles(self):
        """Actualiza las listas de recursos disponibles desde la base de datos"""
        self.doctores_disponibles = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "doctor"
        )
        self.enfermeras_disponibles = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "enfermera"
        )
        self.recursos_disponibles = self.db_manager.obtener_recursos_disponibles(
            self.año, self.mes, self.dia, "recurso"
        )
    
    def crear_interfaz(self):
        # Frame principal con scrollbar
        frame_principal = tk.Frame(self.ventana)
        frame_principal.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Canvas para scroll
        canvas = tk.Canvas(frame_principal)
        scrollbar = tk.Scrollbar(frame_principal, orient="vertical", command=canvas.yview)
        
        # Frame scrollable dentro del canvas
        self.frame_scrollable = tk.Frame(canvas)
        
        # Configurar canvas
        self.frame_scrollable.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.frame_scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empacar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        titulo = tk.Label(self.frame_scrollable, 
                         text=f"Detalles para {self.dia:02d}/{self.mes:02d}/{self.año}",
                         font=("Arial", 14, "bold"))
        titulo.pack(pady=(0, 20))
        
        # Frame para los combobox
        frame_combobox = tk.Frame(self.frame_scrollable)
        frame_combobox.pack(fill="x", pady=(0, 15))
        
        # 1. Combobox para Evento (con cambio dinámico)
        tk.Label(frame_combobox, text="Evento:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        eventos = ["Consulta general", "Cirugía programada", "Emergencia", 
                  "Chequeo rutinario", "Terapia", "Examenes Medicos"]
        self.combo_evento = ttk.Combobox(frame_combobox, 
                                        values=eventos,
                                        state="readonly",
                                        width=40,
                                        font=("Arial", 10))
        self.combo_evento.pack(fill="x", pady=(0, 10))
        self.combo_evento.set("Seleccione un evento")
        self.combo_evento.bind("<<ComboboxSelected>>", self.cambiar_evento)
        
        # 2. Combobox para Doctor (usando base de datos)
        tk.Label(frame_combobox, text="Doctor:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.combo_doctor = ttk.Combobox(frame_combobox, 
                                        values=self.doctores_disponibles,
                                        state="readonly",
                                        width=40,
                                        font=("Arial", 10))
        self.combo_doctor.pack(fill="x", pady=(0, 10))
        if self.doctores_disponibles:
            self.combo_doctor.set("Seleccione un doctor")
        else:
            self.combo_doctor.set("No hay doctores disponibles")
            self.combo_doctor.config(state="disabled")
        
        # Frame para enfermeras (dinámico)
        self.frame_enfermeras_container = tk.Frame(frame_combobox)
        self.frame_enfermeras_container.pack(fill="x", pady=(0, 10))
        
        # 3. Combobox para Enfermera(s) - se crea dinámicamente
        self.label_enfermeras = tk.Label(self.frame_enfermeras_container, text="Enfermera:", 
                                        font=("Arial", 10, "bold"))
        self.label_enfermeras.pack(anchor="w", pady=(0, 5))
        
        self.combo_enfermera = ttk.Combobox(self.frame_enfermeras_container, 
                                          values=self.enfermeras_disponibles,
                                          state="readonly",
                                          width=40,
                                          font=("Arial", 10))
        self.combo_enfermera.pack(fill="x", pady=(0, 5))
        if self.enfermeras_disponibles:
            self.combo_enfermera.set("Seleccione enfermera")
        else:
            self.combo_enfermera.set("No hay enfermeras disponibles")
            self.combo_enfermera.config(state="disabled")
        
        # Frame para segunda enfermera (oculto inicialmente)
        self.frame_segunda_enfermera = tk.Frame(self.frame_enfermeras_container)
        self.label_segunda_enfermera = tk.Label(self.frame_segunda_enfermera, text="Segunda enfermera:", 
                                              font=("Arial", 10, "bold"))
        self.combo_segunda_enfermera = ttk.Combobox(self.frame_segunda_enfermera, 
                                                  values=self.enfermeras_disponibles,
                                                  state="readonly",
                                                  width=40,
                                                  font=("Arial", 10))
        
        # 4. Combobox para Recursos
        tk.Label(frame_combobox, text="Recursos:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.combo_recursos = ttk.Combobox(frame_combobox, 
                                         values=self.recursos_disponibles,
                                         state="readonly",
                                         width=40,
                                         font=("Arial", 10))
        self.combo_recursos.pack(fill="x", pady=(0, 10))
        if self.recursos_disponibles:
            self.combo_recursos.set("Seleccione recurso")
        else:
            self.combo_recursos.set("No hay recursos disponibles")
            self.combo_recursos.config(state="disabled")
        
        # Frame para segundo recurso (oculto inicialmente)
        self.frame_segundo_recurso = tk.Frame(frame_combobox)
        self.label_segundo_recurso = tk.Label(self.frame_segundo_recurso, text="Segundo recurso:", 
                                            font=("Arial", 10, "bold"))
        self.combo_segundo_recurso = ttk.Combobox(self.frame_segundo_recurso, 
                                                values=self.recursos_disponibles,
                                                state="readonly",
                                                width=40,
                                                font=("Arial", 10))
        
        # ========== ZONA DE NOTAS ELIMINADA ==========
        # Aquí se encontraba el código para el área de notas
        # tk.Label(self.frame_scrollable, text="Notas adicionales:", ...)
        # self.texto_notas = tk.Text(frame_texto, height=4, width=50)
        # =============================================
        
        # Frame para botones (ahora más arriba porque eliminamos notas)
        frame_botones = tk.Frame(self.frame_scrollable)
        frame_botones.pack(fill="x", pady=(20, 0))
        
        # Botón para guardar
        btn_guardar = tk.Button(frame_botones, text="Guardar", 
                               command=self.guardar,
                               bg="#4CAF50", fg="white",
                               font=("Arial", 10), width=10)
        btn_guardar.pack(side="right", padx=5)
        
        # Botón para cancelar/cerrar
        btn_cancelar = tk.Button(frame_botones, text="Cerrar", 
                                command=self.ventana.destroy,
                                bg="#f44336", fg="white",
                                font=("Arial", 10), width=10)
        btn_cancelar.pack(side="right", padx=5)
    
    def cambiar_evento(self, event=None):
        """Cambia la interfaz según el tipo de evento seleccionado"""
        evento = self.combo_evento.get()
        
        # Limpiar frames dinámicos
        self.frame_segunda_enfermera.pack_forget()
        self.frame_segundo_recurso.pack_forget()
        
        # Resetear selecciones
        self.combo_enfermera.set("Seleccione enfermera")
        self.combo_recursos.set("Seleccione recurso")
        
        # Habilitar combobox según disponibilidad
        self.combo_enfermera.config(state="readonly" if self.enfermeras_disponibles else "disabled")
        self.combo_recursos.config(state="readonly" if self.recursos_disponibles else "disabled")
        
        # Configurar según el tipo de evento
        if evento == "Consulta general":
            self.label_enfermeras.config(text="Enfermera:")
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione consultorio")
            else:
                self.combo_recursos.config(values=["No hay consultorios disponibles"], state="disabled")
                self.combo_recursos.set("No hay consultorios disponibles")
            
        elif evento == "Cirugía programada":
            self.label_enfermeras.config(text="Primera enfermera:")
            # Mostrar segunda enfermera
            if len(self.enfermeras_disponibles) >= 2:
                self.label_segunda_enfermera.pack(anchor="w", pady=(5, 5))
                self.combo_segunda_enfermera.pack(fill="x", pady=(0, 5))
                self.combo_segunda_enfermera.set("Seleccione segunda enfermera")
                self.frame_segunda_enfermera.pack(fill="x", pady=(0, 10))
            else:
                messagebox.showwarning("Advertencia", "No hay suficientes enfermeras disponibles para cirugía")
            
            # Filtrar solo quirófanos para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Quirófano" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione quirófano")
            else:
                self.combo_recursos.config(values=["No hay quirófanos disponibles"], state="disabled")
                self.combo_recursos.set("No hay quirófanos disponibles")
            
        elif evento == "Emergencia":
            self.label_enfermeras.config(text="Primera enfermera:")
            # Mostrar segunda enfermera
            if len(self.enfermeras_disponibles) >= 2:
                self.label_segunda_enfermera.pack(anchor="w", pady=(5, 5))
                self.combo_segunda_enfermera.pack(fill="x", pady=(0, 5))
                self.combo_segunda_enfermera.set("Seleccione segunda enfermera")
                self.frame_segunda_enfermera.pack(fill="x", pady=(0, 10))
            else:
                messagebox.showwarning("Advertencia", "No hay suficientes enfermeras disponibles para emergencia")
            
            # Mostrar segundo recurso (ambulancia)
            self.label_segundo_recurso.pack(anchor="w", pady=(5, 5))
            recursos_ambulancia = [r for r in self.recursos_disponibles if "Ambulancia" in r]
            if recursos_ambulancia:
                self.combo_segundo_recurso.config(values=recursos_ambulancia, state="readonly")
                self.combo_segundo_recurso.set("Seleccione ambulancia")
            else:
                self.combo_segundo_recurso.config(values=["No hay ambulancias disponibles"], state="disabled")
                self.combo_segundo_recurso.set("No hay ambulancias disponibles")
            self.combo_segundo_recurso.pack(fill="x", pady=(0, 5))
            self.frame_segundo_recurso.pack(fill="x", pady=(0, 10))
            
            # Filtrar recursos para emergencia
            recursos_filtrados = [r for r in self.recursos_disponibles if "Quirófano" in r or "Sala de emergencias" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione quirófano/sala emergencias")
            else:
                self.combo_recursos.config(values=["No hay recursos disponibles"], state="disabled")
                self.combo_recursos.set("No hay recursos disponibles")
            
        elif evento == "Chequeo rutinario":
            self.label_enfermeras.config(text="Enfermera:")
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione consultorio")
            else:
                self.combo_recursos.config(values=["No hay consultorios disponibles"], state="disabled")
                self.combo_recursos.set("No hay consultorios disponibles")
            
        elif evento == "Terapia":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(values=[])  # No necesita enfermera
            self.combo_enfermera.set("No requerida")
            self.combo_enfermera.config(state="disabled")
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione consultorio")
            else:
                self.combo_recursos.config(values=["No hay consultorios disponibles"], state="disabled")
                self.combo_recursos.set("No hay consultorios disponibles")
            
        elif evento == "Examenes Medicos":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(state="readonly" if self.enfermeras_disponibles else "disabled")
            self.combo_enfermera.set("Seleccione enfermera")
            # Mostrar segundo recurso (equipo)
            self.label_segundo_recurso.pack(anchor="w", pady=(5, 5))
            recursos_equipos = [r for r in self.recursos_disponibles if "Equipo" in r]
            if recursos_equipos:
                self.combo_segundo_recurso.config(values=recursos_equipos, state="readonly")
                self.combo_segundo_recurso.set("Seleccione equipo")
            else:
                self.combo_segundo_recurso.config(values=["No hay equipos disponibles"], state="disabled")
                self.combo_segundo_recurso.set("No hay equipos disponibles")
            self.combo_segundo_recurso.pack(fill="x", pady=(0, 5))
            self.frame_segundo_recurso.pack(fill="x", pady=(0, 10))
            
            # Filtrar recursos para exámenes
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            if recursos_filtrados:
                self.combo_recursos.config(values=recursos_filtrados, state="readonly")
                self.combo_recursos.set("Seleccione consultorio")
            else:
                self.combo_recursos.config(values=["No hay consultorios disponibles"], state="disabled")
                self.combo_recursos.set("No hay consultorios disponibles")
    
    def centrar_ventana(self, parent):
        """Centra la ventana emergente respecto a la ventana padre"""
        self.ventana.update_idletasks()
        
        # Obtener dimensiones
        width = self.ventana.winfo_width()
        height = self.ventana.winfo_height()
        
        # Obtener posición de la ventana padre
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calcular posición centrada
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        # Aplicar posición
        self.ventana.geometry(f"{width}x{height}+{x}+{y}")
    
    def validar_selecciones(self, evento):
        """Valida las selecciones según el tipo de evento"""
        doctor = self.combo_doctor.get()
        enfermera = self.combo_enfermera.get()
        recurso = self.combo_recursos.get()
        
        if evento == "Seleccione un evento":
            messagebox.showerror("Error", "Por favor seleccione un tipo de evento")
            return False
        
        if doctor in ["Seleccione un doctor", "No hay doctores disponibles"]:
            messagebox.showerror("Error", "Por favor seleccione un doctor")
            return False
        
        if evento in ["Consulta general", "Chequeo rutinario", "Examenes Medicos"]:
            if enfermera in ["Seleccione enfermera", "No hay enfermeras disponibles"]:
                messagebox.showerror("Error", "Por favor seleccione una enfermera")
                return False
        
        if evento == "Cirugía programada":
            if (enfermera in ["Seleccione enfermera", "No hay enfermeras disponibles"] or 
                self.combo_segunda_enfermera.get() in ["Seleccione segunda enfermera", "No hay enfermeras disponibles"]):
                messagebox.showerror("Error", "Por favor seleccione dos enfermeras")
                return False
            if enfermera == self.combo_segunda_enfermera.get():
                messagebox.showerror("Error", "Las enfermeras deben ser diferentes")
                return False
        
        if evento == "Emergencia":
            if (enfermera in ["Seleccione enfermera", "No hay enfermeras disponibles"] or 
                self.combo_segunda_enfermera.get() in ["Seleccione segunda enfermera", "No hay enfermeras disponibles"]):
                messagebox.showerror("Error", "Por favor seleccione dos enfermeras")
                return False
            if self.combo_segundo_recurso.get() in ["Seleccione ambulancia", "No hay ambulancias disponibles"]:
                messagebox.showerror("Error", "Por favor seleccione una ambulancia")
                return False
        
        if evento == "Examenes Medicos":
            if self.combo_segundo_recurso.get() in ["Seleccione equipo", "No hay equipos disponibles"]:
                messagebox.showerror("Error", "Por favor seleccione un equipo médico")
                return False
            
        if evento == "Terapia":
            doctor = self.combo_doctor.get()
            recurso = self.combo_recursos.get()
            if doctor in ["Seleccione un doctor", "No hay doctores disponibles"]:
                messagebox.showerror("Error", "Por favor seleccione un doctor")
                return False
            if recurso in ["Seleccione recurso", "No hay recursos disponibles", "Seleccione consultorio"]:
                messagebox.showerror("Error", "Por favor seleccione el recurso principal")
                return False
            return True
        
        # Validar que el recurso principal esté seleccionado
        if recurso in ["Seleccione recurso", "No hay recursos disponibles", "Seleccione consultorio", 
                      "Seleccione quirófano", "Seleccione quirófano/sala emergencias"]:
            messagebox.showerror("Error", "Por favor seleccione el recurso principal")
            return False
        
        return True
    
    def guardar(self):
        """Función para guardar los datos en la base de datos"""
        evento = self.combo_evento.get()
        
        # Validar selecciones
        if not self.validar_selecciones(evento):
            return
        
        # Obtener valores
        doctor = self.combo_doctor.get()
        enfermera = self.combo_enfermera.get()
        recurso = self.combo_recursos.get()
        
        # Crear estructura de datos según el tipo de evento
        datos_evento = {
            "evento": evento,
            "doctor": doctor,
            "notas": ""  # Notas vacías ya que eliminamos el campo
        }
        
        # Agregar enfermeras según el tipo de evento
        if evento == "Terapia":
            # No necesita enfermera
            pass
        elif evento in ["Cirugía programada", "Emergencia"]:
            segunda_enfermera = self.combo_segunda_enfermera.get()
            datos_evento["enfermeras"] = [enfermera, segunda_enfermera]
        else:
            datos_evento["enfermera"] = enfermera
        
        # Agregar recursos según el tipo de evento
        if evento == "Emergencia":
            segundo_recurso = self.combo_segundo_recurso.get()
            datos_evento["recursos"] = [recurso, segundo_recurso]
        elif evento == "Examenes Medicos":
            equipo = self.combo_segundo_recurso.get()
            datos_evento["recursos"] = [recurso, equipo]
        else:
            datos_evento["recurso"] = recurso
        
        # Guardar el evento para retornarlo
        self.evento_guardado = datos_evento
        
        # Cerrar la ventana
        self.ventana.destroy()