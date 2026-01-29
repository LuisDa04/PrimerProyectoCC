import tkinter as tk
from tkinter import ttk, messagebox
from calendar import monthcalendar, month_name
from datetime import datetime

class CalendarioBasico:
    def __init__(self, root, on_double_click_callback=None, on_right_click_callback=None, eventos_iniciales=None):
        self.root = root
        self.root.title("Calendario Hospital")
        self.root.geometry("800x650")
        
        # Variables
        self.mes_actual = datetime.now().month
        self.año_actual = datetime.now().year
        self.dia_seleccionado = None  # Para rastrear el día seleccionado
        self.labels_dias = {}  # Diccionario para almacenar los labels de los días
        self.eventos_dias = eventos_iniciales or {}  # Diccionario para almacenar eventos por día
        self.on_double_click_callback = on_double_click_callback  # Callback para doble click
        self.on_right_click_callback = on_right_click_callback # Callback para doble click
        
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
        
         # Botón "Día Siguiente"
        frame_botones_dia = tk.Frame(self.root, bg="#f0f8ff")
        frame_botones_dia.pack(fill="x", padx=20, pady=5)
        
        self.btn_dia_siguiente = tk.Button(frame_botones_dia, text="Día Siguiente →",
                                        command=self.dia_siguiente,
                                        bg="#4CAF50", fg="white",
                                        font=("Arial", 10, "bold"),
                                        width=15, height=2)
        self.btn_dia_siguiente.pack(side="right", padx=5)
            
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
        
        # Reiniciar diccionario de labels (pero mantener eventos)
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
                    # Determinar color basado en eventos
                    key = (año, mes, dia)
                    if key in self.eventos_dias and self.eventos_dias[key]:
                        # Hay eventos para este día
                        bg_color = "#e8f5e9"  # Verde claro para días con eventos
                    else:
                        bg_color = "white"
                    
                    # Crear label para el día con eventos de clic
                    label = tk.Label(self.frame_dias, text=str(dia),
                                   font=("Arial", 10, "normal"),
                                   bg=bg_color,
                                   fg="black",  # ¡IMPORTANTE! Texto siempre negro
                                   width=11, height=4,
                                   relief="ridge",
                                   cursor="hand2")  # Cambia el cursor a mano
                    
                    # Guardar referencia al label
                    self.labels_dias[(mes, año, dia)] = label
                    
                    # Asignar evento de clic simple
                    label.bind("<Button-1>", lambda e, m=mes, a=año, d=dia: self.seleccionar_dia(m, a, d))
                    
                    # Asignar evento de doble clic
                    label.bind("<Double-Button-1>", lambda e, m=mes, a=año, d=dia: self.doble_click_dia(m, a, d))
                    
                    # Asignar evento de clic derecho (NUEVO)
                    label.bind("<Button-3>", lambda e, m=mes, a=año, d=dia: self.clic_derecho_dia(m, a, d))
                    
                    # Asignar eventos para tooltip
                    label.bind("<Enter>", lambda e, m=mes, a=año, d=dia: self.mostrar_tooltip(e, a, m, d))
                    label.bind("<Leave>", self.ocultar_tooltip)
                    
                    # Asignar evento de clic derecho para ver eventos
                    label.bind("<Button-3>", lambda e, m=mes, a=año, d=dia: self.mostrar_eventos_dia(a, m, d))
                
                label.grid(row=semana_num, column=dia_num, padx=0.5, pady=0.5, sticky="nsew")
        
        # Crear tooltip (inicialmente oculto)
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.withdraw()
        self.tooltip.overrideredirect(True)
        self.tooltip_label = tk.Label(self.tooltip, bg="lightyellow", relief="solid", 
                                     borderwidth=1, font=("Arial", 9), justify="left")
        self.tooltip_label.pack()
    
    # ========== MÉTODOS PARA GESTIÓN DE EVENTOS ==========
    
    def obtener_eventos_por_dia(self, año, mes, dia):
        """Retorna los eventos de un día específico"""
        key = (año, mes, dia)
        if key in self.eventos_dias:
            return self.eventos_dias[key]
        return []
    
    def agregar_evento_dia(self, año, mes, dia, datos_evento):
        """Agrega un evento a un día específico"""
        key = (año, mes, dia)
        
        if key not in self.eventos_dias:
            self.eventos_dias[key] = []
        
        # Agregar el nuevo evento
        self.eventos_dias[key].append(datos_evento)
        
        # Actualizar el color del día
        self.actualizar_color_dia(año, mes, dia)
    
    def actualizar_color_dia(self, año, mes, dia):
        """Actualiza el color de un día basado en sus eventos"""
        key = (mes, año, dia)
        
        if key in self.labels_dias:
            label = self.labels_dias[key]
            eventos_key = (año, mes, dia)
            
            # Verificar si este día está actualmente seleccionado
            es_seleccionado = (self.dia_seleccionado == (año, mes, dia))
            
            if es_seleccionado:
                # Mantener color de selección
                bg_color = "#1e3a5f"  # Azul oscuro
                fg_color = "white"    # Texto blanco
                font_weight = "bold"
            else:
                # Cambiar color basado en eventos
                if eventos_key in self.eventos_dias and self.eventos_dias[eventos_key]:
                    bg_color = "#e8f5e9"  # Verde claro para días con eventos
                else:
                    bg_color = "white"    # Blanco para días sin eventos
                fg_color = "black"        # Texto negro
                font_weight = "normal"
            
            # Aplicar colores al label
            label.config(bg=bg_color, fg=fg_color, font=("Arial", 10, font_weight))
    
    # ========== MÉTODOS PARA INTERACCIÓN ==========
    
    def mostrar_tooltip(self, event, año, mes, dia):
        """Muestra un tooltip con información de eventos al pasar el cursor"""
        key = (año, mes, dia)
        
        if key in self.eventos_dias and self.eventos_dias[key]:
            # Construir texto del tooltip
            texto = f"Eventos para {dia:02d}/{mes:02d}:\n"
            for i, evento in enumerate(self.eventos_dias[key][:3]):  # Mostrar máximo 3
                texto += f"\n• {evento.get('evento', 'Evento')}"
                if 'doctor' in evento:
                    texto += f" ({evento['doctor']})"
            
            if len(self.eventos_dias[key]) > 3:
                texto += f"\n\n... y {len(self.eventos_dias[key]) - 3} más"
            
            # Actualizar texto del tooltip
            self.tooltip_label.config(text=texto)
            
            # Posicionar tooltip
            x = event.widget.winfo_rootx() + 20
            y = event.widget.winfo_rooty() + 20
            
            self.tooltip.deiconify()
            self.tooltip.geometry(f"+{x}+{y}")
    
    def ocultar_tooltip(self, event):
        """Oculta el tooltip"""
        self.tooltip.withdraw()
    
    def mostrar_eventos_dia(self, año, mes, dia):
        """Muestra todos los eventos de un día en una ventana emergente"""
        key = (año, mes, dia)
        
        if key in self.eventos_dias and self.eventos_dias[key]:
            # Crear ventana emergente
            ventana_eventos = tk.Toplevel(self.root)
            ventana_eventos.title(f"Eventos - {dia:02d}/{mes:02d}/{año}")
            ventana_eventos.geometry("400x300")
            
            # Frame principal
            frame = tk.Frame(ventana_eventos, padx=20, pady=20)
            frame.pack(fill="both", expand=True)
            
            # Título
            tk.Label(frame, text=f"Eventos para {dia:02d}/{mes:02d}/{año}",
                    font=("Arial", 12, "bold")).pack(pady=(0, 10))
            
            # Frame para lista de eventos
            frame_lista = tk.Frame(frame)
            frame_lista.pack(fill="both", expand=True)
            
            # Crear Text widget para mostrar eventos
            texto_eventos = tk.Text(frame_lista, height=10, width=50)
            scrollbar = tk.Scrollbar(frame_lista, command=texto_eventos.yview)
            texto_eventos.configure(yscrollcommand=scrollbar.set)
            
            texto_eventos.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Insertar eventos
            for i, evento in enumerate(self.eventos_dias[key], 1):
                texto_eventos.insert("end", f"Evento {i}:\n")
                texto_eventos.insert("end", f"  • Evento: {evento.get('evento', 'No especificado')}\n")
                if 'doctor' in evento:
                    texto_eventos.insert("end", f"  • Doctor: {evento['doctor']}\n")
                if 'enfermera' in evento:
                    texto_eventos.insert("end", f"  • Enfermera: {evento['enfermera']}\n")
                if 'enfermeras' in evento:
                    texto_eventos.insert("end", f"  • Enfermeras: {', '.join(evento['enfermeras'])}\n")
                if 'recurso' in evento:
                    texto_eventos.insert("end", f"  • Recurso: {evento['recurso']}\n")
                if 'recursos' in evento:
                    texto_eventos.insert("end", f"  • Recursos: {', '.join(evento['recursos'])}\n")
                if 'notas' in evento:
                    texto_eventos.insert("end", f"  • Notas: {evento['notas']}\n")
                texto_eventos.insert("end", "-" * 40 + "\n\n")
            
            texto_eventos.config(state="disabled")
            
            # Botón para cerrar
            tk.Button(frame, text="Cerrar", command=ventana_eventos.destroy,
                     bg="#1e3a5f", fg="white", font=("Arial", 10)).pack(pady=(10, 0))
    
    def seleccionar_dia(self, mes, año, dia):
        # Restaurar color de todos los días (pero mantener verde para días con eventos)
        for key, label in self.labels_dias.items():
            label_mes, label_año, label_dia = key
            eventos_key = (label_año, label_mes, label_dia)
            
            if key == (mes, año, dia):
                # Este es el día que fue clickeado
                bg_color = "#1e3a5f"  # Color azul oscuro para selección
                fg_color = "white"    # Texto blanco cuando está seleccionado
                font_weight = "bold"
                
                # Actualizar información del día seleccionado
                self.dia_seleccionado = (año, mes, dia)
                self.label_seleccion.config(
                    text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}"
                )
            else:
                # Restaurar colores basados en eventos
                if eventos_key in self.eventos_dias and self.eventos_dias[eventos_key]:
                    bg_color = "#e8f5e9"  # Verde claro para días con eventos
                else:
                    bg_color = "white"
                fg_color = "black"    # ¡IMPORTANTE! Texto siempre negro cuando no está seleccionado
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
    
    def clic_derecho_dia(self, mes, año, dia):
        """Maneja el clic derecho en un día"""
        # Actualizar el día seleccionado
        self.dia_seleccionado = (año, mes, dia)
        self.label_seleccion.config(text=f"Día seleccionado: {dia:02d}/{mes:02d}/{año}")
        
        # Cambiar color del día seleccionado
        self.seleccionar_dia(mes, año, dia)
        
        # Llamar al callback de clic derecho si existe
        if hasattr(self, 'on_right_click_callback'):
            self.on_right_click_callback(año, mes, dia)
            
    def dia_siguiente(self):
        """Avanza al día siguiente del día seleccionado"""
        if not self.dia_seleccionado:
            messagebox.showinfo("Información", "Por favor seleccione un día primero (clic derecho)")
            return
        
        año, mes, dia = self.dia_seleccionado
        
        # Calcular el día siguiente
        from datetime import datetime, timedelta
        try:
            fecha_actual = datetime(año, mes, dia)
            fecha_siguiente = fecha_actual + timedelta(days=1)
            
            nuevo_año = fecha_siguiente.year
            nuevo_mes = fecha_siguiente.month
            nuevo_dia = fecha_siguiente.day
            
            # Verificar si hay eventos en el día actual
            key = (año, mes, dia)
            tiene_eventos = key in self.eventos_dias and self.eventos_dias[key]
            
            if tiene_eventos:
                # Llamar al callback para manejar eventos (se implementará en main.py)
                if hasattr(self, 'on_dia_siguiente_con_eventos_callback'):
                    self.on_dia_siguiente_con_eventos_callback(año, mes, dia, self.eventos_dias[key])
                else:
                    messagebox.showinfo("Eventos", 
                                    f"El día {dia:02d}/{mes:02d}/{año} tiene eventos.\n"
                                    f"Seleccionando día siguiente: {nuevo_dia:02d}/{nuevo_mes:02d}/{nuevo_año}")
            else:
                # Solo avanzar al día siguiente
                messagebox.showinfo("Día Siguiente", 
                                f"Avanzando al día siguiente:\n"
                                f"{dia:02d}/{mes:02d}/{año} → {nuevo_dia:02d}/{nuevo_mes:02d}/{nuevo_año}")
            
            # Verificar si el nuevo día está en el mes actual mostrado
            if nuevo_mes == self.mes_actual and nuevo_año == self.año_actual:
                # Seleccionar el nuevo día
                self.dia_seleccionado = (nuevo_año, nuevo_mes, nuevo_dia)
                self.label_seleccion.config(
                    text=f"Día seleccionado: {nuevo_dia:02d}/{nuevo_mes:02d}/{nuevo_año}"
                )
                self.seleccionar_dia(nuevo_mes, nuevo_año, nuevo_dia)
            else:
                # Cambiar al mes del día siguiente
                self.mes_actual = nuevo_mes
                self.año_actual = nuevo_año
                self.combo_mes.set(month_name[nuevo_mes])
                self.combo_año.set(nuevo_año)
                self.mostrar_calendario(nuevo_mes, nuevo_año)
                self.dia_seleccionado = (nuevo_año, nuevo_mes, nuevo_dia)
                self.label_seleccion.config(
                    text=f"Día seleccionado: {nuevo_dia:02d}/{nuevo_mes:02d}/{nuevo_año}"
                )
                
        except ValueError as e:
            messagebox.showerror("Error", f"No se puede calcular el día siguiente: {e}")