import tkinter as tk
from tkinter import ttk, messagebox
import os

try:
    from ..app_preferences import DEFAULT_APP_PREFERENCES, clone_preferences
except ImportError:
    from app_preferences import DEFAULT_APP_PREFERENCES, clone_preferences

LANG_CHOICES = [
    ('es', 'Espanol'),
    ('en', 'English'),
    ('pt', 'Portugues'),
]
LANG_LABEL_TO_CODE = {label: code for code, label in LANG_CHOICES}
LANG_CODE_TO_LABEL = {code: label for code, label in LANG_CHOICES}

LANG_TEXTS = {
    'es': {
        'title': 'Ajustes',
        'general_title': 'Configuracion general',
        'general_subtitle': 'Administra tu cuenta, ajusta el idioma y controla tus notificaciones.',
        'account_section': 'Cuenta',
        'name': 'Nombre',
        'email': 'Correo',
        'phone': 'Telefono',
        'save_changes': 'Guardar cambios',
        'delete_account': 'Eliminar cuenta',
        'preferences_section': 'Preferencias',
        'language': 'Idioma',
        'language_hint': 'Selecciona tu idioma preferido.',
        'notifications': 'Notificaciones',
        'notifications_hint_on': 'Recibiras avisos importantes.',
        'notifications_hint_off': 'Las notificaciones estan desactivadas.',
        'promos': 'Recibir promociones',
        'reminders': 'Recordatorios de reservas',
        'security_alerts': 'Alertas de seguridad',
        'theme': 'Tema',
        'light_theme': 'Claro',
        'dark_theme': 'Oscuro',
        'accent': 'Color de la app',
        'accent_hint': 'Define el acento de toda la interfaz.',
        'security_section': 'Seguridad',
        'change_password': 'Cambiar contrasena',
        'two_factor': 'Activar verificacion en dos pasos',
        'devices': 'Dispositivos conectados',
        'recent_access': 'Ultimos accesos',
        'account_saved': 'Datos actualizados.',
        'account_delete_warning': 'Contacta a soporte para eliminar tu cuenta.',
        'notifications_title': 'Notificaciones',
        'notifications_updated': 'Tus preferencias quedaron guardadas.',
        'language_changed': 'Listo, ya traducimos la interfaz.',
        'theme_changed': 'Tema aplicado correctamente.',
        'accent_changed': 'Actualizamos el color principal.',
        'security_placeholder': 'Te enviaremos instrucciones pronto.',
    },
    'en': {
        'title': 'Settings',
        'general_title': 'General settings',
        'general_subtitle': 'Manage your account, preferred language and notifications.',
        'account_section': 'Account',
        'name': 'Name',
        'email': 'Email',
        'phone': 'Phone',
        'save_changes': 'Save changes',
        'delete_account': 'Delete account',
        'preferences_section': 'Preferences',
        'language': 'Language',
        'language_hint': 'Pick your preferred language.',
        'notifications': 'Notifications',
        'notifications_hint_on': 'You will keep receiving alerts.',
        'notifications_hint_off': 'Notifications are currently off.',
        'promos': 'Receive promotions',
        'reminders': 'Booking reminders',
        'security_alerts': 'Security alerts',
        'theme': 'Theme',
        'light_theme': 'Light',
        'dark_theme': 'Dark',
        'accent': 'App accent',
        'accent_hint': 'Customize the highlight color across the app.',
        'security_section': 'Security',
        'change_password': 'Change password',
        'two_factor': 'Enable two-factor verification',
        'devices': 'Connected devices',
        'recent_access': 'Recent access',
        'account_saved': 'Profile updated.',
        'account_delete_warning': 'Please contact support to delete your account.',
        'notifications_title': 'Notifications',
        'notifications_updated': 'We saved your notification settings.',
        'language_changed': 'Great! The interface is now translated.',
        'theme_changed': 'Theme applied successfully.',
        'accent_changed': 'Accent color updated.',
        'security_placeholder': 'We will send you the instructions shortly.',
    },
    'pt': {
        'title': 'Configuracoes',
        'general_title': 'Configuracoes gerais',
        'general_subtitle': 'Gerencie sua conta, idioma preferido e notificacoes.',
        'account_section': 'Conta',
        'name': 'Nome',
        'email': 'Email',
        'phone': 'Telefone',
        'save_changes': 'Salvar alteracoes',
        'delete_account': 'Excluir conta',
        'preferences_section': 'Preferencias',
        'language': 'Idioma',
        'language_hint': 'Escolha o idioma da interface.',
        'notifications': 'Notificacoes',
        'notifications_hint_on': 'Voce continuara recebendo alertas.',
        'notifications_hint_off': 'As notificacoes estao desativadas.',
        'promos': 'Receber promocoes',
        'reminders': 'Lembretes de reservas',
        'security_alerts': 'Alertas de seguranca',
        'theme': 'Tema',
        'light_theme': 'Claro',
        'dark_theme': 'Escuro',
        'accent': 'Cor do app',
        'accent_hint': 'Personalize a cor de destaque.',
        'security_section': 'Seguranca',
        'change_password': 'Alterar senha',
        'two_factor': 'Ativar verificacao em duas etapas',
        'devices': 'Dispositivos conectados',
        'recent_access': 'Ultimos acessos',
        'account_saved': 'Dados atualizados.',
        'account_delete_warning': 'Entre em contato com o suporte para excluir sua conta.',
        'notifications_title': 'Notificacoes',
        'notifications_updated': 'Preferencias salvas com sucesso.',
        'language_changed': 'Interface traduzida.',
        'theme_changed': 'Tema aplicado.',
        'accent_changed': 'Cor de destaque atualizada.',
        'security_placeholder': 'Enviaremos as instrucoes em instantes.',
    },
}

THEME_STYLES = {
    'light': {
        'bg': '#f7f8fc',
        'card': 'white',
        'surface': '#eef2fb',
        'text': '#1f2d4a',
        'muted': '#5d6575',
        'border': '#dfe5f4',
    },
    'dark': {
        'bg': '#111827',
        'card': '#1f2937',
        'surface': '#0f172a',
        'text': '#f5f6fa',
        'muted': '#9ca3af',
        'border': '#374151',
    },
}

ACCENT_OPTIONS = [
    {'name': 'Ocean', 'value': '#5b78a8'},
    {'name': 'Sunset', 'value': '#ff7b54'},
    {'name': 'Forest', 'value': '#2e8b57'},
    {'name': 'Berry', 'value': '#7b5ba8'},
]

try:
    from .sidebar_theme import apply_sidebar_theme
    from .nav_routes import resolve_sidebar_route, SETTINGS_ROUTE
    from .menu_icon import get_menu_icon
except ImportError:
    from sidebar_theme import apply_sidebar_theme
    from nav_routes import resolve_sidebar_route, SETTINGS_ROUTE
    from menu_icon import get_menu_icon

DEFAULT_ACCENT = DEFAULT_APP_PREFERENCES['accent']
HEADER_COLOR = DEFAULT_ACCENT
DEFAULT_THEME = DEFAULT_APP_PREFERENCES['theme']
SIDEBAR_WIDTH = 233
SIDEBAR_HEIGHT = 620
SIDEBAR_TOP = 12


class Screen17(tk.Frame):
    """Pantalla de Ajustes de la aplicacion."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller

        self.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.assets_dirs = [
            os.path.join(self.root_dir, 'Archivos de pantalla'),
            os.path.join(self.root_dir, 'Archivos pantalla 10'),
        ]

        self._init_state()
        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._render_settings()

    # ------------------------------------------------------------------
    def _init_state(self):
        self.preferences = clone_preferences(self._controller_preferences())
        self.account_vars = {
            'name': tk.StringVar(value='Adolfo Perez'),
            'email': tk.StringVar(value='adolfo@example.com'),
            'phone': tk.StringVar(value='+52 55 1234 5678'),
        }
        self.lang_display_var = tk.StringVar(value=self._lang_label(self.preferences['language']))
        self.theme_var = tk.StringVar(value=self.preferences['theme'])
        self.accent_var = tk.StringVar(value=self.preferences['accent'])
        self.notification_vars = {
            key: tk.BooleanVar(value=value)
            for key, value in self.preferences['notifications'].items()
        }
        self.notification_status = tk.StringVar()
        self.accent_swatches = {}
        self._update_notification_hint()

    def _build_header(self):
        accent = self.preferences['accent']
        header = tk.Frame(self, bg=accent, height=56)
        header.pack(fill='x')
        header.pack_propagate(False)
        self.header = header

        left = tk.Frame(header, bg=accent)
        left.pack(side='left', padx=10)
        self.menu_icon_ref = get_menu_icon(bg_color=accent)
        self.menu_button = tk.Label(left, image=self.menu_icon_ref, bg=accent,
                                    cursor='hand2', borderwidth=0, highlightthickness=0)
        self.menu_button.pack(side='left', padx=(6, 6))
        self.menu_button.bind('<Button-1>', lambda e: self._toggle_sidebar())

        self.header_title = tk.Label(header, text=self._t('title'), bg=accent,
                                     fg='white', font=('Arial', 16, 'bold'))
        self.header_title.place(relx=0.5, rely=0.5, anchor='center')

    def _build_main_canvas(self):
        base_bg = self._style()['bg']
        self.main_canvas = tk.Canvas(self, bg=base_bg, highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=self.vscroll.set)
        self.main_canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self.content_frame = tk.Frame(self.main_canvas, bg=base_bg, padx=16, pady=16)
        self.canvas_window = self.main_canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        self.content_frame.bind('<Configure>', lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all')))
        self.main_canvas.bind('<Configure>', lambda e: self.main_canvas.itemconfigure(self.canvas_window, width=e.width))

    def _build_sidebar(self):
        self._refresh_sidebar_theme()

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

    # ------------------------------------------------------------------
    def _render_settings(self):
        for child in self.content_frame.winfo_children():
            child.destroy()

        self._update_header_text()
        self._update_header_colors()
        style = self._style()
        bg = style['bg']
        self.configure(bg=bg)
        self.main_canvas.configure(bg=bg)
        self.content_frame.configure(bg=bg)

        header_box = tk.Frame(self.content_frame, bg=bg)
        header_box.pack(fill='x', pady=(0, 12))
        tk.Label(header_box, text=self._t('general_title'), bg=bg, fg=style['text'],
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text=self._t('general_subtitle'),
                 bg=bg, fg=style['muted'], font=('Arial', 10)).pack(anchor='w', pady=(4, 0))

        self._build_account_section(style)
        self._build_preference_section(style)
        self._build_security_section(style)
        self._update_notification_hint()

    def _controller_preferences(self):
        controller = getattr(self, 'controller', None)
        if controller and hasattr(controller, 'get_preferences'):
            return controller.get_preferences()
        return DEFAULT_APP_PREFERENCES

    def _build_account_section(self, style):
        card = tk.Frame(
            self.content_frame,
            bg=style['card'],
            bd=1,
            relief='solid',
            highlightbackground=style['border'],
            highlightthickness=1,
        )
        card.pack(fill='x', pady=12)

        tk.Label(card, text=self._t('account_section'), font=('Arial', 15, 'bold'),
                 bg=style['card'], fg=style['text']).pack(anchor='w', padx=14, pady=(12, 6))

        entry_bg = style['surface']
        entry_fg = style['text']
        fields = [
            ('name', 'name'),
            ('email', 'email'),
            ('phone', 'phone'),
        ]
        for label_key, var_key in fields:
            row = tk.Frame(card, bg=style['card'])
            row.pack(fill='x', padx=14, pady=4)
            tk.Label(row, text=self._t(label_key), bg=style['card'],
                     fg=style['muted'], width=12, anchor='w').pack(side='left')
            entry = tk.Entry(row, relief='flat', bg=entry_bg, fg=entry_fg,
                             insertbackground=entry_fg, textvariable=self.account_vars[var_key])
            entry.pack(side='left', fill='x', expand=True, padx=(6, 0))

        actions = tk.Frame(card, bg=style['surface'])
        actions.pack(fill='x', pady=(8, 0))
        ttk.Button(actions, text=self._t('save_changes'),
                   command=self._save_account).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text=self._t('delete_account'),
                   command=self._request_delete).pack(side='right', padx=12)


    def _build_preference_section(self, style):
        card = tk.Frame(
            self.content_frame,
            bg=style['card'],
            bd=1,
            relief='solid',
            highlightbackground=style['border'],
            highlightthickness=1,
        )
        card.pack(fill='x', pady=12)

        tk.Label(card, text=self._t('preferences_section'), font=('Arial', 15, 'bold'),
                 bg=style['card'], fg=style['text']).pack(anchor='w', padx=14, pady=(12, 6))

        lang_row = tk.Frame(card, bg=style['card'])
        lang_row.pack(fill='x', padx=14, pady=6)
        tk.Label(lang_row, text=self._t('language'), bg=style['card'],
                 fg=style['muted'], width=14, anchor='w').pack(side='left')
        lang_selector = ttk.Combobox(
            lang_row,
            textvariable=self.lang_display_var,
            values=[label for _, label in LANG_CHOICES],
            state='readonly',
            width=18,
        )
        lang_selector.pack(side='left')
        lang_selector.bind('<<ComboboxSelected>>', lambda _e: self._handle_language_change())
        tk.Label(card, text=self._t('language_hint'), bg=style['card'],
                 fg=style['muted'], font=('Arial', 9)).pack(anchor='w', padx=14)

        notif_row = tk.Frame(card, bg=style['card'])
        notif_row.pack(fill='x', padx=14, pady=6)
        tk.Label(notif_row, text=self._t('notifications'), bg=style['card'],
                 fg=style['muted'], width=14, anchor='w').pack(side='left')
        checks = tk.Frame(notif_row, bg=style['card'])
        checks.pack(side='left', fill='x', expand=True)
        for key in ('promos', 'reminders', 'security_alerts'):
            ttk.Checkbutton(
                checks,
                text=self._t(key),
                variable=self.notification_vars[key],
                command=lambda k=key: self._on_toggle(k)
            ).pack(anchor='w', pady=2)
        tk.Label(card, textvariable=self.notification_status, bg=style['card'],
                 fg=style['muted'], font=('Arial', 9)).pack(anchor='w', padx=14)

        theme_row = tk.Frame(card, bg=style['card'])
        theme_row.pack(fill='x', padx=14, pady=6)
        tk.Label(theme_row, text=self._t('theme'), bg=style['card'],
                 fg=style['muted'], width=14, anchor='w').pack(side='left')
        ttk.Radiobutton(
            theme_row,
            text=self._t('light_theme'),
            variable=self.theme_var,
            value='light',
            command=lambda: self._set_theme(self.theme_var.get()),
        ).pack(side='left', padx=(0, 6))
        ttk.Radiobutton(
            theme_row,
            text=self._t('dark_theme'),
            variable=self.theme_var,
            value='dark',
            command=lambda: self._set_theme(self.theme_var.get()),
        ).pack(side='left')

        accent_row = tk.Frame(card, bg=style['card'])
        accent_row.pack(fill='x', padx=14, pady=6)
        tk.Label(accent_row, text=self._t('accent'), bg=style['card'],
                 fg=style['muted'], width=14, anchor='w').pack(side='left')
        palette = tk.Frame(accent_row, bg=style['card'])
        palette.pack(side='left', fill='x', expand=True)
        self.accent_swatches = {}
        for option in ACCENT_OPTIONS:
            swatch = tk.Frame(
                palette,
                bg=option['value'],
                width=34,
                height=24,
                cursor='hand2',
                relief='ridge',
                bd=2,
            )
            swatch.pack(side='left', padx=4)
            swatch.pack_propagate(False)
            swatch.bind('<Button-1>', lambda _e, color=option['value']: self._set_accent_color(color))
            inner = tk.Label(swatch, text=' ', bg=option['value'])
            inner.pack(fill='both', expand=True)
            self.accent_swatches[option['value']] = swatch
        self._refresh_accent_swatches()
        tk.Label(card, text=self._t('accent_hint'), bg=style['card'],
                 fg=style['muted'], font=('Arial', 9)).pack(anchor='w', padx=14, pady=(4, 0))


    def _build_security_section(self, style):
        card = tk.Frame(
            self.content_frame,
            bg=style['card'],
            bd=1,
            relief='solid',
            highlightbackground=style['border'],
            highlightthickness=1,
        )
        card.pack(fill='x', pady=12)

        tk.Label(card, text=self._t('security_section'), font=('Arial', 15, 'bold'),
                 bg=style['card'], fg=style['text']).pack(anchor='w', padx=14, pady=(12, 6))

        actions = ['change_password', 'two_factor', 'devices']
        for key in actions:
            ttk.Button(
                card,
                text=self._t(key),
                command=lambda k=key: self._show_security_message(k)
            ).pack(anchor='w', padx=14, pady=6)

        logs = tk.Frame(card, bg=style['surface'])
        logs.pack(fill='x', pady=(10, 0))
        tk.Label(logs, text=self._t('recent_access'), bg=style['surface'],
                 fg=style['muted'], font=('Arial', 11, 'bold')).pack(anchor='w', padx=14, pady=(6, 0))
        history = tk.Listbox(logs, height=4, bg=style['card'], fg=style['text'],
                             highlightthickness=0, selectbackground=self.preferences['accent'])
        history.insert('end', '27/10/2025 21:32 - Web (Chrome)')
        history.insert('end', '26/10/2025 18:05 - iOS App')
        history.insert('end', '25/10/2025 09:11 - Android App')
        history.insert('end', '24/10/2025 12:54 - Web (Firefox)')
        history.pack(fill='x', padx=14, pady=(0, 10))

    # ------------------------------------------------------------------
    def _handle_language_change(self):
        selected = self.lang_display_var.get()
        code = LANG_LABEL_TO_CODE.get(selected, self.preferences['language'])
        self._set_language(code)

    def _set_language(self, code):
        if code == self.preferences['language']:
            return
        self.preferences['language'] = code
        self.lang_display_var.set(self._lang_label(code))
        self._render_settings()
        messagebox.showinfo(self._t('language'), self._t('language_changed'))
        self._broadcast_preferences()

    def _set_theme(self, value):
        if value not in THEME_STYLES:
            return
        if value == self.preferences['theme']:
            return
        self.preferences['theme'] = value
        self.theme_var.set(value)
        self._render_settings()
        messagebox.showinfo(self._t('theme'), self._t('theme_changed'))
        self._broadcast_preferences()

    def _set_accent_color(self, value):
        if value == self.preferences['accent']:
            return
        self.preferences['accent'] = value
        self.accent_var.set(value)
        self._update_header_colors()
        self._refresh_sidebar_theme()
        self._render_settings()
        messagebox.showinfo(self._t('accent'), self._t('accent_changed'))
        self._broadcast_preferences()

    def _save_account(self):
        messagebox.showinfo(self._t('account_section'), self._t('account_saved'))

    def _request_delete(self):
        messagebox.showwarning(self._t('account_section'), self._t('account_delete_warning'))

    def _show_security_message(self, key):
        messagebox.showinfo(
            self._t('security_section'),
            f"{self._t(key)}. {self._t('security_placeholder')}",
        )

    def _on_toggle(self, key):
        self.preferences['notifications'][key] = self.notification_vars[key].get()
        self._update_notification_hint()
        self._broadcast_preferences()

    def _update_notification_hint(self):
        if not hasattr(self, 'notification_status'):
            return
        if any(var.get() for var in self.notification_vars.values()):
            text = self._t('notifications_hint_on')
        else:
            text = self._t('notifications_hint_off')
        self.notification_status.set(text)

    def _refresh_sidebar_theme(self):
        closer = getattr(self, '_sidebar_close_handler', None)
        if callable(closer):
            closer()
        if hasattr(self, 'sidebar'):
            try:
                self.sidebar.destroy()
            except tk.TclError:
                pass
        self.sidebar = apply_sidebar_theme(
            self,
            header_color=self.preferences['accent'],
            width=SIDEBAR_WIDTH,
            height=SIDEBAR_HEIGHT,
            top=SIDEBAR_TOP,
            item_command=self._handle_sidebar_item,
            settings_command=self._handle_settings_click,
        )
        self.sidebar_open = False

    def _update_header_colors(self):
        accent = self.preferences['accent']
        if hasattr(self, 'header'):
            self.header.configure(bg=accent)
        if hasattr(self, 'header_title'):
            self.header_title.configure(bg=accent)
        if hasattr(self, 'menu_button'):
            self.menu_icon_ref = get_menu_icon(bg_color=accent)
            self.menu_button.configure(bg=accent, image=self.menu_icon_ref)

    def _update_header_text(self):
        if hasattr(self, 'header_title'):
            self.header_title.configure(text=self._t('title'))

    def _refresh_accent_swatches(self):
        selected = self.preferences['accent']
        for color, widget in getattr(self, 'accent_swatches', {}).items():
            bd = 3 if color == selected else 1
            relief = 'solid' if color == selected else 'ridge'
            widget.configure(bd=bd, relief=relief)

    def _style(self):
        theme = self.preferences.get('theme', DEFAULT_THEME)
        return THEME_STYLES.get(theme, THEME_STYLES[DEFAULT_THEME])

    def _lang_label(self, code):
        return LANG_CODE_TO_LABEL.get(code, LANG_CODE_TO_LABEL['es'])

    def _t(self, key):
        lang = self.preferences.get('language', 'es')
        bundle = LANG_TEXTS.get(lang, LANG_TEXTS['es'])
        fallback = LANG_TEXTS['es']
        return bundle.get(key, fallback.get(key, key))

    def _broadcast_preferences(self):
        controller = getattr(self, 'controller', None)
        if controller and hasattr(controller, 'apply_preferences'):
            controller.apply_preferences(self.preferences)

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 17 - Ajustes')
    app = Screen17(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
