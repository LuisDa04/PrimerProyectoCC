"""
Punto de entrada del Gestor de Eventos Hospitalarios.

Inicializa la ventana principal, la base de datos, el menú y
el calendario interactivo.  Coordina la comunicación entre todos
los componentes (creación, eliminación, búsqueda de huecos,
exportación/importación JSON, estadísticas y agenda de recursos).
"""

import tkinter as tk
from tkinter import messagebox, filedialog
from calendario import CalendarioBasico
from window import VentanaDetalle
from window2 import VentanaEliminarEventos
from resource_view import VentanaAgendaRecurso
from database import DatabaseManager
from json_handler import exportar_a_json, importar_desde_json
from datetime import datetime


class AplicacionPrincipal:
    """Orquestador principal de la aplicación."""

    def __init__(self):
        self.root = tk.Tk()
        self.db_manager = DatabaseManager()

        eventos_iniciales = self._cargar_eventos_desde_db()

        self.calendario = CalendarioBasico(
            self.root,
            on_double_click_callback=self._on_doble_click_dia,
            eventos_iniciales=eventos_iniciales,
            on_month_change_callback=self._cargar_eventos_mes,
        )
        self.calendario.on_dia_siguiente_con_eventos_callback = (
            self._on_dia_siguiente_con_eventos
        )

        self._crear_menu()
        self.root.mainloop()

    # ── Conversión de datos ────────────────────────────────────────────

    @staticmethod
    def _convertir_eventos_mes_a_dict(eventos_mes, año, mes):
        """Convierte {dia: [eventos]} del mes en {(año, mes, dia): [eventos]}."""
        return {(año, mes, dia): evs for dia, evs in eventos_mes.items()}

    def _cargar_eventos_mes(self, mes, año):
        """Callback al cambiar de mes: recarga los eventos desde la BD."""
        eventos_mes = self.db_manager.obtener_eventos_mes(año, mes)
        self.calendario.eventos_dias = self._convertir_eventos_mes_a_dict(
            eventos_mes, año, mes
        )
        self.calendario.mostrar_calendario(mes, año)

    def _cargar_eventos_desde_db(self):
        """Carga los eventos del mes actual desde la BD."""
        hoy = datetime.now()
        eventos_mes = self.db_manager.obtener_eventos_mes(hoy.year, hoy.month)
        return self._convertir_eventos_mes_a_dict(eventos_mes, hoy.year, hoy.month)

    # ── Menú ───────────────────────────────────────────────────────────

    def _crear_menu(self):
        """Construye la barra de menú superior."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        menu_archivo = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        menu_archivo.add_command(
            label="Exportar a JSON...", command=self._exportar_json
        )
        menu_archivo.add_command(
            label="Importar desde JSON...", command=self._importar_json
        )
        menu_archivo.add_separator()
        menu_archivo.add_command(
            label="Ver Estadísticas", command=self._mostrar_estadisticas
        )
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.root.quit)

        menu_ver = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ver", menu=menu_ver)
        menu_ver.add_command(
            label="Agenda del Recurso", command=self._abrir_agenda_recurso
        )

    # ── Acciones del menú ──────────────────────────────────────────────

    def _exportar_json(self):
        """Exporta la BD a un archivo JSON seleccionado por el usuario."""
        ruta = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            title="Exportar a JSON",
        )
        if not ruta:
            return
        try:
            exportar_a_json(ruta, self.db_manager)
            messagebox.showinfo("Exportar", f"Datos exportados correctamente a:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {e}")

    def _importar_json(self):
        """Importa datos desde un archivo JSON seleccionado por el usuario."""
        ruta = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json")],
            title="Importar desde JSON",
        )
        if not ruta:
            return
        exito, msg = importar_desde_json(ruta, self.db_manager)
        if exito:
            messagebox.showinfo("Importar", msg)
            # Recargar el mes actual
            hoy = datetime.now()
            self._cargar_eventos_mes(hoy.month, hoy.year)
        else:
            messagebox.showerror("Error", msg)

    def _abrir_agenda_recurso(self):
        """Abre la ventana de agenda de un recurso."""
        VentanaAgendaRecurso(self.root, self.db_manager)

    def _mostrar_estadisticas(self):
        """Muestra un resumen estadístico de los eventos."""
        stats = self.db_manager.obtener_estadisticas()
        msg = "Estadísticas del Sistema\n\n"
        msg += f"Total de eventos: {stats['total_eventos']}\n\n"
        msg += "Eventos por tipo:\n"
        for tipo, cant in stats["eventos_por_tipo"].items():
            msg += f"  • {tipo}: {cant}\n"
        msg += "\nDoctores más ocupados:\n"
        for doc, cant in stats["doctores_ocupados"]:
            if doc:
                msg += f"  • {doc}: {cant} eventos\n"
        messagebox.showinfo("Estadísticas", msg)

    # ── Callbacks del calendario ───────────────────────────────────────

    def _on_doble_click_dia(self, año, mes, dia):
        """Abre la ventana de creación de evento al hacer doble clic."""
        ventana = VentanaDetalle(self.root, año, mes, dia, self.db_manager)
        self.root.wait_window(ventana.ventana)
        if hasattr(ventana, "evento_guardado"):
            self._guardar_evento(año, mes, dia, ventana.evento_guardado)

    def _on_dia_siguiente_con_eventos(self, año, mes, dia, eventos):
        """Abre la ventana de eliminación si hay eventos en el día."""
        VentanaEliminarEventos(
            self.root,
            año, mes, dia, eventos,
            self.db_manager,
            self._eliminar_eventos_callback,
        )

    def _eliminar_eventos_callback(self, año, mes, dia, ids_eventos):
        """Callback tras eliminar eventos: borra de BD y actualiza vista."""
        if not ids_eventos:
            return
        self.db_manager.eliminar_eventos_por_ids(ids_eventos)
        key = (año, mes, dia)
        if key in self.calendario.eventos_dias:
            self.calendario.eventos_dias[key] = [
                e for e in self.calendario.eventos_dias[key]
                if e.get("id") not in ids_eventos
            ]
            if not self.calendario.eventos_dias[key]:
                del self.calendario.eventos_dias[key]
            if (
                self.calendario.mes_actual == mes
                and self.calendario.año_actual == año
            ):
                self.calendario.actualizar_color_dia(año, mes, dia)
        messagebox.showinfo(
            "Eventos Eliminados",
            f"Se eliminaron {len(ids_eventos)} evento(s).",
        )

    def _guardar_evento(self, año, mes, dia, datos_evento):
        """Guarda un evento en la BD y lo añade al calendario."""
        evento_id = self.db_manager.guardar_evento(año, mes, dia, datos_evento)
        if evento_id:
            datos_evento["id"] = evento_id
            self.calendario.agregar_evento_dia(año, mes, dia, datos_evento)


def main():
    """Punto de entrada."""
    AplicacionPrincipal()


if __name__ == "__main__":
    main()
