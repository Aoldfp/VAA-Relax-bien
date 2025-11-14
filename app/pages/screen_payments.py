import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os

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


class ScreenPayments(tk.Frame):
    """Centro de pagos y reembolsos."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.accent_color = get_accent_color(self, DEFAULT_ACCENT)
        self._current_lang = get_language(self)

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._build_sections()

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
        return translate_text(self, 'title_payments', 'Pagos y reembolsos')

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
    def _build_sections(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Centro de pagos', bg='white', fg='#203357',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Elige tu método preferido para completar pagos o solicitar reembolsos.',
                 bg='white', fg='#666', font=('Arial', 10)).pack(anchor='w', pady=(4, 0))

        self._build_transfer_section()
        self._build_card_section()
        self._build_cash_section()
        self._build_refund_section()

        ttk.Button(self.content_frame, text='Cancelar y volver a Mis reservas',
                   command=lambda: self._navigate('reservations')).pack(pady=16)

    def _build_transfer_section(self):
        card = self._section_card('Transferencia bancaria')
        instructions = (
            "Banco: VAA Bank\n"
            "Cuenta: 0123 4567 8901\n"
            "CLABE: 012345678901234567\n"
            "Concepto: Usa tu número de reserva."
        )
        tk.Label(card, text=instructions, bg=CARD_BG, fg='#1b2c44', justify='left').pack(anchor='w', pady=(6, 6))

        btns = tk.Frame(card, bg=CARD_BG)
        btns.pack(fill='x')
        ttk.Button(btns, text='Subir comprobante', command=self._upload_receipt).pack(side='left', padx=(0, 8))
        ttk.Button(btns, text='Enviar comprobante', command=lambda: messagebox.showinfo(
            'Transferencia', 'Recibimos tu comprobante, lo validaremos en 24 horas.'
        )).pack(side='left')

    def _build_card_section(self):
        card = self._section_card('Pago con tarjeta')
        form = tk.Frame(card, bg=CARD_BG)
        form.pack(fill='x', pady=4)

        self.card_number = tk.Entry(form, bg='#f6f6f9', relief='flat')
        self.card_number.insert(0, 'Número de tarjeta')
        self.card_number.pack(fill='x', pady=2)

        row = tk.Frame(form, bg=CARD_BG)
        row.pack(fill='x', pady=2)
        self.card_exp = tk.Entry(row, bg='#f6f6f9', relief='flat')
        self.card_exp.insert(0, 'MM/AA')
        self.card_exp.pack(side='left', fill='x', expand=True, pady=2)

        self.card_cvv = tk.Entry(row, bg='#f6f6f9', relief='flat', show='*')
        self.card_cvv.insert(0, 'CVV')
        self.card_cvv.pack(side='left', fill='x', expand=True, padx=(6, 0))

        ttk.Button(card, text='Procesar pago', command=self._process_card_payment).pack(pady=(6, 0))

    def _build_cash_section(self):
        card = self._section_card('Pago en efectivo')
        tk.Label(card, text='Genera una referencia y paga en una tienda participante.', bg=CARD_BG,
                 fg='#1b2c44').pack(anchor='w')
        ttk.Button(card, text='Generar referencia', command=lambda: messagebox.showinfo(
            'Referencia', 'Tu referencia se envió por correo.'
        )).pack(pady=(6, 0))

    def _build_refund_section(self):
        card = self._section_card('Reembolsos')
        tk.Label(card, text='Selecciona el motivo del reembolso y nuestro equipo validará tu caso.',
                 bg=CARD_BG, fg='#1b2c44').pack(anchor='w')
        reasons = ttk.Combobox(card, values=['Cancelación anticipada', 'Doble cargo', 'Otro'], state='readonly')
        reasons.current(0)
        reasons.pack(fill='x', pady=6)
        ttk.Button(card, text='Solicitar reembolso', command=lambda: messagebox.showinfo(
            'Reembolso', 'Tu solicitud fue enviada, recibirás respuesta en 48 horas.'
        )).pack()

    def _section_card(self, title):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=8)
        tk.Label(card, text=title, font=('Arial', 14, 'bold'), bg=CARD_BG, fg='#213456').pack(anchor='w', padx=12, pady=(10, 4))
        return card

    def _upload_receipt(self):
        path = filedialog.askopenfilename(title='Selecciona tu comprobante', filetypes=[('PDF', '*.pdf'), ('Imagen', '*.png;*.jpg')])
        if path:
            messagebox.showinfo('Comprobante', f'Archivo listo para enviar:\n{path}')

    def _process_card_payment(self):
        if not self.card_number.get().strip().isdigit():
            messagebox.showerror('Tarjeta', 'Ingresa un número válido.')
            return
        messagebox.showinfo('Tarjeta', 'Pago procesado correctamente.')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pagos y reembolsos')
    app = ScreenPayments(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x820')
    root.mainloop()
