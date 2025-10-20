# dialogs.py
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox

class Dialogs:
    """Gestiona la apertura de todas las ventanas y diálogos de entrada de usuario."""
    def __init__(self, app):
        self.app = app
        self.master = app.master
        # Variables de estado para el diálogo de Merge
        self.main_col_var = None
        self.secondary_col_var = None
        self.result_col_var = None
        self.secondary_col_menu = None
        self.result_col_menu = None

    # --- Diálogos para operaciones simples ---
    
    def _open_rename_dialog_manual(self):
        """Diálogo manual para renombrar columna (botón principal)."""
        if self.app.df is None: return
        current_cols = ', '.join(self.app.df.columns)
        
        column_to_rename = simpledialog.askstring("Renombrar Columna", 
                                                f"Columna(s) actual(es): {current_cols}\n\n"
                                                "Ingrese el nombre de la columna a renombrar:", parent=self.master)
        if not column_to_rename or column_to_rename not in self.app.df.columns: return
        
        self._open_rename_dialog_contextual(column_to_rename)
        
    def _open_rename_dialog_contextual(self, col_name_to_rename):
        """Diálogo para renombrar columna (lógica compartida)."""
        new_name = simpledialog.askstring("Renombrar Columna", 
                                        f"Ingrese el nuevo nombre para '{col_name_to_rename}':", parent=self.master)
        
        if new_name and new_name != col_name_to_rename:
            self.app.data_processor.perform_rename_column(col_name_to_rename, new_name)

    def _open_split_dialog_manual(self):
        """Diálogo manual para separar valores (botón principal)."""
        if self.app.df is None: return
        current_cols = ', '.join(self.app.df.columns)
        
        col_to_split = simpledialog.askstring("Separar Valores", 
                                            f"Columna(s) actual(es): {current_cols}\n\n"
                                            "Ingrese el nombre de la columna cuyos valores desea separar:", parent=self.master)
        
        if not col_to_split or col_to_split not in self.app.df.columns: return
        
        self._open_split_dialog_contextual(col_to_split)

    def _open_split_dialog_contextual(self, col_to_split):
        """Diálogo de split iniciado desde el menú contextual (lógica compartida)."""
        delimiter = simpledialog.askstring("Separar Valores", f"Ingrese el separador a usar en la columna '{col_to_split}' (ej: ','):", parent=self.master)
        if delimiter: self.app.data_processor.perform_split_operation(col_to_split, delimiter)

    def _open_remove_char_dialog_contextual(self, col_name):
        """Diálogo de limpieza de caracteres."""
        char_to_remove = simpledialog.askstring("Limpiar Carácter", f"Ingrese el carácter a ELIMINAR de la columna '{col_name}':", parent=self.master)
        if char_to_remove is not None and char_to_remove != "":
            self.app.data_processor.perform_remove_specific_character(col_name, char_to_remove)

    def _confirm_delete_column(self, col_name):
        """Pide confirmación antes de eliminar."""
        response = messagebox.askyesno("Confirmar Eliminación", 
                                        f"¿Está seguro de que desea ELIMINAR permanentemente la columna '{col_name}'?",
                                        icon=messagebox.WARNING)
        if response:
            self.app.data_processor.perform_delete_column(col_name)

    # --- Diálogos de Operaciones Múltiples ---
    
    def _open_combine_dialog(self):
        """Diálogo para seleccionar columnas a unir, delimitador y nombre de columna."""
        if self.app.df is None:
            messagebox.showwarning("Advertencia", "Debe cargar un CSV principal primero.")
            return

        current_cols = list(self.app.df.columns)
        
        columns_to_combine_str = simpledialog.askstring(
            "Unir Columnas", 
            f"Columnas disponibles: {', '.join(current_cols)}\n\n"
            "Ingrese los nombres de las columnas a unir, separados por coma (ej: Col1,Col2,Col3):", 
            parent=self.master
        )

        if not columns_to_combine_str: return

        columns_to_combine = [col.strip() for col in columns_to_combine_str.split(',') if col.strip()]
        invalid_cols = [col for col in columns_to_combine if col not in current_cols]
        if invalid_cols:
            messagebox.showerror("Error de Columna", f"Las columnas no encontradas son:\n{', '.join(invalid_cols)}")
            return
        if len(columns_to_combine) < 2:
            messagebox.showerror("Error", "Debe seleccionar al menos dos columnas para unir.")
            return

        join_delimiter = simpledialog.askstring("Delimitador de Unión", "Ingrese el separador de unión (ej: ' - '):", initialvalue=' ', parent=self.master)
        if join_delimiter is None: return
            
        new_col_name = simpledialog.askstring("Nombre Nueva Columna", "Ingrese el nombre para la NUEVA columna de valores unidos:", initialvalue='Valores_Unidos', parent=self.master)
        if not new_col_name: return

        self.app.data_processor.perform_combine_operation(columns_to_combine, join_delimiter, new_col_name)

    def _open_relative_search_dialog(self):
        """Abre la ventana Toplevel para la operación de Merge/Búsqueda Relativa."""
        if self.app.df is None: return

        self.app.secondary_df = None
        
        self.app.search_window = tk.Toplevel(self.master)
        self.app.search_window.title("Merge por Búsqueda Relativa")
        self.app.search_window.geometry("450x330") 
        self.app.search_window.transient(self.master)
        self.app.search_window.grab_set()

        frame = ttk.Frame(self.app.search_window, padding="10")
        frame.pack(fill='both', expand=True)

        # Variables de estado (Se redefinen para que existan en el ámbito de la clase Dialogs)
        main_cols = list(self.app.df.columns)
        self.main_col_var = tk.StringVar(self.app.search_window)
        self.secondary_col_var = tk.StringVar(self.app.search_window)
        self.result_col_var = tk.StringVar(self.app.search_window)
        
        # 1. Cargar Secundario
        ttk.Label(frame, text="1. CSV de Búsqueda:").grid(row=0, column=0, sticky='w', pady=5)
        secondary_path_label = ttk.Label(frame, text="No cargado")
        secondary_path_label.grid(row=1, column=0, sticky='ew', padx=5)
        
        # 2. Columna Principal
        ttk.Label(frame, text="2. Columna PRINCIPAL (Valor a Buscar):").grid(row=2, column=0, sticky='w', pady=5)
        main_col_menu = ttk.Combobox(frame, textvariable=self.main_col_var, values=main_cols, state='readonly')
        main_col_menu.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5)
        if main_cols: self.main_col_var.set(main_cols[0])

        # 3. Columna Secundaria de Búsqueda
        ttk.Label(frame, text="3. Columna de Búsqueda (CSV Secundario):").grid(row=4, column=0, sticky='w', pady=5)
        self.secondary_col_menu = ttk.Combobox(frame, textvariable=self.secondary_col_var, state='disabled')
        self.secondary_col_menu.grid(row=5, column=0, columnspan=2, sticky='ew', padx=5)

        # 4. Columna de Resultado
        ttk.Label(frame, text="4. Columna a obtener (del CSV Secundario):").grid(row=6, column=0, sticky='w', pady=5)
        self.result_col_menu = ttk.Combobox(frame, textvariable=self.result_col_var, state='disabled')
        self.result_col_menu.grid(row=7, column=0, columnspan=2, sticky='ew', padx=5)
        
        # Botón Cargar (Llama al DataProcessor, pasándole los widgets necesarios)
        ttk.Button(frame, text="Cargar CSV", command=lambda: self.app.data_processor._load_secondary_csv_dialog(
            secondary_path_label, 
            self.secondary_col_menu, 
            self.secondary_col_var, 
            self.result_col_menu, 
            self.result_col_var,
            self.app.search_window
        )).grid(row=1, column=1, sticky='e', padx=5)

        # Botón Merge (Llama a la función de recolección de datos del diálogo)
        ttk.Button(frame, text="Realizar Merge y Unir", command=self._perform_relative_search_dialog).grid(row=8, column=0, columnspan=2, pady=15)
        frame.columnconfigure(0, weight=3)
        frame.columnconfigure(1, weight=1)
        
    def _perform_relative_search_dialog(self):
        """Recopila los datos del diálogo Merge y llama al procesador."""
        threshold_str = simpledialog.askstring("Umbral de Coincidencia", "Ingrese el umbral de similitud (0-100):", initialvalue='85', parent=self.app.search_window)
        
        if threshold_str is None: return # Cancelado

        self.app.data_processor.perform_relative_search(
            main_search_col=self.main_col_var.get(),
            secondary_search_col=self.secondary_col_var.get(),
            result_col=self.result_col_var.get(),
            threshold_str=threshold_str,
            search_window=self.app.search_window
        )