# main_app.py
import tkinter as tk
from tkinter import messagebox
import pandas as pd # Se mantiene la importación aunque no se use directamente, para consistencia.
from ui_widgets import UIManager
from data_logic import DataProcessor
from dialogs import Dialogs

class CSVEditorApp:
    """Clase principal que inicializa y coordina los componentes de la aplicación."""
    def __init__(self, master):
        self.master = master
        master.title("CSV Editor Avanzado 📊")
        master.geometry("1000x600")
        
        # Estado principal
        self.df = None
        self.filepath = None
        self.secondary_df = None
        self.search_window = None # Referencia a la ventana Toplevel del Merge

        # Inicialización de Clases de Componentes
        self.data_processor = DataProcessor(self)
        self.dialogs = Dialogs(self)
        self.ui_manager = UIManager(self)
        
        # Iniciar la UI
        self.ui_manager.create_main_widgets()
        
    # --- Métodos de Interfaz Centralizados (Proxies) ---
    def update_treeview(self):
        """Proxy para actualizar la tabla de visualización (Treeview)."""
        self.ui_manager._update_treeview()
        
    def update_control_states(self):
        """Proxy para habilitar/deshabilitar botones de control."""
        self.ui_manager._update_control_states()
        
    def show_info(self, title, message):
        """Proxy para mostrar messagebox.showinfo."""
        messagebox.showinfo(title, message)
        
    def show_error(self, title, message):
        """Proxy para mostrar messagebox.showerror."""
        messagebox.showerror(title, message)
        
    def show_warning(self, title, message):
        """Proxy para mostrar messagebox.showwarning."""
        messagebox.showwarning(title, message)

if __name__ == "__main__":
    root = tk.Tk()
    app = CSVEditorApp(root)
    root.mainloop()