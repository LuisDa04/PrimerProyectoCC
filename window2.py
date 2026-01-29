import tkinter as tk
from tkinter import ttk, messagebox

class VentanaEliminarEventos:
    def __init__(self, parent, año, mes, dia, eventos, db_manager, eliminar_callback=None):
        """
        Ventana para mostrar y eliminar eventos de un día
        
        Args:
            parent: Ventana padre
            año: Año del día
            mes: Mes del día
            dia: Día del mes
            eventos: Lista de eventos a mostrar
            db_manager: Instancia de DatabaseManager
            eliminar_callback: Callback para notificar eliminación
        """
        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Eliminar Eventos - {dia:02d}/{mes:02d}/{año}")
        self.ventana.geometry("600x500")
        
        # Hacer la ventana modal
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Variables
        self.año = año
        self.mes = mes
        self.dia = dia
        self.eventos = eventos
        self.db_manager = db_manager
        self.eliminar_callback = eliminar_callback
        
        # Lista para mantener checkboxes
        self.checkboxes = []
        self.vars_checkboxes = []
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Centrar la ventana
        self.centrar_ventana(parent)
    
    def crear_interfaz(self):
        # Frame principal
        frame_principal = tk.Frame(self.ventana, padx=20, pady=20)
        frame_principal.pack(fill="both", expand=True)
        
        # Título
        titulo = tk.Label(frame_principal, 
                         text=f"Eventos para {self.dia:02d}/{self.mes:02d}/{self.año}",
                         font=("Arial", 14, "bold"))
        titulo.pack(pady=(0, 10))
        
        # Subtítulo
        subtitulo = tk.Label(frame_principal,
                           text="Seleccione los eventos a eliminar:",
                           font=("Arial", 10))
        subtitulo.pack(pady=(0, 15))
        
        # Frame para lista de eventos con scrollbar
        frame_lista = tk.Frame(frame_principal)
        frame_lista.pack(fill="both", expand=True)
        
        # Canvas para scroll
        canvas = tk.Canvas(frame_lista)
        scrollbar = tk.Scrollbar(frame_lista, orient="vertical", command=canvas.yview)
        
        # Frame scrollable dentro del canvas
        frame_scrollable = tk.Frame(canvas)
        
        # Configurar canvas
        frame_scrollable.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=frame_scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empacar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mostrar eventos con checkboxes
        for i, evento in enumerate(self.eventos):
            var = tk.BooleanVar(value=False)
            self.vars_checkboxes.append(var)
            
            # Frame para cada evento
            frame_evento = tk.Frame(frame_scrollable, relief="groove", borderwidth=1)
            frame_evento.pack(fill="x", pady=5, padx=5)
            
            # Checkbox
            checkbox = tk.Checkbutton(frame_evento, variable=var,
                                    font=("Arial", 10, "bold"))
            checkbox.pack(side="left", padx=10)
            
            # Información del evento
            frame_info = tk.Frame(frame_evento)
            frame_info.pack(side="left", fill="x", expand=True, padx=5, pady=5)
            
            # Tipo de evento
            tk.Label(frame_info, text=f"Evento: {evento.get('evento', 'No especificado')}",
                    font=("Arial", 10, "bold"), anchor="w").pack(fill="x")
            
            # Doctor
            if 'doctor' in evento and evento['doctor']:
                tk.Label(frame_info, text=f"Doctor: {evento['doctor']}",
                        font=("Arial", 9), anchor="w").pack(fill="x")
            
            # Enfermera(s)
            if 'enfermera' in evento and evento['enfermera']:
                tk.Label(frame_info, text=f"Enfermera: {evento['enfermera']}",
                        font=("Arial", 9), anchor="w").pack(fill="x")
            elif 'enfermeras' in evento and evento['enfermeras']:
                tk.Label(frame_info, text=f"Enfermeras: {', '.join(evento['enfermeras'])}",
                        font=("Arial", 9), anchor="w").pack(fill="x")
            
            # Recurso(s)
            if 'recurso' in evento and evento['recurso']:
                tk.Label(frame_info, text=f"Recurso: {evento['recurso']}",
                        font=("Arial", 9), anchor="w").pack(fill="x")
            elif 'recursos' in evento and evento['recursos']:
                tk.Label(frame_info, text=f"Recursos: {', '.join(evento['recursos'])}",
                        font=("Arial", 9), anchor="w").pack(fill="x")
            
            self.checkboxes.append((frame_evento, var))
        
        # Frame para botones
        frame_botones = tk.Frame(frame_principal)
        frame_botones.pack(fill="x", pady=(20, 0))
        
        # Botón para seleccionar todos
        btn_seleccionar_todos = tk.Button(frame_botones, text="Seleccionar Todos",
                                         command=self.seleccionar_todos,
                                         bg="#2196F3", fg="white",
                                         font=("Arial", 10), width=15)
        btn_seleccionar_todos.pack(side="left", padx=5)
        
        # Botón para deseleccionar todos
        btn_deseleccionar_todos = tk.Button(frame_botones, text="Deseleccionar Todos",
                                           command=self.deseleccionar_todos,
                                           bg="#FF9800", fg="white",
                                           font=("Arial", 10), width=15)
        btn_deseleccionar_todos.pack(side="left", padx=5)
        
        # Espaciador
        tk.Frame(frame_botones, width=50).pack(side="left", expand=True)
        
        # Botón para cancelar
        btn_cancelar = tk.Button(frame_botones, text="Cancelar",
                                command=self.ventana.destroy,
                                bg="#f44336", fg="white",
                                font=("Arial", 10), width=10)
        btn_cancelar.pack(side="right", padx=5)
        
        # Botón para eliminar seleccionados
        btn_eliminar = tk.Button(frame_botones, text="Eliminar Seleccionados",
                                command=self.eliminar_seleccionados,
                                bg="#4CAF50", fg="white",
                                font=("Arial", 10), width=15)
        btn_eliminar.pack(side="right", padx=5)
    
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
    
    def seleccionar_todos(self):
        """Selecciona todos los eventos"""
        for var in self.vars_checkboxes:
            var.set(True)
    
    def deseleccionar_todos(self):
        """Deselecciona todos los eventos"""
        for var in self.vars_checkboxes:
            var.set(False)
    
    def eliminar_seleccionados(self):
        """Elimina los eventos seleccionados"""
        # Contar eventos seleccionados
        seleccionados = [i for i, var in enumerate(self.vars_checkboxes) if var.get()]
        
        if not seleccionados:
            messagebox.showwarning("Advertencia", "No hay eventos seleccionados para eliminar")
            return
        
        # Confirmar eliminación
        respuesta = messagebox.askyesno("Confirmar Eliminación",
                                      f"¿Está seguro de eliminar {len(seleccionados)} evento(s)?\n"
                                      "Esta acción no se puede deshacer.")
        
        if not respuesta:
            return
        
        # Obtener eventos seleccionados para eliminar
        eventos_a_eliminar = [self.eventos[i] for i in seleccionados]
        
        # Aquí deberías implementar la lógica para eliminar de la base de datos
        # Por ahora solo notificamos
        for i, evento in enumerate(eventos_a_eliminar, 1):
            print(f"Eliminando evento {i}: {evento.get('evento', 'Sin nombre')}")
        
        # Llamar al callback para notificar eliminación
        if self.eliminar_callback:
            self.eliminar_callback(self.año, self.mes, self.dia, seleccionados)
        
        messagebox.showinfo("Éxito", f"{len(seleccionados)} evento(s) eliminados correctamente")
        
        # Cerrar la ventana
        self.ventana.destroy()