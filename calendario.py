import tkinter as tk
from tkinter import ttk
from calendar import monthcalendar, month_name
from datetime import datetime

class CalendarioBasico:
    def __init__(self, root, on_double_click_callback=None):
        self.root = root
        self.root.title("Calendario Hospital")
        self.root.geometry("800x600")
        
        # Variables
        self.mes_actual = datetime.now().month
        self.año_actual = datetime.now().year
        self.dia_seleccionado = None  # Para rastrear el día seleccionado
        self.labels_dias = {}  # Diccionario para almacenar los labels de los días
        self.on_double_click_callback = on_double_click_callback  # Callback para doble click
        
        # Crear interfaz
        self.crear_interfaz()
        self.mostrar_calendario(self.mes_actual, self.año_actual)
    
    def crear_interfaz(self):
        # Título
        titulo = tk.Label(self.root, text="Hospital Regional", 
                         font=("Arial", 20, "bold"), bg="#1e3a5f", fg="white")
        titulo.pack(fill="x", padx=10, pady=10)
        
        # Frame para controles
        frame_controles = tk.Frame(self.root, bg="#f0f8ff")
        frame_controles.pack(fill="x", padx=20, pady=10)
        
        # Selección de mes
        tk.Label(frame_controles, text="Mes:", 
                font=("Arial", 12), bg="#f0f8ff").pack(side="left", padx=5)
        
        self.combo_mes = ttk.Combobox(frame_controles, 
                                     values=[month_name[i] for i in range(1, 13)],
                                     state="readonly",
                                     width=15,
                                     font=("Arial", 10))
        self.combo_mes.pack(side="left", padx=5)
        self.combo_mes.set(month_name[self.mes_actual])
        self.combo_mes.bind("<<ComboboxSelected>>", self.cambiar_mes)
        
        # Selección de año
        tk.Label(frame_controles, text="Año:", 
                font=("Arial", 12), bg="#f0f8ff").pack(side="left", padx=20)
        
        años = list(range(2020, 2031))
        self.combo_año = ttk.Combobox(frame_controles, 
                                     values=años,
                                     state="readonly",
                                     width=10,
                                     font=("Arial", 10))
        self.combo_año.pack(side="left", padx=5)
        self.combo_año.set(self.año_actual)
        self.combo_año.bind("<<ComboboxSelected>>", self.cambiar_mes)
        
        # Frame para el calendario
        self.frame_calendario = tk.Frame(self.root, bg="#f0f8ff")
        self.frame_calendario.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Label para mostrar día seleccionado
        self.label_seleccion = tk.Label(self.root, text="Día seleccionado: Ninguno",
                                       font=("Arial", 12, "bold"),
                                       bg="#f0f8ff", fg="#1e3a5f")
        self.label_seleccion.pack(pady=10)
    
    def mostrar_calendario(self, mes, año):
        # Limpiar frame anterior
        for widget in self.frame_calendario.winfo_children():
            widget.destroy()
        
        # Reiniciar diccionario de labels
        self.labels_dias = {}
        
        # Obtener el calendario del mes
        calendario = monthcalendar(año, mes)
        
        # Título del mes
        titulo_mes = tk.Label(self.frame_calendario, 
                             text=f"{month_name[mes]} {año}",
                             font=("Arial", 16, "bold"),
                             bg="#4682b4", fg="white")
        titulo_mes.grid(row=0, column=0, columnspan=7, sticky="ew", pady=(0, 10))
        
        # Días de la semana
        dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        for i, dia in enumerate(dias):
            label = tk.Label(self.frame_calendario, text=dia,
                           font=("Arial", 10, "bold"),
                           bg="#e6f2ff", fg="#1e3a5f",
                           width=11, height=2,
                           relief="ridge")
            label.grid(row=1, column=i, padx=0.5, pady=0.5, sticky="nsew")
        
        # Configurar grid para que se expanda uniformemente
        for i in range(7):
            self.frame_calendario.grid_columnconfigure(i, weight=1)
        
        # Crear frame para los días (dentro del frame_calendario)
        self.frame_dias = tk.Frame(self.frame_calendario, bg="#f0f8ff")
        self.frame_dias.grid(row=2, column=0, columnspan=7, sticky="nsew")
        
        # Configurar grid para los días
        for i in range(7):
            self.frame_dias.grid_columnconfigure(i, weight=1)
        
        # Crear los días del calendario
        for semana_num, semana in enumerate(calendario):
            for dia_num, dia in enumerate(semana):
                if dia == 0:
                    # Día vacío (fuera del mes)
                    label = tk.Label(self.frame_dias, text="",
                                   bg="white",
                                   width=11, height=4,
                                   relief="ridge")
                else:
                    # Crear label para el día con eventos de clic
                    label = tk.Label(self.frame_dias, text=str(dia),
                                   font=("Arial", 10, "normal"),
                                   bg="white",
                                   fg="black",
                                   width=11, height=4,
                                   relief="ridge",
                                   cursor="hand2")  # Cambia el cursor a mano
                    
                    # Guardar referencia al label
                    self.labels_dias[(mes, año, dia)] = label
                    
                    # Asignar evento de clic simple
                    label.bind("<Button-1>", lambda e, m=mes, a=año, d=dia: self.seleccionar_dia(m, a, d))
                    
                    # Asignar evento de doble clic
                    label.bind("<Double-Button-1>", lambda e, m=mes, a=año, d=dia: self.doble_click_dia(m, a, d))
                
                label.grid(row=semana_num, column=dia_num, padx=0.5, pady=0.5, sticky="nsew")
    
    def seleccionar_dia(self, mes, año, dia):
        # Restaurar color de todos los días
        for key, label in self.labels_dias.items():
            if key == (mes, año, dia):
                # Este es el día que fue clickeado
                bg_color = "#1e3a5f"  # Color azul oscuro para selección
                fg_color = "white"
                font_weight = "bold"
                
                # Actualizar información del día seleccionado
                self.dia_seleccionado = (año, mes, dia)
                self.label_seleccion.config(
                    text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}"
                )
            else:
                # Restaurar colores normales
                bg_color = "white"
                fg_color = "black"
                font_weight = "normal"
            
            # Aplicar colores al label
            label.config(bg=bg_color, fg=fg_color, font=("Arial", 10, font_weight))
    
    def doble_click_dia(self, mes, año, dia):
        """Maneja el evento de doble clic en un día"""
        # Actualizar el día seleccionado primero
        self.dia_seleccionado = (año, mes, dia)
        self.label_seleccion.config(text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}")
        
        # Llamar al callback si existe
        if self.on_double_click_callback:
            self.on_double_click_callback(año, mes, dia)
    
    def cambiar_mes(self, event=None):
        # Obtener mes seleccionado
        mes_nombre = self.combo_mes.get()
        mes = list(month_name).index(mes_nombre)
        
        # Obtener año seleccionado
        año = int(self.combo_año.get())
        
        # Mostrar nuevo calendario
        self.mostrar_calendario(mes, año)
        
        # Resetear día seleccionado
        self.dia_seleccionado = None
        self.label_seleccion.config(text="Día seleccionado: Ninguno")
    
    def obtener_dia_seleccionado(self):
        """Método para obtener el día seleccionado desde fuera de la clase"""
        if self.dia_seleccionado:
            año, mes, dia = self.dia_seleccionado
            return f"{dia:02d}/{mes:02d}/{año}"
        return None