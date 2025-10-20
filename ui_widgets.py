# ui_widgets.py
import tkinter as tk
from tkinter import ttk, simpledialog
import pandas as pd # Necesario para la lógica de visualización del Treeview

class UIManager:
    """Gestiona la creación y actualización de la interfaz de usuario principal (Tkinter)."""
    def __init__(self, app):
        self.app = app
        self.master = app.master
        self.tree = None
        self.rename_btn = None
        self.split_btn = None
        self.combine_btn = None
        self.merge_btn = None
        self.save_btn = None

    def create_main_widgets(self):
        """Crea el frame principal y todos los botones de control."""
        control_frame = ttk.Frame(self.master)
        control_frame.pack(pady=10, fill='x', padx=10)

        # Botones de Operación - Delegan la acción a la clase Dialogs o DataProcessor
        ttk.Button(control_frame, text="Cargar CSV/TXT Principal", command=self.app.data_processor._load_data_dialog).pack(side=tk.LEFT, padx=5)
        
        self.rename_btn = ttk.Button(control_frame, text="Renombrar Columna", command=self.app.dialogs._open_rename_dialog_manual, state=tk.DISABLED)
        self.rename_btn.pack(side=tk.LEFT, padx=5)
        
        self.split_btn = ttk.Button(control_frame, text="Separar Valores (Split)", command=self.app.dialogs._open_split_dialog_manual, state=tk.DISABLED)
        self.split_btn.pack(side=tk.LEFT, padx=5)
        
        self.combine_btn = ttk.Button(control_frame, text="Unir Columnas", command=self.app.dialogs._open_combine_dialog, state=tk.DISABLED)
        self.combine_btn.pack(side=tk.LEFT, padx=5)
        
        self.merge_btn = ttk.Button(control_frame, text="Merge (Búsqueda Relativa)", command=self.app.dialogs._open_relative_search_dialog, state=tk.DISABLED)
        self.merge_btn.pack(side=tk.LEFT, padx=5)
        
        # Menú de Guardar
        self.save_btn = ttk.Menubutton(control_frame, text="Guardar Archivo ▼", state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, padx=5)
        save_menu = tk.Menu(self.save_btn, tearoff=0)
        save_menu.add_command(label="1. Guardar como CSV (.csv)", command=lambda: self.app.data_processor._save_file('csv'))
        save_menu.add_command(label="2. Guardar como Excel (.xlsx)", command=lambda: self.app.data_processor._save_file('excel'))
        save_menu.add_separator()
        save_menu.add_command(label="3. Guardar en formato ODB (.xlsx)", command=lambda: self.app.data_processor._save_file('odb'))
        self.save_btn.config(menu=save_menu)

        # Configuración de la tabla de visualización (Treeview)
        table_frame = ttk.Frame(self.master)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        tree_scroll_y = ttk.Scrollbar(table_frame, orient="vertical")
        tree_scroll_x = ttk.Scrollbar(table_frame, orient="horizontal")
        self.tree = ttk.Treeview(table_frame, yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
        
        tree_scroll_y.config(command=self.tree.yview)
        tree_scroll_x.config(command=self.tree.xview)
        tree_scroll_y.pack(side="right", fill="y")
        tree_scroll_x.pack(side="bottom", fill="x")
        self.tree.pack(fill='both', expand=True)
        
        # Bindings
        self.tree.bind("<Double-1>", self._on_double_click_header)
        self.tree.bind("<Button-3>", self._on_right_click_header)

    def _update_control_states(self):
        """Habilita/deshabilita botones de operación si hay un DF cargado."""
        state = tk.NORMAL if self.app.df is not None else tk.DISABLED
        self.rename_btn.config(state=state)
        self.split_btn.config(state=state)
        self.combine_btn.config(state=state)
        self.merge_btn.config(state=state)
        self.save_btn.config(state=state)

    def _update_treeview(self):
        """Actualiza la visualización de la tabla (Treeview) con los datos del DF."""
        if self.app.df is None: return
        
        self.tree.delete(*self.tree.get_children())
        
        self.tree["column"] = list(self.app.df.columns)
        self.tree["show"] = "headings"
        for col in self.app.df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor='center')

        # Insertar solo las primeras 100 filas
        df_display = self.app.df.fillna('').astype(str).head(100) 
        df_rows = df_display.to_numpy().tolist()
        
        for row in df_rows:
            self.tree.insert("", "end", values=row)
            
        self.master.title(f"CSV Editor Avanzado 📊 - {self.app.filepath.split('/')[-1] if self.app.filepath else 'Sin Archivo'}")
        
    # --- Eventos de UI (Manejo de Clicks y Menús) ---
    def _on_double_click_header(self, event):
        """Maneja el doble clic en el encabezado (llama al diálogo de renombrar)."""
        if self.app.df is None: return
        region = self.tree.identify_region(event.x, event.y)
        if region == "heading":
            column_id = self.tree.identify_column(event.x)
            col_index = int(column_id.replace('#', '')) - 1
            current_columns = list(self.app.df.columns)
            if 0 <= col_index < len(current_columns):
                col_name_to_rename = current_columns[col_index]
                # Delega al diálogo
                self.app.dialogs._open_rename_dialog_contextual(col_name_to_rename) 

    def _on_right_click_header(self, event):
        """Maneja el clic derecho en el encabezado (Menú Contextual)."""
        if self.app.df is None: return
        region = self.tree.identify_region(event.x, event.y)
        
        if region == "heading":
            column_id = self.tree.identify_column(event.x)
            col_index = int(column_id.replace('#', '')) - 1
            current_columns = list(self.app.df.columns)
            
            if 0 <= col_index < len(current_columns):
                col_name = current_columns[col_index]
                
                menu = tk.Menu(self.master, tearoff=0)
                # Opciones específicas (delegan a dialogs)
                menu.add_command(label=f"✂️ Separar Valores", command=lambda: self.app.dialogs._open_split_dialog_contextual(col_name))
                menu.add_command(label=f"🧼 Limpiar/Eliminar Carácter", command=lambda: self.app.dialogs._open_remove_char_dialog_contextual(col_name))
                menu.add_separator()
                # Opciones generales (delegan a dialogs)
                menu.add_command(label=f"🔄 Unir Columnas (Varias)", command=self.app.dialogs._open_combine_dialog)
                menu.add_command(label=f"🔎 Merge (Búsqueda Relativa)", command=self.app.dialogs._open_relative_search_dialog)
                menu.add_separator()
                # Opción de eliminación (delega a dialogs)
                menu.add_command(label=f"❌ Eliminar columna '{col_name}'", command=lambda: self.app.dialogs._confirm_delete_column(col_name))
                
                try:
                    menu.tk_popup(event.x_root, event.y_root)
                finally:
                    menu.grab_release()