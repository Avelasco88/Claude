"""
Control de Entrenamientos — Sistema RRHH
Punto de entrada principal de la aplicación.
"""
import tkinter as tk
from tkinter import ttk
import sys
import os

# Ensure relative imports work regardless of CWD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database as db
from config import APP_NAME, COLORS, FONTS, NAV_ITEMS


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry('1280x760')
        self.minsize(1100, 680)
        self.configure(bg=COLORS['bg'])

        db.create_tables()
        db.update_estatus_asistencias()

        self._apply_styles()
        self._build_layout()
        self._load_view('dashboard')

    # ──────────────── Styles ────────────────

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use('clam')

        # Treeview
        style.configure('Treeview',
                         background=COLORS['card_bg'],
                         foreground=COLORS['text'],
                         fieldbackground=COLORS['card_bg'],
                         rowheight=26,
                         font=FONTS['body'])
        style.configure('Treeview.Heading',
                         background=COLORS['header_bg'],
                         foreground=COLORS['primary'],
                         font=FONTS['heading'],
                         relief='flat')
        style.map('Treeview',
                  background=[('selected', COLORS['accent'])],
                  foreground=[('selected', 'white')])
        style.map('Treeview.Heading',
                  background=[('active', COLORS['primary_light'])])

        # Entry
        style.configure('TEntry', font=FONTS['body'], padding=4)

        # Combobox
        style.configure('TCombobox', font=FONTS['body'], padding=4)
        style.map('TCombobox', fieldbackground=[('readonly', 'white')])

        # Scrollbar
        style.configure('Vertical.TScrollbar', background=COLORS['border'], troughcolor=COLORS['bg'])
        style.configure('Horizontal.TScrollbar', background=COLORS['border'], troughcolor=COLORS['bg'])

    # ──────────────── Layout ────────────────

    def _build_layout(self):
        # ── Sidebar ──
        self._sidebar = tk.Frame(self, bg=COLORS['sidebar_bg'], width=210)
        self._sidebar.pack(side='left', fill='y')
        self._sidebar.pack_propagate(False)

        # Logo / brand
        brand = tk.Frame(self._sidebar, bg=COLORS['sidebar_bg'], pady=20)
        brand.pack(fill='x')
        tk.Label(brand, text="📋", font=('Segoe UI', 28),
                 bg=COLORS['sidebar_bg'], fg='white').pack()
        tk.Label(brand, text="Entrenamientos", font=FONTS['sidebar_bold'],
                 bg=COLORS['sidebar_bg'], fg='white').pack()
        tk.Label(brand, text="RRHH", font=FONTS['small'],
                 bg=COLORS['sidebar_bg'], fg=COLORS['sidebar_text']).pack()

        # Divider
        tk.Frame(self._sidebar, bg=COLORS['primary_light'], height=1).pack(fill='x', padx=16, pady=8)

        # Nav buttons
        self._nav_btns = {}
        for label, icon, key in NAV_ITEMS:
            btn = self._make_nav_btn(self._sidebar, icon, label, key)
            btn.pack(fill='x', padx=8, pady=2)
            self._nav_btns[key] = btn

        # Version at bottom
        tk.Frame(self._sidebar, bg=COLORS['sidebar_bg']).pack(fill='y', expand=True)
        tk.Label(self._sidebar, text="v1.0  |  Sistema RRHH",
                 font=FONTS['small'], bg=COLORS['sidebar_bg'],
                 fg=COLORS['primary_light']).pack(pady=12)

        # ── Main content area ──
        self._content = tk.Frame(self, bg=COLORS['bg'])
        self._content.pack(side='left', fill='both', expand=True)

        # Top bar
        topbar = tk.Frame(self._content, bg=COLORS['card_bg'], height=48)
        topbar.pack(fill='x')
        topbar.pack_propagate(False)
        self._page_title = tk.Label(topbar, text="", font=FONTS['subtitle'],
                                     bg=COLORS['card_bg'], fg=COLORS['primary'])
        self._page_title.pack(side='left', padx=20, pady=10)
        tk.Frame(topbar, bg=COLORS['border'], width=1).pack(side='right', fill='y')

        # View container
        self._view_container = tk.Frame(self._content, bg=COLORS['bg'])
        self._view_container.pack(fill='both', expand=True)

        self._current_view_key = None
        self._views = {}

    def _make_nav_btn(self, parent, icon, label, key):
        btn = tk.Button(
            parent,
            text=f"  {icon}  {label}",
            font=FONTS['sidebar'],
            bg=COLORS['sidebar_bg'],
            fg=COLORS['sidebar_text'],
            activebackground=COLORS['sidebar_active'],
            activeforeground='white',
            relief='flat', bd=0,
            anchor='w',
            padx=12, pady=10,
            cursor='hand2',
            command=lambda k=key: self._load_view(k)
        )
        return btn

    # ──────────────── Navigation ────────────────

    def _load_view(self, key: str):
        if self._current_view_key == key:
            # Refresh current view
            view = self._views.get(key)
            if view and hasattr(view, 'refresh'):
                view.refresh()
            return

        # Update nav highlight
        if self._current_view_key:
            self._nav_btns[self._current_view_key].config(
                bg=COLORS['sidebar_bg'], fg=COLORS['sidebar_text']
            )
        self._nav_btns[key].config(
            bg=COLORS['sidebar_active'], fg='white'
        )

        # Hide previous view
        for child in self._view_container.winfo_children():
            child.pack_forget()

        # Create view if needed
        if key not in self._views:
            self._views[key] = self._create_view(key)

        view = self._views[key]
        if hasattr(view, 'refresh'):
            view.refresh()
        view.pack(fill='both', expand=True)

        self._current_view_key = key

        # Update page title
        title_map = {item[2]: item[0] for item in NAV_ITEMS}
        self._page_title.config(text=f"{title_map.get(key, '')}")

    def _create_view(self, key: str):
        from views.dashboard import DashboardView
        from views.empleados import EmpleadosView
        from views.entrenamientos import EntrenamientosView
        from views.asistencias import AsistenciasView
        from views.reportes import ReportesView

        views = {
            'dashboard':     DashboardView,
            'empleados':     EmpleadosView,
            'entrenamientos': EntrenamientosView,
            'asistencias':   AsistenciasView,
            'reportes':      ReportesView,
        }
        cls = views.get(key)
        return cls(self._view_container) if cls else tk.Frame(self._view_container)


if __name__ == '__main__':
    app = App()
    app.mainloop()
