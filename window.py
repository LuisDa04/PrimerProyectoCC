import tkinter as tk
from tkinter import ttk, messagebox

class VentanaDetalle:
    def __init__(self, parent, año, mes, dia, eventos_existentes=None):
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Detalles - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("550x500")
        
        # Hacer la ventana modal
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Variables
        self.año = año
        self.mes = mes
        self.dia = dia
        self.eventos_existentes = eventos_existentes or []  # Eventos ya existentes en este día
        
        # Listas de recursos disponibles (se actualizan según eventos existentes)
        self.doctores_disponibles = ["Dr. Juan García", "Dra. María López", "Dr. Carlos Rodríguez", "Dra. Ana Martínez"]
        self.enfermeras_disponibles = ["Enf. Rosa González", "Enf. Jorge Pérez", "Enf. Marta Díaz",
                                     "Enf. Roberto Castro", "Enf. Patricia Silva", "Enf. Andrés Mora",
                                     "Enf. Sandra Rojas", "Enf. Francisco Navarro"]
        self.recursos_disponibles = ["Quirófano 1", "Quirófano 2", "Sala de emergencias", 
                                   "Consultorio 101", "Consultorio 102",
                                   "Equipo de rayos X", "Equipo de ultrasonido", "Ambulancia"]
        
        # Filtrar recursos ya utilizados en eventos existentes
        self.filtrar_recursos_usados()
        
        # Variables para múltiples enfermeras
        self.enfermeras_seleccionadas = []
        self.frame_enfermeras = None
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Centrar la ventana
        self.centrar_ventana(parent)
    
    def filtrar_recursos_usados(self):
        """Filtra los recursos ya utilizados en eventos existentes"""
        for evento in self.eventos_existentes:
            # Filtrar doctores
            if 'doctor' in evento and evento['doctor'] in self.doctores_disponibles:
                self.doctores_disponibles.remove(evento['doctor'])
            
            # Filtrar enfermeras
            if 'enfermeras' in evento:
                for enfermera in evento['enfermeras']:
                    if enfermera in self.enfermeras_disponibles:
                        self.enfermeras_disponibles.remove(enfermera)
            elif 'enfermera' in evento and evento['enfermera'] in self.enfermeras_disponibles:
                self.enfermeras_disponibles.remove(evento['enfermera'])
            
            # Filtrar recursos
            if 'recurso' in evento and evento['recurso'] in self.recursos_disponibles:
                self.recursos_disponibles.remove(evento['recurso'])
            elif 'recursos' in evento:
                for recurso in evento['recursos']:
                    if recurso in self.recursos_disponibles:
                        self.recursos_disponibles.remove(recurso)
    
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
        
        # 2. Combobox para Doctor
        tk.Label(frame_combobox, text="Doctor:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.combo_doctor = ttk.Combobox(frame_combobox, 
                                        values=self.doctores_disponibles,
                                        state="readonly",
                                        width=40,
                                        font=("Arial", 10))
        self.combo_doctor.pack(fill="x", pady=(0, 10))
        self.combo_doctor.set("Seleccione un doctor")
        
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
        self.combo_enfermera.set("Seleccione enfermera")
        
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
        self.combo_recursos.set("Seleccione recurso")
        
        # Frame para segundo recurso (oculto inicialmente)
        self.frame_segundo_recurso = tk.Frame(frame_combobox)
        self.label_segundo_recurso = tk.Label(self.frame_segundo_recurso, text="Segundo recurso:", 
                                            font=("Arial", 10, "bold"))
        self.combo_segundo_recurso = ttk.Combobox(self.frame_segundo_recurso, 
                                                values=self.recursos_disponibles,
                                                state="readonly",
                                                width=40,
                                                font=("Arial", 10))
        
        # Área para notas (más pequeña)
        tk.Label(self.frame_scrollable, text="Notas adicionales:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 5))
        
        # Frame para el texto con altura reducida
        frame_texto = tk.Frame(self.frame_scrollable)
        frame_texto.pack(fill="both", expand=True)
        
        self.texto_notas = tk.Text(frame_texto, height=4, width=50)
        self.texto_notas.pack(fill="both", expand=True)
        
        # Frame para botones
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
        
        # Configurar según el tipo de evento
        if evento == "Consulta general":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(values=self.enfermeras_disponibles)
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione consultorio")
            
        elif evento == "Cirugía programada":
            self.label_enfermeras.config(text="Primera enfermera:")
            # Mostrar segunda enfermera
            self.label_segunda_enfermera.pack(anchor="w", pady=(5, 5))
            self.combo_segunda_enfermera.pack(fill="x", pady=(0, 5))
            self.combo_segunda_enfermera.set("Seleccione segunda enfermera")
            self.frame_segunda_enfermera.pack(fill="x", pady=(0, 10))
            # Filtrar solo quirófanos para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Quirófano" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione quirófano")
            
        elif evento == "Emergencia":
            self.label_enfermeras.config(text="Primera enfermera:")
            # Mostrar segunda enfermera
            self.label_segunda_enfermera.pack(anchor="w", pady=(5, 5))
            self.combo_segunda_enfermera.pack(fill="x", pady=(0, 5))
            self.combo_segunda_enfermera.set("Seleccione segunda enfermera")
            self.frame_segunda_enfermera.pack(fill="x", pady=(0, 10))
            
            # Mostrar segundo recurso (ambulancia)
            self.label_segundo_recurso.pack(anchor="w", pady=(5, 5))
            self.combo_segundo_recurso.pack(fill="x", pady=(0, 5))
            self.combo_segundo_recurso.set("Seleccione ambulancia")
            self.frame_segundo_recurso.pack(fill="x", pady=(0, 10))
            
            # Filtrar recursos para emergencia
            recursos_filtrados = [r for r in self.recursos_disponibles if "Quirófano" in r or "Sala de emergencias" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione quirófano/sala emergencias")
            
            # Filtrar segundo recurso para ambulancia
            recursos_ambulancia = [r for r in self.recursos_disponibles if "Ambulancia" in r]
            self.combo_segundo_recurso.config(values=recursos_ambulancia)
            
        elif evento == "Chequeo rutinario":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(values=self.enfermeras_disponibles)
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione consultorio")
            
        elif evento == "Terapia":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(values=[])  # No necesita enfermera
            self.combo_enfermera.set("No requerida")
            self.combo_enfermera.config(state="disabled")
            # Filtrar solo consultorios para recursos
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione consultorio")
            
        elif evento == "Examenes Medicos":
            self.label_enfermeras.config(text="Enfermera:")
            self.combo_enfermera.config(values=self.enfermeras_disponibles)
            self.combo_enfermera.config(state="readonly")
            self.combo_enfermera.set("Seleccione enfermera")
            # Mostrar segundo recurso (equipo)
            self.label_segundo_recurso.pack(anchor="w", pady=(5, 5))
            self.combo_segundo_recurso.pack(fill="x", pady=(0, 5))
            self.combo_segundo_recurso.set("Seleccione equipo")
            self.frame_segundo_recurso.pack(fill="x", pady=(0, 10))
            
            # Filtrar recursos para exámenes
            recursos_filtrados = [r for r in self.recursos_disponibles if "Consultorio" in r]
            self.combo_recursos.config(values=recursos_filtrados)
            self.combo_recursos.set("Seleccione consultorio")
            
            # Filtrar segundo recurso para equipos
            recursos_equipos = [r for r in self.recursos_disponibles if "Equipo" in r]
            self.combo_segundo_recurso.config(values=recursos_equipos)
    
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
        
        if doctor == "Seleccione un doctor":
            messagebox.showerror("Error", "Por favor seleccione un doctor")
            return False
        
        if evento in ["Consulta general", "Chequeo rutinario", "Examenes Medicos"]:
            if enfermera == "Seleccione enfermera":
                messagebox.showerror("Error", "Por favor seleccione una enfermera")
                return False
        
        if evento == "Cirugía programada":
            if enfermera == "Seleccione enfermera" or self.combo_segunda_enfermera.get() == "Seleccione segunda enfermera":
                messagebox.showerror("Error", "Por favor seleccione dos enfermeras")
                return False
            if enfermera == self.combo_segunda_enfermera.get():
                messagebox.showerror("Error", "Las enfermeras deben ser diferentes")
                return False
        
        if evento == "Emergencia":
            if enfermera == "Seleccione enfermera" or self.combo_segunda_enfermera.get() == "Seleccione segunda enfermera":
                messagebox.showerror("Error", "Por favor seleccione dos enfermeras")
                return False
            if self.combo_segundo_recurso.get() == "Seleccione ambulancia":
                messagebox.showerror("Error", "Por favor seleccione una ambulancia")
                return False
        
        if evento == "Examenes Medicos":
            if self.combo_segundo_recurso.get() == "Seleccione equipo":
                messagebox.showerror("Error", "Por favor seleccione un equipo médico")
                return False
        
        # Validar que el recurso principal esté seleccionado
        if recurso == "Seleccione recurso" or recurso.startswith("Seleccione"):
            messagebox.showerror("Error", "Por favor seleccione el recurso principal")
            return False
        
        return True
    
    def guardar(self):
        """Función para guardar los datos"""
        evento = self.combo_evento.get()
        
        # Validar selecciones
        if not self.validar_selecciones(evento):
            return
        
        # Obtener valores
        doctor = self.combo_doctor.get()
        enfermera = self.combo_enfermera.get()
        recurso = self.combo_recursos.get()
        notas = self.texto_notas.get("1.0", "end-1c")
        
        # Crear estructura de datos según el tipo de evento
        datos_evento = {
            "evento": evento,
            "doctor": doctor,
            "notas": notas.strip() if notas.strip() else ""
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
        
        # Mostrar en consola
        print(f"\n=== Guardando datos para {self.dia:02d}/{self.mes:02d}/{self.año} ===")
        print(f"Evento: {evento}")
        print(f"Doctor: {doctor}")
        
        if "enfermeras" in datos_evento:
            print(f"Enfermeras: {', '.join(datos_evento['enfermeras'])}")
        elif "enfermera" in datos_evento:
            print(f"Enfermera: {datos_evento['enfermera']}")
        
        if "recursos" in datos_evento:
            print(f"Recursos: {', '.join(datos_evento['recursos'])}")
        else:
            print(f"Recurso: {datos_evento['recurso']}")
        
        if datos_evento["notas"]:
            print(f"Notas: {datos_evento['notas']}")
        
        print("=" * 50)
        print("✓ Datos guardados exitosamente")
        
        # Guardar en variable para retornar
        self.evento_guardado = datos_evento
        
        # Cerrar la ventana después de guardar
        self.ventana.destroy()