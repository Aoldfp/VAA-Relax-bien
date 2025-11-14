import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import unicodedata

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


class Screen18(tk.Frame):
    """Pantalla de Compras / Carrito de reservas."""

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

        self.preview_refs = []
        self.cart_entries = []  # [{'data': ..., 'qty_var': ..., 'frame': ...}]

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_cart()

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
        return translate_text(self, 'title_cart', 'Compras')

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
    def _populate_cart(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Tu carrito de compras', bg='white', fg='#23324f',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Revisa tus reservas y productos antes de proceder al pago.',
                 bg='white', fg='#555', font=('Arial', 9)).pack(anchor='w', pady=(4, 0))

        cart_items = [
            {
                'title': 'Habitacion Deluxe - Resort Bahia Serena',
                'type': 'Hotel',
                'date': 'Check-in 05 Nov 2025 | 3 noches',
                'price': 4500.00,
                'qty': 1,
                'image': self._scan_asset('imagen1')
            },
            {
                'title': 'Tour snorkel arrecife azul',
                'type': 'Actividad',
                'date': '08 Nov 2025 | 09:00 hrs',
                'price': 1200.00,
                'qty': 2,
                'image': self._scan_asset('imagen2')
            },
            {
                'title': 'Clase de cocina tradicional',
                'type': 'Actividad',
                'date': '10 Nov 2025 | 11:30 hrs',
                'price': 950.00,
                'qty': 1,
                'image': self._scan_asset('Resena1')
            },
        ]

        list_frame = tk.Frame(self.content_frame, bg='white')
        list_frame.pack(fill='both', expand=True)

        for item in cart_items:
            self._create_cart_card(list_frame, item)

        self._build_summary()

    def _create_cart_card(self, parent, data):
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
        tk.Label(info, text=data['date'], font=('Arial', 11), bg=CARD_BG, fg='#777').pack(anchor='w', pady=(4, 0))

        qty_frame = tk.Frame(info, bg=CARD_BG)
        qty_frame.pack(anchor='w', pady=(8, 0))
        tk.Label(qty_frame, text='Cantidad', bg=CARD_BG, fg='#555').pack(side='left')
        qty_var = tk.IntVar(value=data.get('qty', 1))
        spin = tk.Spinbox(qty_frame, from_=1, to=10, width=3, textvariable=qty_var,
                          command=self._update_total, justify='center')
        spin.pack(side='left', padx=(6, 0))
        spin.bind('<KeyRelease>', lambda e: self._update_total())
        spin.bind('<FocusOut>', lambda e: self._update_total())

        price_frame = tk.Frame(info, bg=CARD_BG)
        price_frame.pack(anchor='w', pady=(6, 0))
        tk.Label(price_frame, text='Precio unitario:', bg=CARD_BG, fg='#555').pack(side='left')
        tk.Label(price_frame, text=f"$ {data['price']:.2f} MXN", bg=CARD_BG, fg='#23324f', font=('Arial', 12, 'bold')).pack(side='left', padx=(6, 0))

        actions = tk.Frame(card, bg='#f6f6f7')
        actions.pack(fill='x')
        ttk.Button(actions, text='Mover a favoritos', command=lambda d=data: self._move_to_favorites(d)).pack(side='left', padx=12, pady=10)
        entry = {'data': data, 'qty_var': qty_var, 'frame': card}
        ttk.Button(actions, text='Eliminar', command=lambda e=entry: self._remove_item(e)).pack(side='right', padx=12)

        self.cart_entries.append(entry)

    def _build_summary(self):
        summary = tk.Frame(self.content_frame, bg='#f4f5fb', bd=1, relief='solid')
        summary.pack(fill='x', pady=(4, 12))

        tk.Label(summary, text='Resumen de compra', bg='#f4f5fb', fg='#23324f', font=('Arial', 15, 'bold')).pack(anchor='w', padx=14, pady=(12, 6))

        self.subtotal_var = tk.StringVar(value='$ 0.00 MXN')
        self.taxes_var = tk.StringVar(value='$ 0.00 MXN')
        self.total_var = tk.StringVar(value='$ 0.00 MXN')

        grid = tk.Frame(summary, bg='#f4f5fb')
        grid.pack(fill='x', padx=14)
        tk.Label(grid, text='Subtotal', bg='#f4f5fb', fg='#555').grid(row=0, column=0, sticky='w')
        tk.Label(grid, textvariable=self.subtotal_var, bg='#f4f5fb', fg='#1f2d4a').grid(row=0, column=1, sticky='e')
        tk.Label(grid, text='Impuestos (16%)', bg='#f4f5fb', fg='#555').grid(row=1, column=0, sticky='w', pady=(4, 0))
        tk.Label(grid, textvariable=self.taxes_var, bg='#f4f5fb', fg='#1f2d4a').grid(row=1, column=1, sticky='e', pady=(4, 0))
        ttk.Separator(grid, orient='horizontal').grid(row=2, column=0, columnspan=2, sticky='ew', pady=6)
        tk.Label(grid, text='Total', bg='#f4f5fb', fg='#23324f', font=('Arial', 13, 'bold')).grid(row=3, column=0, sticky='w')
        tk.Label(grid, textvariable=self.total_var, bg='#f4f5fb', fg='#23324f', font=('Arial', 13, 'bold')).grid(row=3, column=1, sticky='e')

        ttk.Button(summary, text='Proceder al pago', command=self._checkout).pack(fill='x', padx=14, pady=(10, 14))
        self._update_total()

    # ------------------------------------------------------------------
    def _update_total(self):
        subtotal = 0.0
        for entry in self.cart_entries:
            data = entry['data']
            try:
                qty = int(entry['qty_var'].get())
            except (tk.TclError, ValueError):
                qty = 1
            qty = max(1, qty)
            entry['qty_var'].set(qty)
            subtotal += data['price'] * qty
        taxes = subtotal * 0.16
        total = subtotal + taxes
        self.subtotal_var.set(f'$ {subtotal:,.2f} MXN')
        self.taxes_var.set(f'$ {taxes:,.2f} MXN')
        self.total_var.set(f'$ {total:,.2f} MXN')

    def _remove_item(self, entry):
        data = entry['data']
        if messagebox.askyesno('Eliminar', f"Quitar '{data['title']}' del carrito?"):
            entry['frame'].destroy()
            self.cart_entries = [e for e in self.cart_entries if e is not entry]
            self._update_total()

    def _move_to_favorites(self, data):
        messagebox.showinfo('Favoritos', f"Se añadio '{data['title']}' a tus favoritos.")

    def _checkout(self):
        messagebox.showinfo('Pago', 'Redirigiendo al proceso de pago seguro...')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 18 - Compras')
    app = Screen18(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
