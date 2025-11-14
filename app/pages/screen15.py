import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import Calendar
from PIL import Image, ImageTk
import os
import unicodedata
import datetime as dt
import webbrowser
import shutil

try:
    from .sidebar_theme import apply_sidebar_theme
    from .nav_routes import resolve_sidebar_route, SETTINGS_ROUTE
    from .menu_icon import get_menu_icon
    from .theme_utils import get_accent_color, get_language, translate_text
except ImportError:
    from sidebar_theme import apply_sidebar_theme
    from nav_routes import resolve_sidebar_route, SETTINGS_ROUTE
    from menu_icon import get_menu_icon
    from theme_utils import get_accent_color, get_language, translate_text

DEFAULT_ACCENT = '#5b78a8'
SIDEBAR_WIDTH = 233
SIDEBAR_HEIGHT = 620
SIDEBAR_TOP = 12
CARD_BG = 'white'


class Screen15(tk.Frame):
    """Pantalla de "Mis reservas" con historial y activas."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.accent_color = get_accent_color(self, DEFAULT_ACCENT)
        self._current_lang = get_language(self)

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        self.assets_dirs = [
            os.path.join(self.root_dir, 'Archivos de pantalla'),
            os.path.join(self.root_dir, 'Archivos pantalla 10'),
        ]

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._build_filters()
        self._load_reservations()
        self._render_reservations()

    # ------------------------------------------------------------------
    def _build_header(self):
        if hasattr(self, 'header_frame') and self.header_frame.winfo_exists():
            self.header_frame.destroy()

        header = tk.Frame(self, bg=self.accent_color, height=56)
        before = getattr(self, 'main_canvas', None)
        if before and before.winfo_manager():
            header.pack(fill='x', before=before)
        else:
            header.pack(fill='x')
        header.pack_propagate(False)
        self.header_frame = header

        left = tk.Frame(header, bg=self.accent_color)
        left.pack(side='left', padx=10)
        self.menu_icon_ref = get_menu_icon(bg_color=self.accent_color)
        self.menu_button = tk.Label(left, image=self.menu_icon_ref, bg=self.accent_color,
                                    cursor='hand2', borderwidth=0, highlightthickness=0)
        self.menu_button.pack(side='left', padx=(6, 6))
        self.menu_button.bind('<Button-1>', lambda e: self._toggle_sidebar())

        self.title_label = tk.Label(header, text=self._title_text(), bg=self.accent_color,
                                    fg='white', font=('Arial', 16, 'bold'))
        self.title_label.place(relx=0.5, rely=0.5, anchor='center')

    def _build_main_canvas(self):
        self.main_canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=self.vscroll.set)
        self.main_canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self.content_frame = tk.Frame(self.main_canvas, bg='white', padx=16, pady=16)
        self.canvas_window = self.main_canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        self.content_frame.bind('<Configure>', lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all')))
        self.main_canvas.bind('<Configure>', lambda e: self.main_canvas.itemconfigure(self.canvas_window, width=e.width))

    def _build_sidebar(self):
        if hasattr(self, 'sidebar') and self.sidebar and self.sidebar.winfo_exists():
            try:
                self.sidebar.destroy()
            except tk.TclError:
                pass
        self.sidebar = apply_sidebar_theme(
            self,
            header_color=self.accent_color,
            width=SIDEBAR_WIDTH,
            height=SIDEBAR_HEIGHT,
            top=SIDEBAR_TOP,
            item_command=self._handle_sidebar_item,
            settings_command=self._handle_settings_click,
        )
        self.sidebar_open = False

    def _toggle_sidebar(self, event=None):
        handler = getattr(self, '_sidebar_toggle_handler', None)
        if handler:
            handler(event)

    def _handle_sidebar_item(self, label):
        route = resolve_sidebar_route(label)
        self._navigate(route)

    def _handle_settings_click(self):
        self._navigate(SETTINGS_ROUTE)

    def _navigate(self, route):
        if not route or not self.controller:
            return
        closer = getattr(self, '_sidebar_close_handler', None)
        if callable(closer):
            closer()
        self.controller.show_screen(route)

    def _title_text(self):
        return translate_text(self, 'title_reservations', 'Mis reservas')

    def on_preferences_changed(self, prefs):
        new_color = prefs.get('accent', self.accent_color)
        new_lang = prefs.get('language', self._current_lang)
        color_changed = new_color != self.accent_color
        lang_changed = new_lang != self._current_lang

        if color_changed:
            self.accent_color = new_color
            self._build_header()
            self._build_sidebar()

        if lang_changed or color_changed:
            self._current_lang = new_lang
            if hasattr(self, 'title_label'):
                self.title_label.configure(text=self._title_text())

    def _build_filters(self):
        controls = tk.Frame(self.content_frame, bg='white')
        controls.pack(fill='x', pady=(0, 12))

        tk.Label(controls, text='Buscar:', bg='white', fg='#444').pack(side='left')
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls, textvariable=self.search_var, bg='#f6f6f9', relief='flat', width=24)
        search_entry.pack(side='left', padx=(6, 12))
        search_entry.bind('<KeyRelease>', lambda _e: self._render_reservations())

        tk.Label(controls, text='Estado:', bg='white', fg='#444').pack(side='left')
        self.filter_var = tk.StringVar(value='Todos')
        status_combo = ttk.Combobox(
            controls,
            textvariable=self.filter_var,
            values=['Todos', 'Pendiente', 'Pagado', 'Confirmado', 'Completado', 'Cancelado'],
            state='readonly',
            width=14
        )
        status_combo.pack(side='left', padx=(6, 12))
        status_combo.bind('<<ComboboxSelected>>', lambda _e: self._render_reservations())

        ttk.Button(controls, text='Pagos y reembolsos', command=self._open_payments_center).pack(side='right')
        ttk.Button(controls, text='Agregar nota', command=self._open_add_note_dialog).pack(side='right', padx=(6, 0))

    # ------------------------------------------------------------------
    def _normalize(self, text: str):
        return ''.join(ch for ch in unicodedata.normalize('NFD', text)
                       if unicodedata.category(ch) != 'Mn').lower()

    def _scan_asset(self, name_root: str):
        normalized = self._normalize(name_root)
        for directory in self.assets_dirs:
            if not os.path.isdir(directory):
                continue
            for fname in os.listdir(directory):
                stem, ext = os.path.splitext(fname)
                if ext.lower() not in ('.jpg', '.jpeg', '.png'):
                    continue
                if self._normalize(stem).replace(' ', '') == normalized:
                    return os.path.join(directory, fname)
        return None

    # ------------------------------------------------------------------
    def _load_reservations(self):
        self.reservations = [
            {
                'id': 'VAA-001',
                'title': 'Habitación Deluxe - Resort Bahía Serena',
                'type': 'Hotel',
                'start': dt.datetime(2025, 11, 2, 15, 0),
                'end': dt.datetime(2025, 11, 5, 12, 0),
                'location': 'Cancún, México',
                'status': 'Pendiente',
                'guests': 2,
                'total': 26000,
                'currency': 'MXN',
                'image': self._scan_asset('imagen1'),
                'notes': 'Check-in digital disponible 24 h antes.',
            },
            {
                'id': 'VAA-002',
                'title': 'Tour Snorkel Arrecife Azul',
                'type': 'Actividad',
                'start': dt.datetime(2025, 11, 8, 9, 0),
                'end': dt.datetime(2025, 11, 8, 13, 0),
                'location': 'Isla Mujeres, México',
                'status': 'Pagado',
                'guests': 2,
                'total': 1800,
                'currency': 'MXN',
                'image': self._scan_asset('imagen2'),
                'notes': 'Punto de encuentro: Marina VAA Relax.',
            },
            {
                'id': 'VAA-003',
                'title': 'Hotel Paraíso Boutique',
                'type': 'Hotel',
                'start': dt.datetime(2025, 9, 12, 15, 0),
                'end': dt.datetime(2025, 9, 15, 11, 0),
                'location': 'Tulum, México',
                'status': 'Completado',
                'guests': 2,
                'total': 19800,
                'currency': 'MXN',
                'image': self._scan_asset('imagen3'),
                'notes': 'Calificación pendiente.',
            },
            {
                'id': 'VAA-004',
                'title': 'Paseo en lancha al atardecer',
                'type': 'Actividad',
                'start': dt.datetime(2025, 8, 20, 18, 0),
                'end': dt.datetime(2025, 8, 20, 20, 0),
                'location': 'Puerto Vallarta, México',
                'status': 'Completado',
                'guests': 4,
                'total': 2800,
                'currency': 'MXN',
                'image': self._scan_asset('Resena1'),
                'notes': 'Incluye brindis.',
            },
            {
                'id': 'VAA-005',
                'title': 'Clase de cocina tradicional',
                'type': 'Actividad',
                'start': dt.datetime(2025, 7, 10, 11, 30),
                'end': dt.datetime(2025, 7, 10, 15, 0),
                'location': 'Ciudad de México',
                'status': 'Cancelado',
                'guests': 1,
                'total': 950,
                'currency': 'MXN',
                'image': self._scan_asset('Resena2'),
                'notes': 'Reembolso solicitado.',
            },
        ]
        self.user_notes = []
        self.preview_refs = []

    def _render_reservations(self):
        if hasattr(self, '_cards_container'):
            for child in self._cards_container.winfo_children():
                child.destroy()
        else:
            self._cards_container = tk.Frame(self.content_frame, bg='white')
            self._cards_container.pack(fill='both', expand=True)

        header_box = tk.Frame(self._cards_container, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Tus reservas', bg='white', fg='#23314d',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Consulta tus próximas estancias y actividades, gestiona pagos o solicita cambios.',
                 bg='white', fg='#555', font=('Arial', 9)).pack(anchor='w', pady=(4, 0))

        filtered = [r for r in self.reservations if self._matches_filters(r)]
        active = [r for r in filtered if r['status'].lower() in ('pendiente', 'pagado')]
        history = [r for r in filtered if r not in active]

        self._draw_section(active, title='Reservas activas', show_calendar=True)
        self._draw_section(history, title='Historial de reservas', show_calendar=False)

    def _matches_filters(self, reservation):
        text = self.search_var.get().strip().lower()
        if text and text not in reservation['title'].lower() and text not in reservation['location'].lower():
            return False
        selected = self.filter_var.get().lower()
        if selected != 'todos' and selected not in reservation['status'].lower():
            return False
        return True

    def _draw_section(self, items, title, show_calendar=False):
        section = tk.Frame(self._cards_container, bg='white')
        section.pack(fill='x', pady=(10, 6))

        title_row = tk.Frame(section, bg='white')
        title_row.pack(fill='x')
        tk.Label(title_row, text=title, bg='white', fg='#30405d', font=('Arial', 15, 'bold')).pack(side='left')
        if show_calendar:
            ttk.Button(title_row, text='Ver itinerario', command=self._open_calendar_dialog).pack(side='right')

        if not items:
            tk.Label(section, text='Sin reservas en esta categoría.', bg='white', fg='#777',
                     font=('Arial', 11, 'italic')).pack(fill='x', pady=10)
            return

        for item in items:
            self._create_reservation_card(section, item, active=show_calendar)

    def _create_reservation_card(self, parent, data, active=True):
        card = tk.Frame(parent, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill='x', padx=14, pady=12)

        img_path = data.get('image')
        if img_path and os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                w, h = img.size
                scale = min(140 / w, 110 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                lbl_img = tk.Label(body, image=photo, bg=CARD_BG)
                lbl_img.image = photo
                lbl_img.pack(side='left', padx=(0, 12))
            except Exception:
                tk.Label(body, text='Imagen no disponible', bg=CARD_BG, fg='red').pack(side='left', padx=(0, 12))
        else:
            tk.Label(body, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))

        info = tk.Frame(body, bg=CARD_BG)
        info.pack(side='left', fill='both', expand=True)

        tk.Label(info, text=data['title'], font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w')
        tk.Label(info, text=f"Tipo: {data['type']}", font=('Arial', 11), bg=CARD_BG, fg='#555').pack(anchor='w')
        tk.Label(info, text=self._format_date_range(data), font=('Arial', 11), bg=CARD_BG, fg='#666').pack(anchor='w', pady=(4, 0))
        tk.Label(info, text=f"Ubicación: {data['location']}", font=('Arial', 10), bg=CARD_BG, fg='#777').pack(anchor='w')
        tk.Label(info, text=f"Huéspedes: {data['guests']}", font=('Arial', 10), bg=CARD_BG, fg='#777').pack(anchor='w')
        tk.Label(info, text=f"Total: {data['currency']} {data['total']:,}", font=('Arial', 11, 'bold'),
                 bg=CARD_BG, fg='#1b3b74').pack(anchor='w', pady=(4, 0))

        status_color = '#197278'
        status_lower = data['status'].lower()
        if 'pagado' in status_lower:
            status_color = '#1e7b1e'
        if 'completado' in status_lower:
            status_color = '#395886'
        if 'cancel' in status_lower:
            status_color = '#b24545'
        tk.Label(info, text=f"Estado: {data['status']}", font=('Arial', 11, 'bold'), bg=CARD_BG, fg=status_color).pack(anchor='w', pady=(6, 2))

        actions = tk.Frame(card, bg='#f5f5f7')
        actions.pack(fill='x')

        ttk.Button(actions, text='Ver detalles', command=lambda d=data: self._show_details(d)).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text='Descargar voucher', command=lambda d=data: self._download_voucher(d)).pack(side='left')

        if data['status'].lower() == 'pendiente':
            ttk.Button(actions, text='Pagar ahora', command=lambda d=data: self._process_payment(d)).pack(side='left', padx=6)
            ttk.Button(actions, text='Cancelar', command=lambda d=data: self._cancel_reservation(d)).pack(side='right', padx=12)
        elif data['status'].lower() == 'pagado':
            ttk.Button(actions, text='Contactar proveedor', command=lambda d=data: self._contact_provider(d)).pack(side='left', padx=6)
            ttk.Button(actions, text='Cancelar', command=lambda d=data: self._cancel_reservation(d)).pack(side='right', padx=12)
        elif 'completado' in data['status'].lower():
            ttk.Button(actions, text='Calificar', command=lambda d=data: self._history_action('Calificar experiencia', d)).pack(side='left', padx=6)
            ttk.Button(actions, text='Repetir', command=lambda d=data: self._history_action('Repetir actividad', d)).pack(side='left', padx=6)
        elif 'cancelado' in data['status'].lower():
            ttk.Button(actions, text='Solicitar reembolso', command=lambda d=data: self._history_action('Solicitar reembolso', d)).pack(side='left', padx=6)

    # ------------------------------------------------------------------
    def _show_details(self, data):
        win = tk.Toplevel(self)
        win.title(f"Detalle - {data['id']}")
        win.configure(bg='white')
        win.geometry('420x360')
        win.transient(self.winfo_toplevel())

        tk.Label(win, text=data['title'], font=('Arial', 16, 'bold'), bg='white', fg='#1f2d4a').pack(pady=(12, 4))
        tk.Label(win, text=self._format_date_range(data), bg='white', fg='#555').pack()
        tk.Label(win, text=f"Ubicación: {data['location']}", bg='white', fg='#555').pack()
        tk.Label(win, text=f"Huéspedes: {data['guests']} · Total {data['currency']} {data['total']:,}",
                 bg='white', fg='#1c315e', font=('Arial', 11, 'bold')).pack(pady=6)
        tk.Label(win, text=f"Estado actual: {data['status']}", bg='white', fg='#30405d').pack()
        notes_box = tk.Text(win, height=6, bg='#f7f8fb', wrap='word')
        notes_box.pack(fill='both', expand=True, padx=12, pady=12)
        notes_box.insert('1.0', data.get('notes', ''))
        notes_box.configure(state='disabled')
        ttk.Button(win, text='Cerrar', command=win.destroy).pack(pady=(0, 12))

    def _download_voucher(self, data):
        path = filedialog.asksaveasfilename(
            title='Guardar voucher',
            defaultextension='.txt',
            filetypes=[('Archivo de texto', '*.txt')]
        )
        if not path:
            return
        content = (
            f"Voucher de reserva - {data['id']}\n"
            f"Nombre: {data['title']}\n"
            f"Fechas: {self._format_date_range(data)}\n"
            f"Ubicación: {data['location']}\n"
            f"Huéspedes: {data['guests']}\n"
            f"Total: {data['currency']} {data['total']:,}\n"
            f"Estado: {data['status']}\n"
        )
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(content)
        messagebox.showinfo('Voucher', f'Se guardó el voucher en:\n{path}')

    def _process_payment(self, data):
        if data['status'].lower() != 'pendiente':
            return
        if messagebox.askyesno('Pago', f'Confirmar pago de {data["currency"]} {data["total"]:,}?'):
            data['status'] = 'Pagado'
            messagebox.showinfo('Pago', 'Pago aplicado. Recibirás tu comprobante por correo.')
            self._render_reservations()

    def _cancel_reservation(self, data):
        if messagebox.askyesno('Cancelar', f"Seguro que deseas cancelar {data['title']}?"):
            data['status'] = 'Cancelado'
            data['notes'] = (data.get('notes', '') + '\nCancelación solicitada desde la app.').strip()
            self._render_reservations()

    def _contact_provider(self, data):
        messagebox.showinfo('Contacto', f'Escríbenos a soporte@vaa-relax.com sobre la reserva {data["id"]}.')

    def _history_action(self, action, data):
        action_lower = action.lower()
        if 'calificar' in action_lower:
            messagebox.showinfo('Calificar', 'Te enviaremos a la pantalla de Reseñas para dejar tus comentarios.')
            self._navigate('reviews')
            return
        if 'reembolso' in action_lower:
            self._open_payments_center()
            return
        messagebox.showinfo('Acción registrada', f'{action} para {data["title"]}')

    def _export_itinerary(self):
        messagebox.showinfo('Itinerario', 'El calendario se exportará en una próxima versión.')

    def _open_add_note_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title('Agregar nota rápida')
        dialog.geometry('320x280')
        dialog.configure(bg='white')
        tk.Label(dialog, text='¿Qué quieres recordar?', bg='white', fg='#23314d',
                 font=('Arial', 12, 'bold')).pack(pady=10)
        note_text = tk.Text(dialog, height=8, bg='#f7f8fb')
        note_text.pack(fill='both', expand=True, padx=12)

        def save_note():
            content = note_text.get('1.0', 'end').strip()
            if not content:
                messagebox.showwarning('Nota', 'Escribe algo antes de guardar.')
                return
            self.user_notes.append({'text': content, 'created': dt.datetime.now()})
            dialog.destroy()
            messagebox.showinfo('Nota', 'Tu recordatorio se guardó en la sección de notas rápidas.')

        ttk.Button(dialog, text='Guardar', command=save_note).pack(pady=8)

    def _open_calendar_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title('Itinerario VAA')
        dialog.geometry('420x480')
        dialog.configure(bg='white')
        dialog.transient(self.winfo_toplevel())

        tk.Label(dialog, text='Calendario de reservas', bg='white', fg='#1f2d4a',
                 font=('Arial', 14, 'bold')).pack(pady=(12, 4))
        tk.Label(dialog, text='Selecciona un evento para ver el detalle.', bg='white', fg='#666').pack()

        cal = Calendar(dialog, selectmode='day', locale='es_MX', date_pattern='dd/mm/yyyy')
        cal.pack(fill='both', expand=True, padx=12, pady=12)

        event_map = {}
        for res in self.reservations:
            ev_id = cal.calevent_create(res['start'], res['title'], res['status'])
            event_map[ev_id] = res

        def show_event(_event):
            selected = cal.get_calevents(cal.selection_get())
            if not selected:
                return
            res = event_map.get(selected[0])
            if res:
                self._show_details(res)

        cal.bind('<<CalendarSelected>>', show_event)
        ttk.Button(dialog, text='Cerrar', command=dialog.destroy).pack(pady=(0, 12))

    def _format_date_range(self, data):
        start = data['start'].strftime('%d %b %Y %H:%M')
        end = data['end'].strftime('%d %b %Y %H:%M')
        return f'{start} → {end}'

    def _open_payments_center(self):
        if self.controller:
            self.controller.show_screen('payments')
        else:
            messagebox.showinfo('Pagos', 'Abre esta pantalla desde la aplicación principal.')

    def _find_chrome(self):
        candidates = [
            shutil.which('chrome'),
            shutil.which('google-chrome'),
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        ]
        for path in candidates:
            if path and os.path.exists(path):
                return path
        return None


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 15 - Mis reservas')
    app = Screen15(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
