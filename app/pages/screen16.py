import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os
import unicodedata
import datetime as dt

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


class Screen16(tk.Frame):
    """Pantalla de 'Compartidos' con fotos, lugares y actividades."""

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
        self.saved_items = set()
        self.report_log = []
        self._init_shared_data()

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._build_filters()
        self._render_sections()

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
        return translate_text(self, 'title_shared', 'Compartidos')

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
    def _build_filters(self):
        controls = tk.Frame(self.content_frame, bg='white')
        controls.pack(fill='x', pady=(0, 12))

        tk.Label(controls, text='Buscar:', bg='white', fg='#444').pack(side='left')
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls, textvariable=self.search_var, bg='#f6f6f9', relief='flat', width=26)
        search_entry.pack(side='left', padx=(6, 12))
        search_entry.bind('<KeyRelease>', lambda _e: self._render_sections())

        tk.Label(controls, text='Tipo:', bg='white', fg='#444').pack(side='left')
        self.type_var = tk.StringVar(value='Todos')
        type_combo = ttk.Combobox(
            controls,
            textvariable=self.type_var,
            values=['Todos', 'Fotos', 'Lugares', 'Actividades'],
            state='readonly',
            width=14,
        )
        type_combo.pack(side='left')
        type_combo.bind('<<ComboboxSelected>>', lambda _e: self._render_sections())

        ttk.Button(controls, text='Compartir algo nuevo',
                   command=lambda: self._share_new(self.type_var.get().lower())).pack(side='right')

    def _render_sections(self):
        self.preview_refs = []
        if hasattr(self, '_sections_frame'):
            self._sections_frame.destroy()
        self._sections_frame = tk.Frame(self.content_frame, bg='white')
        self._sections_frame.pack(fill='both', expand=True)

        intro = tk.Frame(self._sections_frame, bg='white')
        intro.pack(fill='x', pady=(0, 14))
        tk.Label(intro, text='Descubre lo más reciente', bg='white', fg='#22324f',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(intro, text='Explora fotos, lugares y actividades compartidas por la comunidad.',
                 bg='white', fg='#555', font=('Arial', 11)).pack(anchor='w', pady=(4, 0))

        sections = [
            ('Fotos compartidas', '#eef2ff', 'fotos'),
            ('Lugares guardados', '#f5f0ff', 'lugares'),
            ('Actividades recomendadas', '#e9f7f3', 'actividades'),
        ]

        for title, color, category in sections:
            items = [item for item in self.shared_items if item['category'] == category and self._match_filters(item)]
            self._build_section(title, color, category, items)

    def _build_section(self, title, badge_color, category, items):
        section = tk.Frame(self._sections_frame, bg='white')
        section.pack(fill='x', pady=(12, 6))

        title_row = tk.Frame(section, bg='white')
        title_row.pack(fill='x', pady=(0, 6))
        tk.Label(title_row, text=title, bg='white', fg='#23324f', font=('Arial', 15, 'bold')).pack(side='left')
        ttk.Button(title_row, text='Compartir nuevo', command=lambda: self._share_new(category)).pack(side='right')

        if not items:
            tk.Label(section, text='Sin contenidos en esta categoría.', bg='white', fg='#777',
                     font=('Arial', 10, 'italic')).pack(fill='x', pady=6)
            return

        for item in items:
            self._create_share_card(section, item, badge_color)

    def _create_share_card(self, parent, data, badge_color):
        card = tk.Frame(parent, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=10)

        header = tk.Frame(card, bg=badge_color)
        header.pack(fill='x')
        tk.Label(header, text=f"{data['user']} · {data['created_at'].strftime('%d %b %Y')}",
                 bg=badge_color, fg='#25324f', font=('Arial', 11, 'bold')).pack(side='left', padx=12, pady=6)
        save_text = 'Guardado' if data['id'] in self.saved_items else 'Guardar'
        ttk.Button(header, text=save_text, command=lambda d=data: self._save_shared(d)).pack(side='right', padx=12, pady=4)

        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill='x', padx=14, pady=12)

        img_path = data.get('image')
        if img_path and os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                w, h = img.size
                scale = min(150 / w, 120 / h, 1)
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

        tk.Label(info, text=data['title'], font=('Arial', 14, 'bold'), bg=CARD_BG, fg='#1f2d4a').pack(anchor='w')
        tk.Label(info, text=data['description'], font=('Arial', 11), bg=CARD_BG, fg='#555',
                 wraplength=260, justify='left').pack(anchor='w', pady=(6, 4))
        tk.Label(info, text=f"Likes: {data['likes']}", bg=CARD_BG, fg='#345').pack(anchor='w')

        tags_frame = tk.Frame(info, bg=CARD_BG)
        tags_frame.pack(anchor='w', pady=(6, 2))
        for tag in data.get('tags', []):
            tk.Label(tags_frame, text=tag, bg=badge_color, fg='#2d3b5d',
                     font=('Arial', 10), padx=8, pady=2).pack(side='left', padx=4)

        actions = tk.Frame(card, bg='#f6f6f7')
        actions.pack(fill='x')
        ttk.Button(actions, text='Ver detalles', command=lambda d=data: self._show_details(d)).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text='Me gusta', command=lambda d=data: self._toggle_like(d)).pack(side='left')
        ttk.Button(actions, text='Reportar', command=lambda d=data: self._report_item(d)).pack(side='right', padx=12)

    # ------------------------------------------------------------------
    def _share_new(self, category):
        dialog = tk.Toplevel(self)
        dialog.title('Compartir contenido')
        dialog.configure(bg='white')
        dialog.geometry('360x420')

        tk.Label(dialog, text='Nuevo contenido compartido', bg='white', fg='#1f2d4a',
                 font=('Arial', 14, 'bold')).pack(pady=10)

        type_var = tk.StringVar(value=category if category in ('fotos', 'lugares', 'actividades') else 'fotos')
        tk.Label(dialog, text='Tipo', bg='white', fg='#444').pack(anchor='w', padx=14)
        ttk.Combobox(dialog, textvariable=type_var,
                    values=['fotos', 'lugares', 'actividades'], state='readonly').pack(fill='x', padx=14, pady=(0, 6))

        def entry_field(label):
            frame = tk.Frame(dialog, bg='white')
            frame.pack(fill='x', padx=14, pady=4)
            tk.Label(frame, text=label, bg='white', fg='#444').pack(anchor='w')
            ent = tk.Entry(frame, bg='#f6f6f9', relief='flat')
            ent.pack(fill='x')
            return ent

        title_entry = entry_field('Título')
        user_entry = entry_field('Autor')
        tags_entry = entry_field('Etiquetas (coma)')

        tk.Label(dialog, text='Descripción', bg='white', fg='#444').pack(anchor='w', padx=14)
        desc_text = tk.Text(dialog, height=4, bg='#f6f6f9', relief='flat')
        desc_text.pack(fill='x', padx=14, pady=4)

        image_var = tk.StringVar()
        image_frame = tk.Frame(dialog, bg='white')
        image_frame.pack(fill='x', padx=14, pady=4)
        tk.Entry(image_frame, textvariable=image_var, bg='#f6f6f9', relief='flat').pack(side='left', fill='x', expand=True)

        preview_label = tk.Label(dialog, bg='white', fg='#666', text='Sin imagen seleccionada')
        preview_label.pack(pady=(4, 0))

        def choose_image():
            self._select_image(image_var)
            path = image_var.get()
            if path and os.path.exists(path):
                try:
                    img = Image.open(path).convert('RGB')
                    w, h = img.size
                    scale = min(240 / w, 160 / h, 1)
                    if scale != 1:
                        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    preview_label.configure(image=photo, text='')
                    preview_label.image = photo
                except Exception:
                    preview_label.configure(image='', text='No se pudo previsualizar la imagen.')

        ttk.Button(image_frame, text='Imagen', command=choose_image).pack(side='left', padx=6)

        def save():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning('Compartir', 'Agrega un título.')
                return
            new_item = {
                'id': f'share-{len(self.shared_items)+1:03d}',
                'title': title,
                'user': user_entry.get().strip() or 'Tú',
                'description': desc_text.get('1.0', 'end').strip(),
                'tags': [t.strip() for t in tags_entry.get().split(',') if t.strip()],
                'category': type_var.get() if type_var.get() in ('fotos', 'lugares', 'actividades') else 'fotos',
                'image': image_var.get() if os.path.exists(image_var.get()) else None,
                'likes': 0,
                'created_at': dt.datetime.now(),
            }
            self.shared_items.insert(0, new_item)
            dialog.destroy()
            self._render_sections()

        ttk.Button(dialog, text='Publicar', command=save).pack(pady=10)

    def _select_image(self, var):
        path = filedialog.askopenfilename(
            title='Selecciona imagen',
            filetypes=[('Imágenes', '*.png;*.jpg;*.jpeg')]
        )
        if path:
            var.set(path)

    def _save_shared(self, data):
        if data['id'] in self.saved_items:
            self.saved_items.remove(data['id'])
            messagebox.showinfo('Guardado', f"Quitaste '{data['title']}' de tus guardados.")
        else:
            self.saved_items.add(data['id'])
            messagebox.showinfo('Guardado', f"Se añadió '{data['title']}' a tus guardados.")
        self._render_sections()

    def _toggle_like(self, data):
        data['likes'] += 1
        messagebox.showinfo('Gracias', f"Te gustó '{data['title']}'. Total likes: {data['likes']}")

    def _show_details(self, data):
        win = tk.Toplevel(self)
        win.title(data['title'])
        win.configure(bg='white')
        win.geometry('360x420')
        tk.Label(win, text=data['title'], font=('Arial', 15, 'bold'), bg='white', fg='#1f2d4a').pack(pady=(12, 4))
        tk.Label(win, text=f"{data['user']} · {data['created_at'].strftime('%d %b %Y')}", bg='white', fg='#666').pack()
        tk.Label(win, text=f"Likes: {data['likes']}", bg='white', fg='#444').pack()

        if data.get('image') and os.path.exists(data['image']):
            try:
                img = Image.open(data['image']).convert('RGB')
                w, h = img.size
                scale = min(320 / w, 220 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                tk.Label(win, image=photo, bg='white').pack(pady=6)
            except Exception:
                pass

        desc = tk.Text(win, height=5, bg='#f6f6f9', wrap='word')
        desc.pack(fill='both', padx=12, pady=6)
        desc.insert('1.0', data['description'])
        desc.configure(state='disabled')
        tk.Label(win, text='Tags: ' + ', '.join(data.get('tags', [])), bg='white', fg='#345').pack()
        ttk.Button(win, text='Cerrar', command=win.destroy).pack(pady=10)

    def _report_item(self, data):
        dialog = tk.Toplevel(self)
        dialog.title('Reportar contenido')
        dialog.configure(bg='white')
        dialog.geometry('320x240')
        tk.Label(dialog, text=f"Reportar '{data['title']}'", bg='white', fg='#1f2d4a',
                 font=('Arial', 12, 'bold')).pack(pady=10)
        reason_var = tk.StringVar(value='Contenido inapropiado')
        ttk.Combobox(dialog, textvariable=reason_var,
                     values=['Contenido inapropiado', 'Información falsa', 'Spam', 'Otro'],
                     state='readonly').pack(fill='x', padx=12)
        detail = tk.Text(dialog, height=4, bg='#f6f6f9')
        detail.pack(fill='x', padx=12, pady=8)

        def submit():
            self.report_log.append({
                'id': data['id'],
                'reason': reason_var.get(),
                'detail': detail.get('1.0', 'end').strip(),
                'date': dt.datetime.now(),
            })
            dialog.destroy()
            messagebox.showinfo('Reporte', 'Gracias por enviarnos tu reporte.')

        ttk.Button(dialog, text='Enviar reporte', command=submit).pack(pady=6)

    # ------------------------------------------------------------------
    def _match_filters(self, item):
        text = self.search_var.get().strip().lower()
        if text and text not in item['title'].lower() and text not in item['description'].lower():
            return False
        selected = self.type_var.get().lower()
        if selected != 'todos':
            mapping = {'fotos': 'fotos', 'lugares': 'lugares', 'actividades': 'actividades'}
            if item['category'] != mapping.get(selected, item['category']):
                return False
        return True

    def _init_shared_data(self):
        base_items = [
            {
                'id': 'share-001',
                'title': 'Atardecer en Bahía Serena',
                'user': 'Adolfo',
                'description': 'La mejor vista desde el camastro privado.',
                'tags': ['Playa', 'Relax'],
                'category': 'fotos',
                'image': 'imagen1',
                'likes': 42,
                'created_at': dt.datetime(2025, 10, 15),
            },
            {
                'id': 'share-002',
                'title': 'Snorkel Arrecife Azul',
                'user': 'Anonymous',
                'description': 'La claridad del agua es increíble.',
                'tags': ['Aventura', 'Snorkel'],
                'category': 'fotos',
                'image': 'imagen2',
                'likes': 18,
                'created_at': dt.datetime(2025, 9, 28),
            },
            {
                'id': 'share-003',
                'title': 'Hotel Paraíso Boutique',
                'user': 'Lilia',
                'description': 'Un rincón boutique con cocina de autor en Tulum.',
                'tags': ['Hotel', 'Gastronomía'],
                'category': 'lugares',
                'image': 'imagen3',
                'likes': 33,
                'created_at': dt.datetime(2025, 9, 10),
            },
            {
                'id': 'share-004',
                'title': 'Ruta en bici por Valle de Bravo',
                'user': 'Adolfo',
                'description': 'Circuito guiado con miradores panorámicos.',
                'tags': ['Outdoor', 'Familiar'],
                'category': 'lugares',
                'image': 'Resena2',
                'likes': 21,
                'created_at': dt.datetime(2025, 8, 22),
            },
            {
                'id': 'share-005',
                'title': 'Clase de cocina tradicional',
                'user': 'Adolfo',
                'description': 'Aprende recetas locales y degusta tus platillos.',
                'tags': ['Cultura', 'Gastronomía'],
                'category': 'actividades',
                'image': 'Resena1',
                'likes': 29,
                'created_at': dt.datetime(2025, 7, 30),
            },
            {
                'id': 'share-006',
                'title': 'Paseo en lancha al atardecer',
                'user': 'Equipo VAA',
                'description': 'Se comparte la ubicación exacta para repetirlo.',
                'tags': ['Romántico', 'Sunset'],
                'category': 'actividades',
                'image': 'imagen2',
                'likes': 51,
                'created_at': dt.datetime(2025, 7, 12),
            },
        ]
        for item in base_items:
            item['image'] = self._scan_asset(item['image'])
        self.shared_items = base_items

    def _normalize(self, text: str):
        return ''.join(ch for ch in unicodedata.normalize('NFD', text)
                       if unicodedata.category(ch) != 'Mn').lower()

    def _scan_asset(self, name_root: str):
        if not name_root:
            return None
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


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 16 - Compartidos')
    app = Screen16(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x820')
    root.mainloop()
