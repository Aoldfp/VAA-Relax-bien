import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os
import unicodedata
import datetime as dt
import io
import math
import webbrowser
import shutil

try:
    import requests  # type: ignore
except ImportError:  # graceful fallback
    requests = None
    from urllib import request as urllib_request  # type: ignore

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


class Screen14(tk.Frame):
    """Pantalla de "Mis lugares" con destinos favoritos."""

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
        self._load_places()
        self._build_filters()
        self._render_places()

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
        return translate_text(self, 'title_places', 'Mis lugares')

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

    @staticmethod
    def _normalize(text: str):
        return ''.join(ch for ch in unicodedata.normalize('NFD', text)
                       if unicodedata.category(ch) != 'Mn').lower()

    def _populate_places(self):
        header_box = tk.Frame(self.content_frame, bg='white')
        header_box.pack(fill='x', pady=(0, 12))

        tk.Label(header_box, text='Tus destinos favoritos', bg='white', fg='#303a4d',
                 font=('Arial', 18, 'bold')).pack(anchor='w')
        tk.Label(header_box, text='Organiza y retoma los lugares que guardaste para tu proxima aventura.',
                 bg='white', fg='#555', font=('Arial', 8)).pack(anchor='w', pady=(4, 0))

        self.cards_container = tk.Frame(self.content_frame, bg='white')
        self.cards_container.pack(fill='both', expand=True)

    def _build_filters(self):
        filter_box = tk.Frame(self.content_frame, bg='white')
        filter_box.pack(fill='x', pady=(0, 16))
        tk.Label(filter_box, text='Ordenar por:', bg='white', fg='#666').pack(side='left', padx=(0, 8))
        self.order_var = tk.StringVar(value='Fecha agregada')
        order_combo = ttk.Combobox(
            filter_box,
            values=['Fecha agregada', 'Calificacion', 'Precio', 'Popularidad'],
            state='readonly',
            width=18,
            textvariable=self.order_var,
        )
        order_combo.pack(side='left')
        order_combo.bind('<<ComboboxSelected>>', lambda *_: self._render_places())
        ttk.Button(filter_box, text='Agregar nuevo', command=self._open_add_place_dialog).pack(side='right')

        self.cards_container = tk.Frame(self.content_frame, bg='white')
        self.cards_container.pack(fill='both', expand=True)

    def _load_places(self):
        self.places = [
            {
                'id': 1,
                'name': 'Resort Bahía Serena',
                'location': 'Cancún, México',
                'rating': 4.8,
                'price': 5200,
                'currency': 'MXN',
                'tags': ['Todo incluido', 'Spa', 'Playa privada'],
                'image': self._scan_asset('imagen1'),
                'notes': 'Plan ideal para aniversario.',
                'added': dt.datetime(2025, 10, 1),
                'popularity': 98,
                'coords': (21.141, -86.846),
            },
            {
                'id': 2,
                'name': 'Aventura Paseo en Bici',
                'location': 'Valle de Bravo, México',
                'rating': 4.6,
                'price': 950,
                'currency': 'MXN',
                'tags': ['Outdoor', 'Familiar', 'Guía local'],
                'image': self._scan_asset('imagen2'),
                'notes': 'Actividad compartida con amigos.',
                'added': dt.datetime(2025, 9, 14),
                'popularity': 87,
                'coords': (19.195, -100.131),
            },
            {
                'id': 3,
                'name': 'Hotel Paraíso Boutique',
                'location': 'Tulum, México',
                'rating': 4.9,
                'price': 6200,
                'currency': 'MXN',
                'tags': ['Solo adultos', 'Alta cocina', 'Vista al mar'],
                'image': self._scan_asset('imagen3'),
                'notes': 'Perfecto para escapada gourmet.',
                'added': dt.datetime(2025, 8, 20),
                'popularity': 92,
                'coords': (20.211, -87.465),
            },
        ]

    def _render_places(self):
        for child in self.cards_container.winfo_children():
            child.destroy()

        ordered = sorted(self.places, key=self._sort_key_for_current_order, reverse=True)

        self.preview_refs = []
        if not ordered:
            tk.Label(
                self.cards_container,
                text='Aún no tienes favoritos. ¡Agrega tu primer lugar!',
                bg='white',
                fg='#777',
                font=('Arial', 12, 'italic')
            ).pack(pady=40)
            return

        for place in ordered:
            self._create_place_card(place)

    def _create_place_card(self, place):
        card = tk.Frame(self.cards_container, bg=CARD_BG, bd=1, relief='solid')
        card.pack(fill='x', pady=10)

        top = tk.Frame(card, bg=CARD_BG)
        top.pack(fill='x', padx=14, pady=12)

        img_path = place.get('image')
        if img_path and os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                w, h = img.size
                scale = min(160 / w, 120 / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_refs.append(photo)
                tk.Label(top, image=photo, bg=CARD_BG).pack(side='left', padx=(0, 12))
            except Exception:
                tk.Label(top, text='Imagen no disponible', bg=CARD_BG, fg='red').pack(side='left', padx=(0, 12))
        else:
            tk.Label(top, text='Sin imagen', bg=CARD_BG, fg='#888').pack(side='left', padx=(0, 12))

        info = tk.Frame(top, bg=CARD_BG)
        info.pack(side='left', fill='both', expand=True)

        tk.Label(info, text=place['name'], font=('Arial', 15, 'bold'), bg=CARD_BG, fg='#23314d').pack(anchor='w')
        tk.Label(info, text=place['location'], font=('Arial', 11), bg=CARD_BG, fg='#555').pack(anchor='w')

        rating_frame = tk.Frame(info, bg=CARD_BG)
        rating_frame.pack(anchor='w', pady=(6, 2))
        tk.Label(rating_frame, text=f"Rating {place['rating']}", font=('Arial', 12, 'bold'), bg=CARD_BG, fg='#f4a200').pack(side='left')
        tk.Label(rating_frame, text='Mi calificacion', font=('Arial', 11), bg=CARD_BG, fg='#777').pack(side='left', padx=(6, 0))

        tags_frame = tk.Frame(info, bg=CARD_BG)
        tags_frame.pack(anchor='w', pady=(6, 2))
        for tag in place.get('tags', []):
            tk.Label(tags_frame, text=tag, bg='#eef2ff', fg='#354274', font=('Arial', 10), padx=8, pady=2).pack(side='left', padx=4)

        actions = tk.Frame(card, bg='#f5f5f7')
        actions.pack(fill='x')
        ttk.Button(actions, text='Ver detalles', command=lambda p=place: self._show_details(p)).pack(side='left', padx=12, pady=10)
        ttk.Button(actions, text='Ver en mapa', command=lambda p=place: self._show_map(p)).pack(side='left')
        ttk.Button(actions, text='Reservar', command=lambda p=place: self._navigate('reservations')).pack(side='left', padx=6)
        ttk.Button(actions, text='Eliminar favorito', command=lambda p=place: self._remove_place(p)).pack(side='right', padx=12)

    def _show_details(self, place):
        win = tk.Toplevel(self)
        win.title(place['name'])
        win.configure(bg='white')
        win.geometry('360x320')
        win.transient(self.winfo_toplevel())

        tk.Label(win, text=place['name'], font=('Arial', 16, 'bold'), bg='white', fg='#23314d').pack(pady=(12, 4))
        tk.Label(win, text=place['location'], font=('Arial', 11), bg='white', fg='#555').pack()
        tk.Label(win, text=f"Rating: {place['rating']}", font=('Arial', 11, 'bold'), bg='white', fg='#f4a200').pack(pady=4)
        tk.Label(win, text=f"Desde {place['currency']} {place['price']:,}", font=('Arial', 12), bg='white', fg='#1c315e').pack()
        tk.Label(win, text=place.get('notes', ''), bg='white', fg='#666', wraplength=320, justify='left').pack(padx=12, pady=8)

        btns = tk.Frame(win, bg='white')
        btns.pack(pady=12)
        ttk.Button(btns, text='Ver en AR', command=lambda: self._navigate('ar')).pack(side='left', padx=6)
        ttk.Button(btns, text='Ir al inicio', command=lambda: self._navigate('home')).pack(side='left', padx=6)
        ttk.Button(btns, text='Cerrar', command=win.destroy).pack(side='left', padx=6)

    def _remove_place(self, place):
        self.places = [p for p in self.places if p['id'] != place['id']]
        self._render_places()

    def _open_add_place_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title('Agregar lugar')
        dialog.grab_set()
        dialog.configure(bg='white')
        dialog.geometry('380x460')

        def labeled_entry(parent, label, show=None):
            frame = tk.Frame(parent, bg='white')
            frame.pack(fill='x', padx=16, pady=6)
            tk.Label(frame, text=label, bg='white', fg='#333', font=('Arial', 10, 'bold')).pack(anchor='w')
            entry = tk.Entry(frame, bg='#f6f6f9', relief='flat', show=show)
            entry.pack(fill='x', pady=2)
            return entry

        name_entry = labeled_entry(dialog, 'Nombre')
        loc_entry = labeled_entry(dialog, 'Ubicación')
        rating_entry = labeled_entry(dialog, 'Rating (1-5)')
        price_entry = labeled_entry(dialog, 'Precio aprox. (MXN)')
        tags_entry = labeled_entry(dialog, 'Etiquetas (separadas por coma)')

        image_frame = tk.Frame(dialog, bg='white')
        image_frame.pack(fill='x', padx=16, pady=6)
        tk.Label(image_frame, text='Imagen (opcional)', bg='white', fg='#333', font=('Arial', 10, 'bold')).pack(anchor='w')
        image_var = tk.StringVar()
        image_entry = tk.Entry(image_frame, textvariable=image_var, bg='#f6f6f9', relief='flat')
        image_entry.pack(side='left', fill='x', expand=True, pady=2)
        ttk.Button(image_frame, text='Examinar', command=lambda: self._select_image(image_var)).pack(side='left', padx=6)

        notes = tk.Text(dialog, height=4, bg='#f6f6f9', relief='flat')
        notes.pack(fill='x', padx=16, pady=6)
        notes.insert('1.0', 'Comparte notas personales del lugar...')

        btns = tk.Frame(dialog, bg='white')
        btns.pack(pady=10)
        ttk.Button(btns, text='Cancelar', command=dialog.destroy).pack(side='right', padx=6)
        ttk.Button(
            btns,
            text='Guardar',
            command=lambda: self._create_custom_place(
                dialog,
                name_entry.get(),
                loc_entry.get(),
                rating_entry.get(),
                price_entry.get(),
                tags_entry.get(),
                image_var.get(),
                notes.get('1.0', 'end').strip(),
            ),
        ).pack(side='right', padx=6)

    def _create_custom_place(self, dialog, name, location, rating, price, tags, image_path, notes):
        if not name or not location:
            messagebox.showerror('Datos faltantes', 'Nombre y ubicación son obligatorios.')
            return
        try:
            rating_value = max(1.0, min(5.0, float(rating or 4.5)))
        except ValueError:
            messagebox.showerror('Dato inválido', 'El rating debe ser un número.')
            return
        try:
            price_value = max(0, float(price or 0))
        except ValueError:
            messagebox.showerror('Dato inválido', 'El precio debe ser numérico.')
            return

        new_place = {
            'id': max((p['id'] for p in self.places), default=0) + 1,
            'name': name,
            'location': location,
            'rating': rating_value,
            'price': price_value,
            'currency': 'MXN',
            'tags': [t.strip() for t in tags.split(',') if t.strip()],
            'image': image_path if image_path and os.path.exists(image_path) else None,
            'notes': notes,
            'added': dt.datetime.now(),
            'popularity': 50,
            'coords': None,
        }
        self.places.insert(0, new_place)
        dialog.destroy()
        self._render_places()

    def _select_image(self, var):
        path = filedialog.askopenfilename(
            title='Selecciona imagen',
            filetypes=[('Imágenes', '*.png;*.jpg;*.jpeg')]
        )
        if path:
            var.set(path)

    def _sort_key_for_current_order(self, place):
        option = self.order_var.get()
        if option == 'Calificacion':
            return place.get('rating', 0)
        if option == 'Precio':
            return -place.get('price', 0)
        if option == 'Popularidad':
            return place.get('popularity', 0)
        return place.get('added', dt.datetime.now())

    def _show_map(self, place):
        # Mostrar siempre la vista solicitada
        lat, lon = self._get_user_location(place)
        url = "https://www.google.com/maps/@20.0317853,-98.8217793,10.54z?entry=ttu"
        chrome_path = self._find_chrome()
        try:
            if chrome_path:
                webbrowser.get(f'"{chrome_path}" %s').open(url)
                message = 'Se abrió Google Maps en Google Chrome.'
            else:
                webbrowser.open(url)
                message = 'Se abrió Google Maps con tu navegador predeterminado.'
            messagebox.showinfo('Mapa', message)
        except Exception:
            messagebox.showerror('Mapa', 'No se pudo abrir Google Chrome. Copia este enlace:\n' + url)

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

    def _get_user_location(self, place):
        try:
            data = self._http_get_json('https://ipinfo.io/json', timeout=4)
            if data:
                loc = data.get('loc')
                if loc:
                    lat_str, lon_str = loc.split(',')
                    return float(lat_str), float(lon_str)
        except Exception:
            pass
        coords = place.get('coords')
        if coords:
            return coords
        return 19.4326, -99.1332  # Ciudad de México como fallback

    def _fetch_static_map(self, lat, lon, zoom=13, size=(380, 320)):
        try:
            url = (
                "https://staticmap.openstreetmap.de/staticmap.php"
                f"?center={lat},{lon}&zoom={zoom}&size={size[0]}x{size[1]}"
                f"&markers={lat},{lon},red-pushpin"
            )
            data = self._http_get_bytes(url, timeout=8)
            if data:
                return Image.open(io.BytesIO(data)).convert('RGB')
        except Exception:
            pass
        tile = self._fetch_osm_tile(lat, lon, zoom)
        if tile:
            return tile.resize(size, Image.Resampling.LANCZOS)
        return None

    def _fetch_osm_tile(self, lat, lon, zoom):
        try:
            lat_rad = math.radians(lat)
            n = 2 ** zoom
            xtile = int((lon + 180.0) / 360.0 * n)
            ytile = int((1.0 - math.log(math.tan(lat_rad) + 1 / math.cos(lat_rad)) / math.pi) / 2.0 * n)
            url = f"https://tile.openstreetmap.org/{zoom}/{xtile}/{ytile}.png"
            data = self._http_get_bytes(url, timeout=8)
            if not data:
                return None
            return Image.open(io.BytesIO(data)).convert('RGB')
        except Exception:
            return None


    def _http_get_json(self, url, timeout=5):
        if requests:
            resp = requests.get(url, timeout=timeout)
            if resp.ok:
                return resp.json()
            return None
        with urllib_request.urlopen(url, timeout=timeout) as resp:  # nosec B310
            if resp.status == 200:
                import json
                return json.loads(resp.read().decode('utf-8'))
        return None

    def _http_get_bytes(self, url, timeout=5):
        if requests:
            resp = requests.get(url, timeout=timeout)
            if resp.ok:
                return resp.content
            return None
        with urllib_request.urlopen(url, timeout=timeout) as resp:  # nosec B310
            if resp.status == 200:
                return resp.read()
        return None


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 14 - Mis lugares')
    app = Screen14(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x932')
    root.resizable(True, True)
    root.mainloop()
