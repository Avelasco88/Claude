import tkinter as tk
from tkinter import ttk, messagebox
import database as db
from config import COLORS, FONTS

CATEGORIAS = ['Seguridad', 'Calidad', 'Técnico', 'Liderazgo', 'Compliance',
              'Herramientas', 'Inducción', 'Otro']


class EntrenamientosView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['bg'])
        self._selected_id = None
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=COLORS['bg'])
        top.pack(fill='x', padx=24, pady=(20, 8))

        tk.Label(top, text="Catálogo de Entrenamientos", font=FONTS['title'],
                 bg=COLORS['bg'], fg=COLORS['primary']).pack(side='left')

        btn_frame = tk.Frame(top, bg=COLORS['bg'])
        btn_frame.pack(side='right')
        self._btn(btn_frame, "➕  Nuevo", self._open_add, COLORS['primary']).pack(side='left', padx=4)
        self._btn(btn_frame, "✏️  Editar", self._open_edit, COLORS['accent']).pack(side='left', padx=4)
        self._btn(btn_frame, "🗑  Eliminar", self._delete, COLORS['danger']).pack(side='left', padx=4)

        # Search
        search_row = tk.Frame(self, bg=COLORS['bg'])
        search_row.pack(fill='x', padx=24, pady=(0, 8))
        tk.Label(search_row, text="Buscar:", font=FONTS['body'],
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self._filter())
        ttk.Entry(search_row, textvariable=self.search_var, width=30).pack(side='left', padx=8)

        # Table
        table_frame = tk.Frame(self, bg=COLORS['card_bg'])
        table_frame.pack(fill='both', expand=True, padx=24, pady=(0, 16))

        cols = ('ID', 'Nombre', 'Categoría', 'Instructor', 'Duración (h)', 'Vigencia (meses)', 'Descripción')
        vsb = ttk.Scrollbar(table_frame, orient='vertical')
        vsb.pack(side='right', fill='y')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings',
                                  yscrollcommand=vsb.set)
        vsb.config(command=self.tree.yview)

        widths = {'ID': 40, 'Nombre': 200, 'Categoría': 110, 'Instructor': 130,
                  'Duración (h)': 90, 'Vigencia (meses)': 120, 'Descripción': 250}
        for col in cols:
            self.tree.heading(col, text=col, command=lambda c=col: self._sort(c))
            self.tree.column(col, width=widths.get(col, 100), anchor='center')

        self.tree.tag_configure('odd', background=COLORS['row_alt'])
        self.tree.pack(fill='both', expand=True)
        self.tree.bind('<<TreeviewSelect>>', self._on_select)
        self.tree.bind('<Double-1>', lambda _: self._open_edit())

        self.refresh()

    def _btn(self, parent, text, cmd, color):
        return tk.Button(parent, text=text, font=FONTS['btn'], bg=color,
                         fg='white', relief='flat', bd=0, padx=12, pady=6,
                         cursor='hand2', activebackground=COLORS['primary_hover'],
                         activeforeground='white', command=cmd)

    def refresh(self):
        self._all_rows = db.get_all_entrenamientos()
        self._populate(self._all_rows)

    def _populate(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, r in enumerate(rows):
            tag = 'odd' if i % 2 else ''
            self.tree.insert('', 'end', iid=str(r['id']), tags=(tag,), values=(
                r['id'], r['nombre'], r['categoria'] or '',
                r['instructor'] or '', r['duracion_horas'] or '',
                r['vigencia_meses'], r['descripcion'] or ''
            ))

    def _filter(self):
        q = self.search_var.get().lower()
        filtered = [r for r in self._all_rows if not q or any(
            q in str(v).lower() for v in r.values()
        )]
        self._populate(filtered)

    def _sort(self, col):
        rows = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        rows.sort()
        for i, (_, k) in enumerate(rows):
            self.tree.move(k, '', i)

    def _on_select(self, _):
        sel = self.tree.selection()
        self._selected_id = int(sel[0]) if sel else None

    def _open_add(self):
        EntrenamientoDialog(self, title="Nuevo Entrenamiento", on_save=lambda d: (db.add_entrenamiento(**d), self.refresh()))

    def _open_edit(self):
        if not self._selected_id:
            messagebox.showwarning("Aviso", "Selecciona un entrenamiento primero.")
            return
        row = next((r for r in self._all_rows if r['id'] == self._selected_id), None)
        if row:
            EntrenamientoDialog(self, title="Editar Entrenamiento", data=row,
                                on_save=lambda d: (db.update_entrenamiento(self._selected_id, **d), self.refresh()))

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning("Aviso", "Selecciona un entrenamiento primero.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este entrenamiento?"):
            db.delete_entrenamiento(self._selected_id)
            self._selected_id = None
            self.refresh()


class EntrenamientoDialog(tk.Toplevel):
    def __init__(self, parent, title, on_save, data=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.grab_set()
        self.configure(bg=COLORS['card_bg'])
        self._on_save = on_save
        self._vars = {}
        self._build(data or {})
        self._center()

    def _build(self, data):
        tk.Label(self, text=self.title(), font=FONTS['subtitle'],
                 bg=COLORS['card_bg'], fg=COLORS['primary']).pack(padx=24, pady=(16, 12))

        form = tk.Frame(self, bg=COLORS['card_bg'])
        form.pack(padx=24)

        text_fields = [
            ('nombre',         'Nombre *', 35),
            ('instructor',     'Instructor', 35),
            ('duracion_horas', 'Duración (horas)', 10),
            ('vigencia_meses', 'Vigencia (meses) *', 10),
        ]
        row = 0
        for key, label, width in text_fields:
            tk.Label(form, text=label, font=FONTS['body'], bg=COLORS['card_bg'],
                     fg=COLORS['text'], anchor='w').grid(row=row, column=0, sticky='w', pady=4, padx=(0, 12))
            var = tk.StringVar(value=str(data.get(key, '12' if key == 'vigencia_meses' else '')))
            self._vars[key] = var
            ttk.Entry(form, textvariable=var, width=width).grid(row=row, column=1, sticky='w', pady=4)
            row += 1

        # Categoria combo
        tk.Label(form, text="Categoría", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=row, column=0, sticky='w', pady=4, padx=(0, 12))
        cat_var = tk.StringVar(value=data.get('categoria', CATEGORIAS[0]))
        self._vars['categoria'] = cat_var
        ttk.Combobox(form, textvariable=cat_var, values=CATEGORIAS,
                     state='readonly', width=20).grid(row=row, column=1, sticky='w', pady=4)
        row += 1

        # Description
        tk.Label(form, text="Descripción", font=FONTS['body'], bg=COLORS['card_bg'],
                 fg=COLORS['text'], anchor='w').grid(row=row, column=0, sticky='nw', pady=4, padx=(0, 12))
        self._desc_text = tk.Text(form, width=35, height=4, font=FONTS['body'])
        self._desc_text.grid(row=row, column=1, sticky='w', pady=4)
        if data.get('descripcion'):
            self._desc_text.insert('1.0', data['descripcion'])

        btn_row = tk.Frame(self, bg=COLORS['card_bg'])
        btn_row.pack(padx=24, pady=16)
        tk.Button(btn_row, text="Cancelar", font=FONTS['btn'], bg=COLORS['border'],
                  fg=COLORS['text'], relief='flat', padx=14, pady=6,
                  command=self.destroy).pack(side='left', padx=6)
        tk.Button(btn_row, text="Guardar", font=FONTS['btn'], bg=COLORS['primary'],
                  fg='white', relief='flat', padx=14, pady=6,
                  command=self._save).pack(side='left', padx=6)

    def _save(self):
        d = {k: v.get().strip() for k, v in self._vars.items()}
        d['descripcion'] = self._desc_text.get('1.0', 'end').strip()
        if not d['nombre']:
            messagebox.showwarning("Requerido", "El nombre es obligatorio.", parent=self)
            return
        try:
            d['duracion_horas'] = float(d['duracion_horas']) if d['duracion_horas'] else None
            d['vigencia_meses'] = int(d['vigencia_meses']) if d['vigencia_meses'] else 12
        except ValueError:
            messagebox.showwarning("Error", "Duración y vigencia deben ser números.", parent=self)
            return
        self._on_save(d)
        self.destroy()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")
