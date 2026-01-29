import tkinter as tk
from tkinter import messagebox
from calendario import CalendarioBasico
from window import VentanaDetalle
from window2 import VentanaEliminarEventos
from database import DatabaseManager
from datetime import datetime, timedelta

class AplicacionPrincipal:
    def __init__(self):
        # Crear ventana principal
        self.root = tk.Tk()
        
        # Inicializar base de datos
        self.db_manager = DatabaseManager()
        
        # Cargar eventos existentes desde la base de datos
        eventos_iniciales = self.cargar_eventos_desde_db()
        
        # Crear instancia del calendario con callbacks
        self.calendario = CalendarioBasico(
            self.root, 
            on_double_click_callback=self.on_doble_click_dia,
            on_right_click_callback=self.on_clic_derecho_dia,
            eventos_iniciales=eventos_iniciales
        )
        
        # Asignar callback para día siguiente con eventos
        self.calendario.on_dia_siguiente_con_eventos_callback = self.on_dia_siguiente_con_eventos
        
        # Crear menú
        self.crear_menu()
        
        # Iniciar el bucle principal
        self.root.mainloop()
    
    def crear_menu(self):
        """Crea un menú para exportar datos y ver estadísticas"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        menu_archivo = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        
        menu_archivo.add_command(label="Exportar a CSV", command=self.exportar_a_csv)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Ver Estadísticas", command=self.mostrar_estadisticas)
        menu_archivo.add_command(label="Salir", command=self.root.quit)
    
    def cargar_eventos_desde_db(self):
        """Carga todos los eventos desde la base de datos"""
        # Obtener el mes y año actual
        hoy = datetime.now()
        año_actual = hoy.year
        mes_actual = hoy.month
        
        # Cargar eventos del mes actual
        eventos_mes = self.db_manager.obtener_eventos_mes(año_actual, mes_actual)
        
        # Estructura para el calendario
        eventos_calendario = {}
        for dia, eventos in eventos_mes.items():
            key = (año_actual, mes_actual, dia)
            eventos_calendario[key] = eventos
        
        return eventos_calendario
    
    def on_doble_click_dia(self, año, mes, dia):
        """Callback para manejar doble clic en un día del calendario"""
        print(f"Doble clic en: {dia:02d}/{mes:02d}/{año}")
        
        # Obtener eventos existentes para este día desde la base de datos
        eventos_existentes = self.db_manager.obtener_eventos_dia(año, mes, dia)
        
        # Crear ventana emergente
        ventana = VentanaDetalle(self.root, año, mes, dia, self.db_manager)
        
        # Esperar a que se cierre la ventana
        self.root.wait_window(ventana.ventana)
        
        # Obtener el evento guardado si existe
        if hasattr(ventana, 'evento_guardado'):
            self.guardar_evento(año, mes, dia, ventana.evento_guardado)
    
    def on_clic_derecho_dia(self, año, mes, dia):
        """Callback para manejar clic derecho en un día del calendario"""
        print(f"Clic derecho en: {dia:02d}/{mes:02d}/{año}")
        # Aquí podrías agregar más funcionalidades si necesitas
    
    def on_dia_siguiente_con_eventos(self, año, mes, dia, eventos):
        """Callback cuando se presiona 'Día Siguiente' y el día tiene eventos"""
        print(f"Día {dia:02d}/{mes:02d}/{año} tiene {len(eventos)} evento(s)")
        
        # Mostrar ventana para eliminar eventos
        ventana = VentanaEliminarEventos(
            self.root, año, mes, dia, eventos, self.db_manager,
            self.eliminar_eventos_callback
        )
    
    def eliminar_eventos_callback(self, año, mes, dia, indices_eventos):
        """Callback cuando se eliminan eventos"""
        print(f"Eliminando {len(indices_eventos)} evento(s) de {dia:02d}/{mes:02d}/{año}")
        
        # Aquí deberías implementar la lógica para eliminar de la base de datos
        # Por ahora solo actualizamos el calendario en memoria
        
        # Obtener eventos actuales
        key = (año, mes, dia)
        if key in self.calendario.eventos_dias:
            # Crear nueva lista sin los eventos eliminados
            nuevos_eventos = []
            for i, evento in enumerate(self.calendario.eventos_dias[key]):
                if i not in indices_eventos:
                    nuevos_eventos.append(evento)
            
            # Actualizar eventos
            if nuevos_eventos:
                self.calendario.eventos_dias[key] = nuevos_eventos
            else:
                del self.calendario.eventos_dias[key]
            
            # Actualizar color del día
            self.calendario.actualizar_color_dia(año, mes, dia)
        
        # Mostrar mensaje
        messagebox.showinfo("Eventos Eliminados", 
                          f"Se eliminaron {len(indices_eventos)} evento(s) correctamente.")
    
    def guardar_evento(self, año, mes, dia, datos_evento):
        """Callback para guardar un evento"""
        # Guardar en la base de datos
        evento_id = self.db_manager.guardar_evento(año, mes, dia, datos_evento)
        
        if evento_id:
            # Agregar el evento al calendario en memoria
            self.calendario.agregar_evento_dia(año, mes, dia, datos_evento)
            
            # Mostrar confirmación
            print(f"\n✓ Evento guardado en base de datos (ID: {evento_id}) para {dia:02d}/{mes:02d}/{año}:")
            for key, value in datos_evento.items():
                if isinstance(value, list):
                    print(f"  {key}: {', '.join(value)}")
                else:
                    print(f"  {key}: {value}")
            print("-" * 50)
    
    def exportar_a_csv(self):
        """Exporta los datos a CSV"""
        archivo = self.db_manager.exportar_a_csv()
        messagebox.showinfo("Exportación Completada", 
                          f"Datos exportados a: {archivo}")
    
    def mostrar_estadisticas(self):
        """Muestra estadísticas de uso"""
        stats = self.db_manager.obtener_estadisticas()
        
        mensaje = f"Estadísticas del Sistema:\n\n"
        mensaje += f"Total de eventos: {stats['total_eventos']}\n\n"
        mensaje += "Eventos por tipo:\n"
        for tipo, cantidad in stats['eventos_por_tipo'].items():
            mensaje += f"  • {tipo}: {cantidad}\n"
        
        mensaje += "\nDoctores más ocupados:\n"
        for doctor, cantidad in stats['doctores_ocupados']:
            if doctor:
                mensaje += f"  • {doctor}: {cantidad} eventos\n"
        
        messagebox.showinfo("Estadísticas", mensaje)

def main():
    app = AplicacionPrincipal()

if __name__ == "__main__":
    main()