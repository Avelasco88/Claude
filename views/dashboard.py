import tkinter as tk
from tkinter import ttk
import database as db
from config import COLORS, FONTS


class DashboardView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['bg'])
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=COLORS['bg'])
        hdr.pack(fill='x', padx=24, pady=(20, 8))
        tk.Label(hdr, text="Dashboard", font=FONTS['title'],
                 bg=COLORS['bg'], fg=COLORS['primary']).pack(side='left')
        tk.Label(hdr, text="Resumen general del sistema de entrenamientos",
                 font=FONTS['body'], bg=COLORS['bg'], fg=COLORS['text_light']).pack(side='left', padx=(12, 0), pady=(6, 0))

        # Stats cards
        self.cards_frame = tk.Frame(self, bg=COLORS['bg'])
        self.cards_frame.pack(fill='x', padx=24, pady=(0, 16))

        # Alerts section
        alerts_container = tk.Frame(self, bg=COLORS['bg'])
        alerts_container.pack(fill='both', expand=True, padx=24, pady=(0, 16))
        alerts_container.columnconfigure(0, weight=1)
        alerts_container.columnconfigure(1, weight=1)

        # Próximos a vencer
        self.frame_pronto = self._make_alert_panel(alerts_container, "⚠️  Próximos a Vencer (30 días)", COLORS['warning'])
        self.frame_pronto.grid(row=0, column=0, sticky='nsew', padx=(0, 8))

        # Vencidos
        self.frame_venc = self._make_alert_panel(alerts_container, "🔴  Certificaciones Vencidas", COLORS['danger'])
        self.frame_venc.grid(row=0, column=1, sticky='nsew', padx=(8, 0))

        self.refresh()

    def _make_alert_panel(self, parent, title, color):
        frame = tk.LabelFrame(parent, text=title, font=FONTS['heading'],
                               bg=COLORS['card_bg'], fg=color,
                               relief='flat', bd=2, padx=8, pady=8)
        return frame

    def refresh(self):
        db.update_estatus_asistencias()
        stats = db.get_stats()
        self._render_cards(stats)
        self._render_alerts()

    def _render_cards(self, stats):
        for w in self.cards_frame.winfo_children():
            w.destroy()

        card_data = [
            ("Empleados Activos",       stats['total_empleados'],              COLORS['primary'],   '👥'),
            ("Entrenamientos",          stats['total_entrenamientos'],          COLORS['accent'],    '📚'),
            ("Certificaciones Vigentes",stats['certificaciones_vigentes'],      COLORS['success'],   '✅'),
            ("Próximos a Vencer",       stats['proximos_vencer'],               COLORS['warning'],   '⚠️'),
            ("Certificaciones Vencidas",stats['certificaciones_vencidas'],      COLORS['danger'],    '🔴'),
        ]

        for i, (label, value, color, icon) in enumerate(card_data):
            card = tk.Frame(self.cards_frame, bg=COLORS['card_bg'],
                            relief='flat', bd=0, padx=16, pady=14)
            card.grid(row=0, column=i, sticky='ew', padx=6, pady=4)
            self.cards_frame.columnconfigure(i, weight=1)

            # Top color bar
            bar = tk.Frame(card, bg=color, height=5)
            bar.pack(fill='x', pady=(0, 10))

            tk.Label(card, text=icon, font=('Segoe UI', 20),
                     bg=COLORS['card_bg'], fg=color).pack()
            tk.Label(card, text=str(value), font=FONTS['stat'],
                     bg=COLORS['card_bg'], fg=color).pack()
            tk.Label(card, text=label, font=FONTS['small'],
                     bg=COLORS['card_bg'], fg=COLORS['text_light'],
                     wraplength=120, justify='center').pack()

    def _render_alerts(self):
        # Clear
        for w in self.frame_pronto.winfo_children():
            w.destroy()
        for w in self.frame_venc.winfo_children():
            w.destroy()

        # Próximos a vencer
        pronto = db.get_alertas_pronto(30)
        if pronto:
            cols = ('Empleado', 'Departamento', 'Entrenamiento', 'Vence', 'Días')
            tree = self._make_tree(self.frame_pronto, cols)
            for r in pronto:
                dias = int(r['dias_restantes']) if r['dias_restantes'] else 0
                tree.insert('', 'end', values=(
                    r['empleado'], r['departamento'], r['entrenamiento'],
                    r['fecha_vencimiento'], f"{dias} día(s)"
                ))
        else:
            tk.Label(self.frame_pronto, text="✔  Sin alertas en los próximos 30 días",
                     font=FONTS['body'], bg=COLORS['card_bg'],
                     fg=COLORS['success']).pack(pady=20)

        # Vencidos
        vencidos = db.get_alertas_vencidas()
        if vencidos:
            cols = ('Empleado', 'Departamento', 'Entrenamiento', 'Venció', 'Días vencido')
            tree = self._make_tree(self.frame_venc, cols)
            for r in vencidos:
                dias = int(r['dias_vencido']) if r['dias_vencido'] else 0
                tree.insert('', 'end', values=(
                    r['empleado'], r['departamento'], r['entrenamiento'],
                    r['fecha_vencimiento'], f"{dias} día(s)"
                ))
        else:
            tk.Label(self.frame_venc, text="✔  Sin certificaciones vencidas",
                     font=FONTS['body'], bg=COLORS['card_bg'],
                     fg=COLORS['success']).pack(pady=20)

    def _make_tree(self, parent, cols):
        frame = tk.Frame(parent, bg=COLORS['card_bg'])
        frame.pack(fill='both', expand=True)
        vsb = ttk.Scrollbar(frame, orient='vertical')
        vsb.pack(side='right', fill='y')
        tree = ttk.Treeview(frame, columns=cols, show='headings',
                             height=6, yscrollcommand=vsb.set)
        vsb.config(command=tree.yview)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
        tree.pack(fill='both', expand=True)
        return tree
