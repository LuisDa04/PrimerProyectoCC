"""
Utilidades compartidas para las ventanas de la aplicación.

Incluye:
    - centrar_ventana: posiciona una ventana Toplevel centrada
      respecto a su ventana padre.
    - crear_frame_scrollable: construye un área con scrollbar
      vertical para contenido dinámico.
"""

import tkinter as tk


def centrar_ventana(ventana, parent):
    """
    Centra *ventana* (Toplevel) respecto a *parent* (Tk/Toplevel).
    """
    ventana.update_idletasks()
    w = ventana.winfo_width()
    h = ventana.winfo_height()
    px = parent.winfo_x()
    py = parent.winfo_y()
    pw = parent.winfo_width()
    ph = parent.winfo_height()
    ventana.geometry(f"{w}x{h}+{px + (pw - w) // 2}+{py + (ph - h) // 2}")


def crear_frame_scrollable(parent):
    """
    Retorna (frame_principal, frame_scrollable) donde el segundo
    es un área con scrollbar vertical dentro del primero.
    El contenido se expande para llenar el ancho disponible.
    """
    frame = tk.Frame(parent)
    canvas = tk.Canvas(frame, highlightthickness=0)
    scroll = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas)

    inner_id = canvas.create_window((0, 0), window=scrollable, anchor="nw")

    def _configurar_scrollregion(_=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _redimensionar_contenido(event):
        canvas.itemconfig(inner_id, width=event.width)

    scrollable.bind("<Configure>", _configurar_scrollregion)
    canvas.bind("<Configure>", _redimensionar_contenido)

    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return frame, scrollable
