import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import database as db
from config import COLORS, FONTS


class AsistenciasView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['bg'])
        self._selected_id = None
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=COLORS['bg'])
        top.pack(fill='x', padx=24, pady=(20, 8))

        tk.Label(top, text="Registro de Asistencias", font=FONTS['title'],
                 bg=COLORS['bg'], fg=COLORS['primary']).pack(side='left')

        btn_frame = tk.Frame(top, bg=COLORS['bg'])
        btn_frame.pack(side='right')
        self._btn(btn_frame, "➕  Registrar", self._open_add, COLORS['primary']).pack(side='left', padx=4)
        self._btn(btn_frame, "🗑  Eliminar", self._delete, COLORS['danger']).pack(side='left', padx=4)

        # Filters
        filter_row = tk.Frame(self, bg=COLORS['bg'])
        filter_row.pack(fill='x', padx=24, pady=(0, 8))

        tk.Label(filter_row, text="Buscar:", font=FONTS['body'],
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self._filter())
        ttk.Entry(filter_row, textvariable=self.search_var, width=28).pack(side='left', padx=(6, 16))

        tk.Label(filter_row, text="Estatus:", font=FONTS['body'],
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        self.status_var = tk.StringVar(value='Todos')
        status_cb = ttk.Combobox(filter_row, textvariable=self.status_var,
                                  values=['Todos', 'Vigente', 'Vencido'],
                                  state='readonly', width=10)
        status_cb.pack(side='left', padx=6)
        status_cb.bind('<<ComboboxSelected>>', lambda _: self._filter())

        # Table
        table_frame = tk.Frame(self, bg=COLORS['card_bg'])
        table_frame.pack(fill='both', expand=True, padx=24, pady=(0, 16))

        cols = ('ID', 'Empleado', 'Departamento', 'Entrenamiento', 'Categoría',
                'Realizado', 'Vence', 'Calificación', 'Estatus')
        vsb = ttk.Scrollbar(table_frame, orient='vertical')
        vsb.pack(side='right', fill='y')
        hsb = ttk.Scrollbar(table_frame, orient='horizontal')
        hsb.pack(side='bottom', fill='x')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings',
                                  yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        widths = {'ID': 40, 'Empleado': 160, 'Departamento': 120,
                  'Entrenamiento': 180, 'Categoría': 100,
                  'Realizado': 90, 'Vence': 90, 'Calificación': 80, 'Estatus': 80}
        for col in cols:
            self.tree.heading(col, text=col, command=lambda c=col: self._sort(c))
            self.tree.column(col, width=widths.get(col, 100), anchor='center')

        self.tree.tag_configure('Vencido', foreground=COLORS['danger'])
        self.tree.tag_configure('Vigente', foreground=COLORS['success'])
        self.tree.tag_configure('odd', background=COLORS['row_alt'])

        self.tree.pack(fill='both', expand=True)
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

        self.refresh()

    def _btn(self, parent, text, cmd, color):
        return tk.Button(parent, text=text, font=FONTS['btn'], bg=color,
                         fg='white', relief='flat', bd=0, padx=12, pady=6,
                         cursor='hand2', activebackground=COLORS['primary_hover'],
                         activeforeground='white', command=cmd)

    def refresh(self):
        db.update_estatus_asistencias()
        self._all_rows = db.get_all_asistencias()
        self._filter()

    def _filter(self):
        q = self.search_var.get().lower()
        status = self.status_var.get()
        rows = self._all_rows
        if status != 'Todos':
            rows = [r for r in rows if r['estatus'] == status]
        if q:
            rows = [r for r in rows if any(q in str(v).lower() for v in r.values())]
        self._populate(rows)

    def _populate(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, r in enumerate(rows):
            tags = [r['estatus']]
            if i % 2:
                tags.append('odd')
            self.tree.insert('', 'end', iid=str(r['id']), tags=tags, values=(
                r['id'], r['empleado'], r['departamento'],
                r['entrenamiento'], r['categoria'] or '',
                r['fecha_realizacion'], r['fecha_vencimiento'],
                r['calificacion'] if r['calificacion'] is not None else '',
                r['estatus']
            ))

    def _sort(self, col):
        rows = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        rows.sort()
        for i, (_, k) in enumerate(rows):
            self.tree.move(k, '', i)

    def _on_select(self, _):
        sel = self.tree.selection()
        self._selected_id = int(sel[0]) if sel else None

    def _open_add(self):
        AsistenciaDialog(self, on_save=lambda d: (db.add_asistencia(**d), self.refresh()))

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning("Aviso", "Selecciona un registro primero.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro de asistencia?"):
            db.delete_asistencia(self._selected_id)
            self._selected_id = None
            self.refresh()


class AsistenciaDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Registrar Asistencia")
        self.resizable(False, False)
        self.grab_set()
        self.configure(bg=COLORS['card_bg'])
        self._on_save = on_save
        self._empleados = db.get_all_empleados()
        self._entrenamientos = db.get_all_entrenamientos()
        self._build()
        self._center()

    def _build(self):
        tk.Label(self, text="Registrar Asistencia", font=FONTS['subtitle'],
                 bg=COLORS['card_bg'], fg=COLORS['primary']).pack(padx=24, pady=(16, 12))

        form = tk.Frame(self, bg=COLORS['card_bg'])
        form.pack(padx=24)

        # Empleado
        tk.Label(form, text="Empleado *", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=0, column=0, sticky='w', pady=6, padx=(0, 12))
        emp_names = [f"{e['apellido']}, {e['nombre']} — {e['departamento']}" for e in self._empleados]
        self._emp_var = tk.StringVar()
        self._emp_cb = ttk.Combobox(form, textvariable=self._emp_var,
                                     values=emp_names, state='readonly', width=38)
        self._emp_cb.grid(row=0, column=1, sticky='w', pady=6)

        # Entrenamiento
        tk.Label(form, text="Entrenamiento *", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=1, column=0, sticky='w', pady=6, padx=(0, 12))
        ent_names = [f"{e['nombre']} ({e['vigencia_meses']} meses)" for e in self._entrenamientos]
        self._ent_var = tk.StringVar()
        self._ent_cb = ttk.Combobox(form, textvariable=self._ent_var,
                                     values=ent_names, state='readonly', width=38)
        self._ent_cb.grid(row=1, column=1, sticky='w', pady=6)

        # Fecha
        tk.Label(form, text="Fecha Realización *", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=2, column=0, sticky='w', pady=6, padx=(0, 12))
        self._fecha_var = tk.StringVar(value=date.today().strftime('%Y-%m-%d'))
        ttk.Entry(form, textvariable=self._fecha_var, width=14).grid(row=2, column=1, sticky='w', pady=6)
        tk.Label(form, text="(YYYY-MM-DD)", font=FONTS['small'],
                 bg=COLORS['card_bg'], fg=COLORS['text_light']).grid(row=2, column=1, sticky='e')

        # Calificación
        tk.Label(form, text="Calificación (0-100)", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=3, column=0, sticky='w', pady=6, padx=(0, 12))
        self._cal_var = tk.StringVar()
        ttk.Entry(form, textvariable=self._cal_var, width=10).grid(row=3, column=1, sticky='w', pady=6)

        # Notas
        tk.Label(form, text="Notas", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=4, column=0, sticky='nw', pady=6, padx=(0, 12))
        self._notas = tk.Text(form, width=38, height=3, font=FONTS['body'])
        self._notas.grid(row=4, column=1, sticky='w', pady=6)

        btn_row = tk.Frame(self, bg=COLORS['card_bg'])
        btn_row.pack(padx=24, pady=16)
        tk.Button(btn_row, text="Cancelar", font=FONTS['btn'], bg=COLORS['border'],
                  fg=COLORS['text'], relief='flat', padx=14, pady=6,
                  command=self.destroy).pack(side='left', padx=6)
        tk.Button(btn_row, text="Guardar", font=FONTS['btn'], bg=COLORS['primary'],
                  fg='white', relief='flat', padx=14, pady=6,
                  command=self._save).pack(side='left', padx=6)

    def _save(self):
        emp_idx = self._emp_cb.current()
        ent_idx = self._ent_cb.current()
        if emp_idx < 0 or ent_idx < 0:
            messagebox.showwarning("Requerido", "Selecciona empleado y entrenamiento.", parent=self)
            return
        fecha = self._fecha_var.get().strip()
        try:
            from datetime import datetime
            datetime.strptime(fecha, '%Y-%m-%d')
        except ValueError:
            messagebox.showwarning("Fecha inválida", "Usa el formato YYYY-MM-DD.", parent=self)
            return
        cal = self._cal_var.get().strip()
        try:
            calificacion = float(cal) if cal else None
        except ValueError:
            messagebox.showwarning("Error", "La calificación debe ser un número.", parent=self)
            return
        notas = self._notas.get('1.0', 'end').strip()
        self._on_save({
            'empleado_id': self._empleados[emp_idx]['id'],
            'entrenamiento_id': self._entrenamientos[ent_idx]['id'],
            'fecha_realizacion': fecha,
            'calificacion': calificacion,
            'notas': notas,
        })
        self.destroy()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")
