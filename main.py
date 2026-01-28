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
        
        # Crear ventana emergente
        ventana = VentanaDetalle(self.root, año, mes, dia)

def main():
    app = AplicacionPrincipal()

if __name__ == "__main__":
    main()