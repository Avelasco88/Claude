import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database as db
from config import COLORS, FONTS


class ReportesView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['bg'])
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=COLORS['bg'])
        top.pack(fill='x', padx=24, pady=(20, 8))
        tk.Label(top, text="Reportes y Exportación", font=FONTS['title'],
                 bg=COLORS['bg'], fg=COLORS['primary']).pack(side='left')

        # Filter panel
        filter_card = tk.LabelFrame(self, text="Filtros del Reporte", font=FONTS['heading'],
                                     bg=COLORS['card_bg'], fg=COLORS['primary'],
                                     relief='flat', bd=2, padx=16, pady=12)
        filter_card.pack(fill='x', padx=24, pady=(8, 12))

        row1 = tk.Frame(filter_card, bg=COLORS['card_bg'])
        row1.pack(fill='x', pady=4)

        tk.Label(row1, text="Estatus:", font=FONTS['body'],
                 bg=COLORS['card_bg'], fg=COLORS['text']).pack(side='left')
        self.status_var = tk.StringVar(value='Todos')
        ttk.Combobox(row1, textvariable=self.status_var,
                     values=['Todos', 'Vigente', 'Vencido'],
                     state='readonly', width=12).pack(side='left', padx=(6, 24))

        tk.Label(row1, text="Departamento:", font=FONTS['body'],
                 bg=COLORS['card_bg'], fg=COLORS['text']).pack(side='left')
        self.dept_var = tk.StringVar(value='Todos')
        self._dept_cb = ttk.Combobox(row1, textvariable=self.dept_var,
                                      state='readonly', width=20)
        self._dept_cb.pack(side='left', padx=6)

        row2 = tk.Frame(filter_card, bg=COLORS['card_bg'])
        row2.pack(fill='x', pady=8)

        tk.Button(row2, text="🔍  Generar Vista Previa", font=FONTS['btn'],
                  bg=COLORS['accent'], fg='white', relief='flat', padx=14, pady=7,
                  cursor='hand2', command=self._preview).pack(side='left', padx=(0, 8))
        tk.Button(row2, text="📊  Exportar a Excel", font=FONTS['btn'],
                  bg=COLORS['success'], fg='white', relief='flat', padx=14, pady=7,
                  cursor='hand2', command=self._export_excel).pack(side='left', padx=4)
        tk.Button(row2, text="📄  Exportar a PDF", font=FONTS['btn'],
                  bg=COLORS['primary'], fg='white', relief='flat', padx=14, pady=7,
                  cursor='hand2', command=self._export_pdf).pack(side='left', padx=4)

        # Preview table
        preview_label = tk.Frame(self, bg=COLORS['bg'])
        preview_label.pack(fill='x', padx=24, pady=(4, 4))
        tk.Label(preview_label, text="Vista previa", font=FONTS['heading'],
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        self.count_label = tk.Label(preview_label, text="", font=FONTS['small'],
                                     bg=COLORS['bg'], fg=COLORS['text_light'])
        self.count_label.pack(side='left', padx=8)

        table_frame = tk.Frame(self, bg=COLORS['card_bg'])
        table_frame.pack(fill='both', expand=True, padx=24, pady=(0, 16))

        cols = ('Nombre', 'Apellido', 'Departamento', 'Cargo',
                'Entrenamiento', 'Categoría', 'Realizado', 'Vence', 'Calificación', 'Estatus')
        vsb = ttk.Scrollbar(table_frame, orient='vertical')
        vsb.pack(side='right', fill='y')
        hsb = ttk.Scrollbar(table_frame, orient='horizontal')
        hsb.pack(side='bottom', fill='x')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings',
                                  yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=14)
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        widths = {'Nombre': 110, 'Apellido': 110, 'Departamento': 120, 'Cargo': 120,
                  'Entrenamiento': 180, 'Categoría': 100,
                  'Realizado': 90, 'Vence': 90, 'Calificación': 80, 'Estatus': 80}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths.get(col, 100), anchor='center')

        self.tree.tag_configure('Vencido', foreground=COLORS['danger'])
        self.tree.tag_configure('Vigente', foreground=COLORS['success'])
        self.tree.pack(fill='both', expand=True)

        self._load_depts()
        self._preview()

    def _load_depts(self):
        depts = ['Todos'] + db.get_departamentos()
        self._dept_cb['values'] = depts

    def _get_filtered(self):
        data = db.get_report_data()
        status = self.status_var.get()
        dept = self.dept_var.get()
        if status != 'Todos':
            data = [r for r in data if r['estatus'] == status]
        if dept != 'Todos':
            data = [r for r in data if r['departamento'] == dept]
        return data

    def _preview(self):
        self._load_depts()
        data = self._get_filtered()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in data:
            tags = (r['estatus'],)
            self.tree.insert('', 'end', tags=tags, values=(
                r['nombre'], r['apellido'], r['departamento'], r['cargo'] or '',
                r['entrenamiento'], r['categoria'] or '',
                r['fecha_realizacion'], r['fecha_vencimiento'],
                r['calificacion'] if r['calificacion'] is not None else '',
                r['estatus']
            ))
        self.count_label.config(text=f"({len(data)} registros)")

    def _export_excel(self):
        data = self._get_filtered()
        if not data:
            messagebox.showinfo("Sin datos", "No hay datos para exportar.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension='.xlsx',
            filetypes=[('Excel', '*.xlsx')],
            title="Guardar reporte Excel"
        )
        if not path:
            return
        try:
            from utils.exportar import export_excel
            export_excel(data, path)
            messagebox.showinfo("Exportado", f"Reporte Excel guardado en:\n{path}")
        except ImportError:
            messagebox.showerror("Error", "Instala openpyxl: pip install openpyxl")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _export_pdf(self):
        data = self._get_filtered()
        if not data:
            messagebox.showinfo("Sin datos", "No hay datos para exportar.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension='.pdf',
            filetypes=[('PDF', '*.pdf')],
            title="Guardar reporte PDF"
        )
        if not path:
            return
        try:
            from utils.exportar import export_pdf
            export_pdf(data, path, self.status_var.get(), self.dept_var.get())
            messagebox.showinfo("Exportado", f"Reporte PDF guardado en:\n{path}")
        except ImportError:
            messagebox.showerror("Error", "Instala reportlab: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Error", str(e))
