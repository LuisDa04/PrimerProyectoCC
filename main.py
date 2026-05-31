import tkinter as tk
from tkinter import messagebox
from calendario import CalendarioBasico
from window import VentanaDetalle
from window2 import VentanaEliminarEventos
from database import DatabaseManager
from datetime import datetime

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
            eventos_iniciales=eventos_iniciales,
            on_month_change_callback=self.cargar_eventos_mes 
        )
        
        # Asignar callback para día siguiente con eventos
        self.calendario.on_dia_siguiente_con_eventos_callback = self.on_dia_siguiente_con_eventos
        
        # Crear menú
        self.crear_menu()
        
        # Iniciar el bucle principal
        self.root.mainloop()
        
    @staticmethod
    def _convertir_eventos_mes_a_dict(eventos_mes, año, mes):
        nuevos_eventos = {}
        for dia, eventos in eventos_mes.items():
            nuevos_eventos[(año, mes, dia)] = eventos
        return nuevos_eventos

    def cargar_eventos_mes(self, mes, año):
        eventos_mes = self.db_manager.obtener_eventos_mes(año, mes)
        self.calendario.eventos_dias = self._convertir_eventos_mes_a_dict(eventos_mes, año, mes)
        self.calendario.mostrar_calendario(mes, año)
        
    def crear_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        menu_archivo = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Ver Estadísticas", command=self.mostrar_estadisticas)
        menu_archivo.add_command(label="Salir", command=self.root.quit)
    
    def cargar_eventos_desde_db(self):
        hoy = datetime.now()
        año_actual = hoy.year
        mes_actual = hoy.month
        eventos_mes = self.db_manager.obtener_eventos_mes(año_actual, mes_actual)
        return self._convertir_eventos_mes_a_dict(eventos_mes, año_actual, mes_actual)
    
    def on_doble_click_dia(self, año, mes, dia):
        print(f"Doble clic en: {dia:02d}/{mes:02d}/{año}")
        
        # Crear ventana emergente
        ventana = VentanaDetalle(self.root, año, mes, dia, self.db_manager)
        
        # Esperar a que se cierre la ventana
        self.root.wait_window(ventana.ventana)
        
        # Obtener el evento guardado si existe
        if hasattr(ventana, 'evento_guardado'):
            self.guardar_evento(año, mes, dia, ventana.evento_guardado)
    
    def on_dia_siguiente_con_eventos(self, año, mes, dia, eventos):
        """Callback cuando se presiona 'Día Siguiente' y el día tiene eventos"""
        print(f"Día {dia:02d}/{mes:02d}/{año} tiene {len(eventos)} evento(s)")
        
        # Mostrar ventana para eliminar eventos
        ventana = VentanaEliminarEventos(
            self.root, año, mes, dia, eventos, self.db_manager,
            self.eliminar_eventos_callback
        )
    
    def eliminar_eventos_callback(self, año, mes, dia, ids_eventos):
        if not ids_eventos:
            return
        # Eliminar de la base de datos
        self.db_manager.eliminar_eventos_por_ids(ids_eventos)
        # Eliminar de la estructura en memoria del calendario
        key = (año, mes, dia)
        if key in self.calendario.eventos_dias:
            # Filtrar los eventos que no tienen ID en la lista de eliminados
            nuevos_eventos = [e for e in self.calendario.eventos_dias[key] if e.get("id") not in ids_eventos]
            if nuevos_eventos:
                self.calendario.eventos_dias[key] = nuevos_eventos
            else:
                del self.calendario.eventos_dias[key]
            # Actualizar color si el día está visible
            if (self.calendario.mes_actual == mes and self.calendario.año_actual == año):
                self.calendario.actualizar_color_dia(año, mes, dia)
        # Si el día no está visible no es necesario actualizar la vista
        messagebox.showinfo("Eventos Eliminados", f"Se eliminaron {len(ids_eventos)} evento(s).")
                
    def guardar_evento(self, año, mes, dia, datos_evento):
        # Guardar en la base de datos
        evento_id = self.db_manager.guardar_evento(año, mes, dia, datos_evento)
        
        if evento_id:
            datos_evento["id"] = evento_id 
            # Agregar el evento al calendario en memoria
            self.calendario.agregar_evento_dia(año, mes, dia, datos_evento)
            
            print(f"\n✓ Evento guardado en base de datos (ID: {evento_id}) para {dia:02d}/{mes:02d}/{año}:")
            for key, value in datos_evento.items():
                if isinstance(value, list):
                    print(f"  {key}: {', '.join(value)}")
                else:
                    print(f"  {key}: {value}")
            print("-" * 50)

    
    def mostrar_estadisticas(self):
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
    AplicacionPrincipal()

if __name__ == "__main__":
    main()