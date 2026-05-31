import tkinter as tk

def centrar_ventana(ventana, parent):
    ventana.update_idletasks()
    width = ventana.winfo_width()
    height = ventana.winfo_height()
    parent_x = parent.winfo_x()
    parent_y = parent.winfo_y()
    parent_width = parent.winfo_width()
    parent_height = parent.winfo_height()
    x = parent_x + (parent_width - width) // 2
    y = parent_y + (parent_height - height) // 2
    ventana.geometry(f"{width}x{height}+{x}+{y}")

def crear_frame_scrollable(parent):
    frame_principal = tk.Frame(parent)
    canvas = tk.Canvas(frame_principal)
    scrollbar = tk.Scrollbar(frame_principal, orient="vertical", command=canvas.yview)
    frame_scrollable = tk.Frame(canvas)
    frame_scrollable.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=frame_scrollable, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return frame_principal, frame_scrollable
