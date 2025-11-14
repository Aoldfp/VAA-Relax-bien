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


class Screen19(tk.Frame):
    """Pantalla de Ayuda y soporte."""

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

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_help()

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
        return translate_text(self, 'title_support', 'Ayuda')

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
    def _populate_help(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text='Centro de Ayuda', bg='white', fg='#23324f',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Encuentra respuestas, contacta soporte o inicia un chat en linea.',
                 bg='white', fg='#555', font=('Arial', 9)).pack(anchor='w', pady=(4, 0))

        banner_path = self._scan_asset('signo-de-interrogacion')
        if banner_path and os.path.exists(banner_path):
            try:
                img = Image.open(banner_path).convert('RGB')
                w, h = img.size
                scale = min(380 / w, 180 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                tk.Label(self.content_frame, image=photo, bg='white').pack(pady=(0, 12))
            except Exception:
                pass

        self._build_faq_section()
        self._build_support_cards()
        self._build_contact_section()

    def _build_faq_section(self):
        faq_card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        faq_card.pack(fill='x', pady=12)
        tk.Label(faq_card, text='Preguntas frecuentes', bg=CARD_BG, fg='#1f2d4a',
                 font=('Arial', 15, 'bold')).pack(anchor='w', padx=14, pady=(12, 6))

        faqs = [
            ('¿Como modifico una reserva?', 'Ve a Mis reservas > seleccionar reserva > boton Modificar.'),
            ('¿Como solicito un reembolso?', 'En el historial de reservas selecciona Solicitar reembolso.'),
            ('¿Como cambio el idioma?', 'En Ajustes > Preferencias selecciona el idioma deseado.'),
        ]
        for question, answer in faqs:
            self._create_faq_item(faq_card, question, answer)

    def _create_faq_item(self, parent, question, answer):
        container = tk.Frame(parent, bg=CARD_BG)
        container.pack(fill='x', padx=14, pady=4)

        header = tk.Frame(container, bg=CARD_BG)
        header.pack(fill='x')
        answer_frame = tk.Frame(container, bg=CARD_BG)

        answer_label = tk.Label(answer_frame, text=answer, wraplength=360, justify='left',
                                bg=CARD_BG, fg='#555', font=('Arial', 11))
        answer_label.pack(anchor='w', pady=(4, 6))

        def toggle():
            if answer_frame.winfo_ismapped():
                answer_frame.pack_forget()
                btn.config(text='+')
            else:
                answer_frame.pack(fill='x')
                btn.config(text='-')

        btn = tk.Button(header, text='+', width=2, command=toggle)
        btn.pack(side='left')
        tk.Label(header, text=question, bg=CARD_BG, fg='#23324f', font=('Arial', 12, 'bold')).pack(side='left', padx=(6, 0))

    def _build_support_cards(self):
        grid = tk.Frame(self.content_frame, bg='white')
        grid.pack(fill='x', pady=12)

        cards = [
            {
                'title': 'Chat en linea',
                'desc': 'Habla con un especialista ahora mismo. Disponible 24/7.',
                'action': lambda: messagebox.showinfo('Chat', 'Abriendo chat en linea...')
            },
            {
                'title': 'Tickets de soporte',
                'desc': 'Reporta un problema y da seguimiento desde tu correo.',
                'action': lambda: messagebox.showinfo('Soporte', 'Redirigiendo al portal de tickets...')
            },
            {
                'title': 'Centro de ayuda',
                'desc': 'Consulta articulos, guias y recomendaciones paso a paso.',
                'action': lambda: messagebox.showinfo('Centro de ayuda', 'Abriendo base de conocimientos...')
            },
        ]

        for card_data in cards:
            card = tk.Frame(grid, bg=CARD_BG, bd=1, relief='solid')
            card.pack(fill='x', pady=6)
            tk.Label(card, text=card_data['title'], bg=CARD_BG, fg='#20324f', font=('Arial', 14, 'bold')).pack(anchor='w', padx=14, pady=(10, 4))
            tk.Label(card, text=card_data['desc'], bg=CARD_BG, fg='#555', wraplength=360, justify='left').pack(anchor='w', padx=14)
            ttk.Button(card, text='Abrir', command=card_data['action']).pack(anchor='e', padx=14, pady=10)

    def _build_contact_section(self):
        card = tk.Frame(self.content_frame, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=12)

        tk.Label(card, text='Contacto', bg=CARD_BG, fg='#1f2d4a', font=('Arial', 15, 'bold')).pack(anchor='w', padx=14, pady=(12, 6))
        tk.Label(card, text='Estamos disponibles para ayudarte en los siguientes canales:',
                 bg=CARD_BG, fg='#555', font=('Arial', 11)).pack(anchor='w', padx=14)

        info = [
            ('Telefono', '+52 55 1234 5678 (Lun-Dom 08:00 a 22:00)'),
            ('Correo', 'soporte@vaa-relax.com'),
            ('WhatsApp', '+52 55 8765 4321'),
        ]
        for label, value in info:
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill='x', padx=14, pady=4)
            tk.Label(row, text=f'{label}:', bg=CARD_BG, fg='#23324f', font=('Arial', 11, 'bold')).pack(side='left')
            tk.Label(row, text=value, bg=CARD_BG, fg='#555', font=('Arial', 11)).pack(side='left', padx=(6, 0))

        ttk.Button(card, text='Enviar solicitud', command=lambda: messagebox.showinfo('Solicitud', 'Formulario en desarrollo.')).pack(anchor='e', padx=14, pady=(8, 12))


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 19 - Ayuda')
    app = Screen19(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
