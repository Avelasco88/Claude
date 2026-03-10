import tkinter as tk
from tkinter import ttk, messagebox
import database as db
from config import COLORS, FONTS


class EmpleadosView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['bg'])
        self._selected_id = None
        self._build()

    # ──────────────── Layout ────────────────

    def _build(self):
        # Header + toolbar
        top = tk.Frame(self, bg=COLORS['bg'])
        top.pack(fill='x', padx=24, pady=(20, 8))

        tk.Label(top, text="Empleados", font=FONTS['title'],
                 bg=COLORS['bg'], fg=COLORS['primary']).pack(side='left')

        btn_frame = tk.Frame(top, bg=COLORS['bg'])
        btn_frame.pack(side='right')
        self._btn(btn_frame, "➕  Nuevo", self._open_add, COLORS['primary']).pack(side='left', padx=4)
        self._btn(btn_frame, "✏️  Editar", self._open_edit, COLORS['accent']).pack(side='left', padx=4)
        self._btn(btn_frame, "🗑  Eliminar", self._delete, COLORS['danger']).pack(side='left', padx=4)

        # Search bar
        search_row = tk.Frame(self, bg=COLORS['bg'])
        search_row.pack(fill='x', padx=24, pady=(0, 8))
        tk.Label(search_row, text="Buscar:", font=FONTS['body'],
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self._filter())
        entry = ttk.Entry(search_row, textvariable=self.search_var, width=30)
        entry.pack(side='left', padx=8)

        # Table
        table_frame = tk.Frame(self, bg=COLORS['card_bg'], relief='flat')
        table_frame.pack(fill='both', expand=True, padx=24, pady=(0, 16))

        cols = ('ID', 'Nombre', 'Apellido', 'Departamento', 'Cargo', 'Email', 'Ingreso')
        vsb = ttk.Scrollbar(table_frame, orient='vertical')
        vsb.pack(side='right', fill='y')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings',
                                  yscrollcommand=vsb.set)
        vsb.config(command=self.tree.yview)

        widths = {'ID': 40, 'Nombre': 120, 'Apellido': 120, 'Departamento': 140,
                  'Cargo': 140, 'Email': 180, 'Ingreso': 90}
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

    # ──────────────── Data ────────────────

    def refresh(self):
        self._all_rows = db.get_all_empleados()
        self._populate(self._all_rows)

    def _populate(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, r in enumerate(rows):
            tag = 'odd' if i % 2 else ''
            self.tree.insert('', 'end', iid=str(r['id']), tags=(tag,), values=(
                r['id'], r['nombre'], r['apellido'], r['departamento'],
                r['cargo'] or '', r['email'] or '', r['fecha_ingreso'] or ''
            ))

    def _filter(self):
        q = self.search_var.get().lower()
        if not q:
            self._populate(self._all_rows)
            return
        filtered = [r for r in self._all_rows if any(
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

    # ──────────────── Actions ────────────────

    def _open_add(self):
        EmpleadoDialog(self, title="Nuevo Empleado", on_save=self._save_add)

    def _save_add(self, data):
        db.add_empleado(**data)
        self.refresh()

    def _open_edit(self):
        if not self._selected_id:
            messagebox.showwarning("Aviso", "Selecciona un empleado primero.")
            return
        row = next((r for r in self._all_rows if r['id'] == self._selected_id), None)
        if row:
            EmpleadoDialog(self, title="Editar Empleado", data=row,
                           on_save=lambda d: self._save_edit(d))

    def _save_edit(self, data):
        db.update_empleado(self._selected_id, **data)
        self.refresh()

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning("Aviso", "Selecciona un empleado primero.")
            return
        if messagebox.askyesno("Confirmar", "¿Dar de baja a este empleado?"):
            db.delete_empleado(self._selected_id)
            self._selected_id = None
            self.refresh()


# ──────────────── Dialog ────────────────

class EmpleadoDialog(tk.Toplevel):
    FIELDS = [
        ('nombre',       'Nombre *'),
        ('apellido',     'Apellido *'),
        ('departamento', 'Departamento *'),
        ('cargo',        'Cargo'),
        ('email',        'Email'),
        ('fecha_ingreso','Fecha Ingreso (YYYY-MM-DD)'),
    ]

    def __init__(self, parent, title, on_save, data=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.grab_set()
        self.configure(bg=COLORS['card_bg'])
        self._on_save = on_save
        self._vars = {}
        self._build(data)
        self._center()

    def _build(self, data):
        tk.Label(self, text=self.title(), font=FONTS['subtitle'],
                 bg=COLORS['card_bg'], fg=COLORS['primary']).pack(padx=24, pady=(16, 12))

        form = tk.Frame(self, bg=COLORS['card_bg'])
        form.pack(padx=24, pady=4)

        for i, (key, label) in enumerate(self.FIELDS):
            tk.Label(form, text=label, font=FONTS['body'],
                     bg=COLORS['card_bg'], fg=COLORS['text'],
                     anchor='w').grid(row=i, column=0, sticky='w', pady=4, padx=(0, 12))
            var = tk.StringVar(value=data.get(key, '') if data else '')
            self._vars[key] = var
            ttk.Entry(form, textvariable=var, width=30).grid(row=i, column=1, sticky='ew', pady=4)

        btn_row = tk.Frame(self, bg=COLORS['card_bg'])
        btn_row.pack(padx=24, pady=16)
        tk.Button(btn_row, text="Cancelar", font=FONTS['btn'],
                  bg=COLORS['border'], fg=COLORS['text'], relief='flat',
                  padx=14, pady=6, command=self.destroy).pack(side='left', padx=6)
        tk.Button(btn_row, text="Guardar", font=FONTS['btn'],
                  bg=COLORS['primary'], fg='white', relief='flat',
                  padx=14, pady=6, command=self._save).pack(side='left', padx=6)

    def _save(self):
        data = {k: v.get().strip() for k, v in self._vars.items()}
        if not data['nombre'] or not data['apellido'] or not data['departamento']:
            messagebox.showwarning("Campos requeridos", "Nombre, Apellido y Departamento son obligatorios.", parent=self)
            return
        self._on_save(data)
        self.destroy()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")
