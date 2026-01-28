import tkinter as tk
from calendario import CalendarioBasico
from window import VentanaDetalle

class AplicacionPrincipal:
    def __init__(self):
        # Crear ventana principal
        self.root = tk.Tk()
        
        # Crear instancia del calendario con callback para doble clic
        self.calendario = CalendarioBasico(self.root, self.on_doble_click_dia)
        
        # Iniciar el bucle principal de tkinter
        self.root.mainloop()
    
    def on_doble_click_dia(self, año, mes, dia):
        """Callback para manejar doble clic en un día del calendario"""
        print(f"Doble clic en: {dia:02d}/{mes:02d}/{año}")
        
        # Obtener eventos existentes para este día desde el calendario
        eventos_existentes = self.calendario.obtener_eventos_por_dia(año, mes, dia)
        
        print(f"Eventos existentes en este día: {len(eventos_existentes)}")
        for i, evento in enumerate(eventos_existentes, 1):
            print(f"  Evento {i}: {evento.get('evento', 'Sin nombre')}")
        
        # Crear ventana emergente con los eventos existentes
        ventana = VentanaDetalle(self.root, año, mes, dia, eventos_existentes)
        
        # Esperar a que se cierre la ventana
        self.root.wait_window(ventana.ventana)
        
        # Obtener el evento guardado si existe
        if hasattr(ventana, 'evento_guardado'):
            self.guardar_evento(año, mes, dia, ventana.evento_guardado)
    
    def obtener_eventos_dia(self, año, mes, dia):
        """Obtiene los eventos existentes para un día específico"""
        # Usar el método del calendario
        return self.calendario.obtener_eventos_por_dia(año, mes, dia)
    
    def guardar_evento(self, año, mes, dia, datos_evento):
        """Callback para guardar un evento"""
        # Agregar el evento al calendario
        self.calendario.agregar_evento_dia(año, mes, dia, datos_evento)
        
        # Mostrar confirmación
        print(f"\n✓ Evento guardado para {dia:02d}/{mes:02d}/{año}:")
        for key, value in datos_evento.items():
            if isinstance(value, list):
                print(f"  {key}: {', '.join(value)}")
            else:
                print(f"  {key}: {value}")
        print("-" * 50)
        
        # Actualizar el color del día en el calendario
        self.calendario.actualizar_color_dia(año, mes, dia)

def main():
    app = AplicacionPrincipal()

if __name__ == "__main__":
    main()