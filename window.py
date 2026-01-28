import tkinter as tk
from tkinter import ttk

class VentanaDetalle:
    def __init__(self, parent, año, mes, dia):
        """
        Crea una ventana emergente para mostrar detalles del día seleccionado
        
        Args:
            parent: Ventana padre
            año: Año seleccionado
            mes: Mes seleccionado
            dia: Día seleccionado
        """
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Detalles - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("500x450")
        
        # Hacer la ventana modal
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Variables
        self.año = año
        self.mes = mes
        self.dia = dia
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Centrar la ventana
        self.centrar_ventana(parent)
    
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
        
        # 1. Combobox para Evento
        tk.Label(frame_combobox, text="Evento:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        eventos = ["Consulta general", "Cirugía programada", "Emergencia", 
                  "Chequeo rutinario", "Terapia", "Exámenes médicos", 
                  "Visita especialista", "Hospitalización", "Alta médica"]
        self.combo_evento = ttk.Combobox(frame_combobox, 
                                        values=eventos,
                                        state="readonly",
                                        width=40,
                                        font=("Arial", 10))
        self.combo_evento.pack(fill="x", pady=(0, 10))
        self.combo_evento.set("Seleccione un evento")
        
        # 2. Combobox para Doctor
        tk.Label(frame_combobox, text="Doctor:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        doctores = ["Dr. Juan García", "Dra. María López", "Dr. Carlos Rodríguez",
                   "Dra. Ana Martínez", "Dr. Pedro Sánchez", "Dra. Laura Fernández",
                   "Dr. Miguel Torres", "Dra. Isabel Ramírez"]
        self.combo_doctor = ttk.Combobox(frame_combobox, 
                                        values=doctores,
                                        state="readonly",
                                        width=40,
                                        font=("Arial", 10))
        self.combo_doctor.pack(fill="x", pady=(0, 10))
        self.combo_doctor.set("Seleccione un doctor")
        
        # 3. Combobox para Enfermeras
        tk.Label(frame_combobox, text="Enfermeras:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        enfermeras = ["Enf. Rosa González", "Enf. Jorge Pérez", "Enf. Marta Díaz",
                     "Enf. Roberto Castro", "Enf. Patricia Silva", "Enf. Andrés Mora",
                     "Enf. Sandra Rojas", "Enf. Francisco Navarro"]
        self.combo_enfermeras = ttk.Combobox(frame_combobox, 
                                           values=enfermeras,
                                           state="readonly",
                                           width=40,
                                           font=("Arial", 10))
        self.combo_enfermeras.pack(fill="x", pady=(0, 10))
        self.combo_enfermeras.set("Seleccione enfermera")
        
        # 4. Combobox para Recursos
        tk.Label(frame_combobox, text="Recursos:", 
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        recursos = ["Quirófano 1", "Quirófano 2", "Sala de emergencias", 
                   "Consultorio 101", "Consultorio 102", "Consultorio 103",
                   "Equipo de rayos X", "Equipo de ultrasonido", "Ambulancia"]
        self.combo_recursos = ttk.Combobox(frame_combobox, 
                                         values=recursos,
                                         state="readonly",
                                         width=40,
                                         font=("Arial", 10))
        self.combo_recursos.pack(fill="x", pady=(0, 10))
        self.combo_recursos.set("Seleccione recurso")
        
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
    
    def guardar(self):
        """Función para guardar los datos"""
        # Obtener valores de los combobox
        evento = self.combo_evento.get()
        doctor = self.combo_doctor.get()
        enfermera = self.combo_enfermeras.get()
        recurso = self.combo_recursos.get()
        notas = self.texto_notas.get("1.0", "end-1c")
        
        # Validar que se hayan seleccionado opciones válidas
        if evento == "Seleccione un evento":
            evento = ""
        if doctor == "Seleccione un doctor":
            doctor = ""
        if enfermera == "Seleccione enfermera":
            enfermera = ""
        if recurso == "Seleccione recurso":
            recurso = ""
        
        # Mostrar en consola (puedes reemplazar esto con guardado en base de datos)
        print(f"\n=== Guardando datos para {self.dia:02d}/{self.mes:02d}/{self.año} ===")
        print(f"Evento: {evento}")
        print(f"Doctor: {doctor}")
        print(f"Enfermera: {enfermera}")
        print(f"Recurso: {recurso}")
        print(f"Notas: {notas}")
        print("=" * 50)
        
        # Aquí puedes agregar la lógica para guardar en base de datos, archivo, etc.
        
        # Mostrar mensaje de confirmación
        self.mostrar_mensaje_confirmacion()
        
        # Cerrar la ventana después de guardar
        self.ventana.destroy()
    
    def mostrar_mensaje_confirmacion(self):
        """Muestra un mensaje de confirmación en la consola"""
        print("✓ Datos guardados exitosamente")