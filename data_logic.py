# data_logic.py
import pandas as pd
import numpy as np
from rapidfuzz import fuzz
import tkinter as tk 
from tkinter import filedialog, messagebox, simpledialog # Importaciones necesarias para los diálogos

class DataProcessor:
    """Contiene toda la lógica de manipulación de datos (Pandas y RapidFuzz)."""
    def __init__(self, app):
        self.app = app

    # --- Lógica de Carga y Guardado ---
    
    def _load_data_dialog(self):
        """Diálogo de carga de archivo principal y lógica de Pandas para lectura."""
        
        file_types = [("CSV files", "*.csv"), ("TXT files (Pipe '|' sep)", "*.txt"), ("All files", "*.*")]
        
        filepath = filedialog.askopenfilename(
            defaultextension=".csv", 
            filetypes=file_types, 
            title="Cargar Archivo de Datos", 
            parent=self.app.master
        )
        if not filepath: return
        
        file_extension = filepath.split('.')[-1].lower()
        is_txt_file = file_extension == 'txt'
        separator_suggestion = '|' if is_txt_file else ','
        
        separator = simpledialog.askstring(
            "Delimitador", 
            f"Ingrese el delimitador del archivo (sugerido: '{separator_suggestion}'):", 
            initialvalue=separator_suggestion, 
            parent=self.app.master
        )
        
        if not separator: return self.app.show_warning("Advertencia", "Debe ingresar un delimitador.")

        try:
            if is_txt_file and separator == '|':
                temp_df = pd.read_csv(filepath, sep=separator, low_memory=False, header=None)
                temp_df.columns = [f'Custom {i+1}' for i in range(temp_df.shape[1])]
                self.app.df = temp_df
            else:
                self.app.df = pd.read_csv(filepath, sep=separator, low_memory=False)
            
            self.app.filepath = filepath
            self.app.update_treeview() 
            self.app.update_control_states()
            self.app.show_info("Carga Exitosa", f"Archivo '{filepath.split('/')[-1]}' cargado correctamente.")
            
        except Exception as e:
            self.app.show_error("Error de Carga", f"No se pudo leer el archivo. Verifique el delimitador:\n{e}")
            self.app.df = None
            self.app.filepath = None
            self.app.update_control_states()
    
    def _load_secondary_csv_dialog(self, secondary_path_label, secondary_col_menu, secondary_col_var, result_col_menu, result_col_var, search_window):
        """Lógica de carga para el CSV secundario (usado en Merge)."""
        
        filepath = filedialog.askopenfilename(
            defaultextension=".csv", 
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            parent=search_window
        )
        if not filepath: return
        
        separator = simpledialog.askstring(
            "Delimitador", 
            "Ingrese el delimitador del CSV secundario:", 
            initialvalue=',',
            parent=search_window
        )
        if not separator: return self.app.show_warning("Advertencia", "Debe ingresar un delimitador.")

        try:
            self.app.secondary_df = pd.read_csv(filepath, sep=separator)
            secondary_path_label.config(text=filepath.split('/')[-1])
            cols = list(self.app.secondary_df.columns)
            
            # Actualizar Comboboxes en la ventana de Merge
            secondary_col_menu.config(values=cols, state='readonly')
            secondary_col_var.set(cols[0] if cols else "")
            result_col_menu.config(values=cols, state='readonly')
            result_col_var.set(cols[0] if cols else "")
            
        except Exception as e:
            self.app.show_error("Error de Carga", f"No se pudo leer el CSV secundario:\n{e}")
            self.app.secondary_df = None

    def _save_file(self, file_format):
        """Guarda el DataFrame modificado en el formato seleccionado (CSV, Excel o ODB)."""
        if self.app.df is None: return self.app.show_warning("Advertencia", "No hay datos para guardar.")

        df_to_save = self.app.df.copy()
        
        if file_format == 'odb':
            REQUIRED_COLUMNS = ['ClientNumber', 'MRN', 'RecallDate', 'Provider', 'DateLetterSent', 'RecallName', 'FirstName', 'MiddleName', 'LastName', 'LetterType']
            for col in REQUIRED_COLUMNS:
                if col not in df_to_save.columns: df_to_save[col] = ''
            try:
                df_to_save = df_to_save[REQUIRED_COLUMNS]
            except Exception as e:
                return self.app.show_error("Error de Formato", f"Error al reordenar columnas ODB:\n{e}")

        default_ext = ".csv" if file_format == 'csv' else ".xlsx"
        file_types = [("CSV files", "*.csv")] if file_format == 'csv' else [("Excel files", "*.xlsx")]
        file_title = f"Guardar Archivo {file_format.upper()}"
        initial_file = f"modificado_{self.app.filepath.split('/')[-1].replace(self.app.filepath.split('.')[-1], '') if self.app.filepath else 'data'}{default_ext}"

        save_filepath = filedialog.asksaveasfilename(defaultextension=default_ext, filetypes=file_types, initialfile=initial_file, title=file_title)
        if not save_filepath: return

        try:
            if file_format == 'csv':
                df_to_save.to_csv(save_filepath, index=False)
            else: # 'excel' o 'odb'
                df_to_save.to_excel(save_filepath, index=False)
                
            self.app.show_info("Guardado Exitoso", f"Archivo guardado en:\n{save_filepath}")
        except Exception as e:
            self.app.show_error("Error de Guardado", f"No se pudo guardar el archivo:\n{e}")

    # --- Lógica de Operaciones Pandas ---

    def perform_rename_column(self, old_name, new_name):
        """Renombra una columna en el DataFrame."""
        try:
            self.app.df.rename(columns={old_name: new_name}, inplace=True)
            self.app.update_treeview()
            self.app.show_info("Éxito", f"Columna '{old_name}' renombrada a '{new_name}'.")
        except Exception as e:
            self.app.show_error("Error", f"No se pudo renombrar la columna:\n{e}")

    def perform_split_operation(self, col_to_split, delimiter):
        """Separa los valores de una columna en múltiples columnas."""
        try:
            split_data = self.app.df[col_to_split].astype(str).str.split(delimiter, expand=True)
            num_new_cols = split_data.shape[1]
            new_col_names = [f'{col_to_split}_Split_{i+1}' for i in range(num_new_cols)] 
            split_data.columns = new_col_names
            
            split_data = split_data.replace({np.nan: ''}) 
            self.app.df = pd.concat([self.app.df, split_data], axis=1)
            
            self.app.update_treeview()
            self.app.show_info("Éxito", f"Valores de '{col_to_split}' separados en {num_new_cols} nuevas columnas.")
        except Exception as e:
            self.app.show_error("Error", f"No se pudo separar la columna:\n{e}")

    def perform_combine_operation(self, columns_to_combine, delimiter, new_col_name):
        """Une los valores de múltiples columnas en una sola."""
        try:
            cols_data = self.app.df[columns_to_combine].fillna('').astype(str)
            self.app.df[new_col_name] = cols_data.apply(lambda row: delimiter.join(row), axis=1)
            self.app.update_treeview()
            self.app.show_info("Éxito", f"Columnas unidas en '{new_col_name}' usando '{delimiter}'.")

        except Exception as e:
            self.app.show_error("Error de Operación", f"No se pudieron unir las columnas:\n{e}")

    def perform_relative_search(self, main_search_col, secondary_search_col, result_col, threshold_str, search_window):
        """Realiza el merge (unión) usando búsqueda relativa/aproximada (fuzzy matching)."""
        if self.app.secondary_df is None: return self.app.show_warning("Error", "Debe cargar el CSV de búsqueda primero.")

        if not all([main_search_col, secondary_search_col, result_col]): return self.app.show_warning("Error", "Debe seleccionar todas las columnas.")

        if not threshold_str or not threshold_str.isdigit(): return self.app.show_warning("Advertencia", "Umbral inválido.")
        threshold = int(threshold_str)

        try:
            # Lógica Fuzzy Matching
            df_main_clean = self.app.df[main_search_col].astype(str).str.strip().str.lower()
            df_sec_clean = self.app.secondary_df[secondary_search_col].astype(str).str.strip().str.lower().tolist()
            sec_df_results = self.app.secondary_df[result_col].tolist()

            new_col_name = f"Merge_Fuzz_{result_col}"
            count = 1
            while new_col_name in self.app.df.columns:
                new_col_name = f"Merge_Fuzz_{result_col}_{count}"
                count += 1
                
            self.app.df[new_col_name] = np.nan 
            match_count = 0
            
            for index, main_value in df_main_clean.items():
                if pd.isna(main_value) or main_value in ["nan", ""]: continue
                
                best_score = 0
                best_match_index = -1
                for sec_index, sec_value in enumerate(df_sec_clean):
                    if pd.isna(sec_value) or sec_value in ["nan", ""]: continue
                    score = fuzz.WRatio(main_value, sec_value)  
                    if score > best_score:
                        best_score = score
                        best_match_index = sec_index
                        if best_score == 100: break
                
                if best_score >= threshold and best_match_index != -1:
                    found_value = sec_df_results[best_match_index]
                    self.app.df.loc[index, new_col_name] = found_value
                    match_count += 1

            self.app.update_treeview()
            search_window.destroy()
            self.app.show_info("Merge Exitoso", f"Se encontraron {match_count} coincidencias (umbral {threshold}). Resultados en '{new_col_name}'.")

        except Exception as e:
            self.app.show_error("Error de Proceso", f"Ocurrió un error al unir los datos:\n{e}")

    def perform_delete_column(self, col_name):
        """Elimina la columna del DataFrame."""
        try:
            self.app.df.drop(columns=[col_name], inplace=True)
            self.app.update_treeview()
            self.app.show_info("Éxito", f"Columna '{col_name}' eliminada correctamente.")
        except Exception as e:
            self.app.show_error("Error", f"No se pudo eliminar la columna:\n{e}")

    def perform_remove_specific_character(self, col_name, char_to_remove):
        """Lógica para eliminar un carácter específico."""
        try:
            self.app.df[col_name] = self.app.df[col_name].astype(str).str.replace(char_to_remove, '', regex=False)
            self.app.update_treeview()
            self.app.show_info("Éxito", f"Se eliminó '{char_to_remove}' de la columna '{col_name}'.")
        except Exception as e:
            self.app.show_error("Error", f"No se pudo limpiar la columna:\n{e}")