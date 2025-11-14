import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
from PIL import Image, ImageTk, ImageDraw
import os

try:
    from .nav_routes import resolve_sidebar_route, resolve_icon_route, SETTINGS_ROUTE
    from .menu_icon import get_menu_icon
    from .theme_utils import get_accent_color
except ImportError:
    from nav_routes import resolve_sidebar_route, resolve_icon_route, SETTINGS_ROUTE
    from menu_icon import get_menu_icon
    from theme_utils import get_accent_color


class Screen10(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Configuración principal
        self.configure(bg='white')

        # Directorios base (para rutas relativas)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        icons_dir = os.path.join(root_dir, 'Archivos pantalla 10')

        # Header con logo e iconos (fondo estilo Figma)
        self.header_color = get_accent_color(self, '#5b78a8')
        header_frame = tk.Frame(self, bg=self.header_color, height=64)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)

        # Área izquierda: icono de menú y logo
        left_frame = tk.Frame(header_frame, bg=self.header_color)
        left_frame.pack(side='left', padx=10)

        self.menu_icon_ref = get_menu_icon(bg_color=self.header_color)
        menu_button = tk.Label(left_frame, image=self.menu_icon_ref, bg=self.header_color,
                               cursor='hand2', borderwidth=0, highlightthickness=0)
        menu_button.pack(side='left')

        # Utilidad para elegir la primera ruta existente
        def first_existing(*paths):
            for p in paths:
                if os.path.exists(p):
                    return p
            return paths[0]

        # Logo en el header (a la izquierda, junto al menú)
        from PIL import ImageDraw  # asegurarnos de tener ImageDraw
        def make_round_logo(path, size=48, border=2, border_color=(0, 0, 0, 255)):
            try:
                base = Image.open(path).convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
                mask = Image.new('L', (size, size), 0)
                d = ImageDraw.Draw(mask)
                d.ellipse((0, 0, size - 1, size - 1), fill=255)
                rounded = Image.new('RGBA', (size, size))
                rounded.paste(base, (0, 0), mask)
                # Borde circular
                d2 = ImageDraw.Draw(rounded)
                inset = max(1, border // 2)
                d2.ellipse((inset, inset, size - 1 - inset, size - 1 - inset), outline=border_color, width=border)
                return ImageTk.PhotoImage(rounded)
            except Exception as e:
                print(f"Error creando logo redondo {path}: {e}")
                return None

        logo_path_left = first_existing(
            os.path.join(icons_dir, 'Logo VAA.png'),
            os.path.join(root_dir, 'Logo VAA.png'),
        )
        self.logo_left_ref = None
        if os.path.exists(logo_path_left):
            self.logo_left_ref = make_round_logo(logo_path_left, size=48, border=2, border_color=(0, 0, 0, 255))
        if self.logo_left_ref:
            tk.Label(left_frame, image=self.logo_left_ref, bg=self.header_color, borderwidth=0, highlightthickness=0).pack(side='left', padx=8)
        else:
            tk.Label(left_frame, text='LOGO', bg=self.header_color, fg='white', font=('Arial', 12, 'bold')).pack(side='left', padx=8)

        # Iconos de la derecha
        icons_frame = tk.Frame(header_frame, bg=self.header_color)
        icons_frame.pack(side='right', padx=12)

        # Logo centrado (circular) sobre el header
        def make_round_logo(path, size=96, border=2, border_color=(0, 0, 0, 255)):
            try:
                base = Image.open(path).convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
                mask = Image.new('L', (size, size), 0)
                d = ImageDraw.Draw(mask)
                d.ellipse((0, 0, size - 1, size - 1), fill=255)
                rounded = Image.new('RGBA', (size, size))
                rounded.paste(base, (0, 0), mask)
                # Borde circular
                d2 = ImageDraw.Draw(rounded)
                inset = max(1, border // 2)
                d2.ellipse((inset, inset, size - 1 - inset, size - 1 - inset), outline=border_color, width=border)
                return ImageTk.PhotoImage(rounded)
            except Exception as e:
                print(f"Error creando logo redondo {path}: {e}")
                return None

        # Cargar iconos tal cual (ideal para PNG con transparencia)
        def load_icon_png(path, size=(36, 36)):
            try:
                img = Image.open(path).convert('RGBA')
                img = img.resize(size, Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error cargando icono {path}: {e}")
                return None

        icon_size = (36, 36)
        # Utilidad para elegir la primera ruta existente (reutilizada abajo)

        # Intentar primero los nuevos PNG; probar tanto dentro de 'Archivos pantalla 10' como en la raíz del repo.
        # Si no existen, caer a los JPG antiguos.
        candidate_names = [
            ('usuario.png', 'Usuario.jpg'),
            ('carrito-de-compras.png', 'Carrito.jpg'),
            ('signo-de-interrogacion.png', 'Ayuda.jpg'),
        ]
        icon_paths = []
        for png_name, jpg_name in candidate_names:
            icon_paths.append(
                first_existing(
                    os.path.join(icons_dir, png_name),
                    os.path.join(root_dir, png_name),
                    os.path.join(icons_dir, jpg_name),
                    os.path.join(root_dir, jpg_name),
                )
            )

        # Eliminado el logo centrado superpuesto; ahora el logo va a la izquierda junto al menú

        self.icon_refs = []  # Mantener referencia a las imágenes
        for icon_path in icon_paths:
            photo = load_icon_png(icon_path, size=icon_size)
            if photo:
                self.icon_refs.append(photo)
                icon_label = tk.Label(icons_frame, image=photo, bg=self.header_color)
                icon_label.pack(side='left', padx=8)
                icon_label.bind('<Button-1>', lambda e, p=icon_path: self.on_icon_click(p))
            else:
                tk.Label(icons_frame, text='?', bg=self.header_color, fg='white').pack(side='left', padx=8)

        # Contenedor principal con desplazamiento vertical
        self.main_canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=self.vscroll.set)
        self.main_canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self.scroll_frame = tk.Frame(self.main_canvas, bg='white')
        self.scroll_window = self.main_canvas.create_window((0, 0), window=self.scroll_frame, anchor='nw')

        # Ajustar el ancho del contenido al del canvas y actualizar el scrollregion
        def _on_frame_config(_=None):
            self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all'))

        def _on_canvas_config(event):
            try:
                self.main_canvas.itemconfigure(self.scroll_window, width=event.width)
            except tk.TclError:
                pass

        self.scroll_frame.bind('<Configure>', _on_frame_config)
        self.main_canvas.bind('<Configure>', _on_canvas_config)

        # Desplazamiento con rueda del mouse (Windows)
        def _on_mouse_wheel(event):
            delta = int(-1 * (event.delta / 120))
            self.main_canvas.yview_scroll(delta * 3, 'units')

        self.main_canvas.bind('<Enter>', lambda e: self.main_canvas.bind_all('<MouseWheel>', _on_mouse_wheel, add='+'))
        self.main_canvas.bind('<Leave>', lambda e: self.main_canvas.unbind_all('<MouseWheel>'))

        # Crear las tres secciones
        sections = ['Promociones del día', 'Vuelve a tu lugar', 'Cerca de ti']

        # Rutas por defecto (si existen en tu PC, se usarán; si no, se ignoran)
        default_image_paths = [
            [
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/1.jpg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/2.jpg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/3.jpg',
            ],
            [
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/4.jpg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/5.jpg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/6.jpg',
            ],
            [
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/7.jpeg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/8.jpg',
                r'c:/Users/jaurx/OneDrive/Documentos/VAA relax imagenes pantalla de inicio/9.jpeg',
            ],
        ]

        def existing(files):
            return [p for p in files if os.path.exists(p)]

        # Si las rutas por defecto no existen, usa los iconos como placeholder
        fallback_images = [p for p in icon_paths if os.path.exists(p)] or []

        prepared_sections = []
        for group in default_image_paths:
            valid = existing(group)
            if len(valid) == 0:
                valid = fallback_images[:3]  # hasta 3 placeholders
            prepared_sections.append(valid)

        # Render de las secciones con carruseles horizontales
        self.images = []  # Mantener referencias de todas las imágenes
        for i, section in enumerate(sections):
            section_frame = tk.Frame(self.scroll_frame, bg='white')
            section_frame.pack(fill='x', pady=10)

            tk.Label(section_frame, text=section, font=('Arial', 14, 'bold'), bg='white').pack(anchor='w', padx=10)

            canvas = tk.Canvas(section_frame, bg='white', height=200, highlightthickness=0)
            canvas.pack(fill='x', padx=10)

            carousel_frame = tk.Frame(canvas, bg='white')
            canvas.create_window((0, 0), window=carousel_frame, anchor='w')

            for img_path in prepared_sections[i]:
                try:
                    img = Image.open(img_path)
                    img = img.resize((150, 150), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.images.append(photo)

                    img_frame = tk.Frame(carousel_frame, borderwidth=1, relief='solid')
                    img_frame.pack(side='left', padx=5)

                    img_label = tk.Label(img_frame, image=photo, bg='white')
                    img_label.pack()
                    img_label.bind('<Button-1>', lambda e, path=img_path: self.on_image_click(path))
                except Exception as e:
                    print(f"Error loading image {img_path}: {e}")

            carousel_frame.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox('all'))

            scrollbar = ttk.Scrollbar(section_frame, orient='horizontal', command=canvas.xview)
            scrollbar.pack(fill='x')
            canvas.configure(xscrollcommand=scrollbar.set)

        # ---------- Sidebar lateral (drawer) ----------
        SIDEBAR_BG = self.header_color
        SIDEBAR_WIDTH = 233  # ancho según referencia
        SIDEBAR_HEIGHT_PX = 640  # alto reducido
        SIDEBAR_TOP = 12  # separación superior

        # Sin overlays: no usaremos rectángulos detrás de la barra
        self.overlay_bottom = None

        def update_overlay_geometry(event=None):
            # Overlays desactivados
            return

        def _ensure_overlay(win_attr_name):
            return None

        def show_overlay():
            # Sin overlay: solo elevar la barra
            self.sidebar.tkraise()

        def hide_overlay():
            return

        self.sidebar = tk.Frame(self, width=SIDEBAR_WIDTH, bg=SIDEBAR_BG, height=1)
        self.sidebar.place(x=-SIDEBAR_WIDTH, y=0, relheight=1)
        self.sidebar_open = False

        # Contenido de la barra lateral
        def build_sidebar_contents(container: tk.Frame):
            for w in container.winfo_children():
                w.destroy()

            padx = 14
            pady = 8
            title_font = ('Arial', 16, 'bold')
            # Fuentes para items con y sin subrayado (más compactas)
            self.item_font_norm = tkfont.Font(family='Arial', size=16, weight='bold', underline=0)
            self.item_font_under = tkfont.Font(family='Arial', size=16, weight='bold', underline=1)
            fg = 'white'

            # Buscar
            tk.Label(container, text='Buscar', bg=SIDEBAR_BG, fg=fg, font=title_font).pack(anchor='w', padx=padx, pady=(12, 6))

            search_row = tk.Frame(container, bg=SIDEBAR_BG)
            search_row.pack(fill='x', padx=padx)
            entry = tk.Entry(search_row, bg=SIDEBAR_BG, fg=fg, insertbackground=fg, relief='flat', font=('Arial', 12))
            entry.pack(side='left', fill='x', expand=True)
            # línea bajo el entry
            line = tk.Frame(container, bg=fg, height=2)
            line.pack(fill='x', padx=padx, pady=(2, 6))

            # Lupa dibujada
            lupa = tk.Canvas(search_row, width=22, height=22, bg=SIDEBAR_BG, highlightthickness=0)
            lupa.pack(side='left', padx=(8, 0))
            lupa.create_oval(5, 5, 16, 16, outline=fg, width=2)
            lupa.create_line(14, 14, 20, 20, fill=fg, width=2)

            # Items
            items = [
                'Inicio',
                'Mis lugares',
                'Mis reservas',
                'Cupones',
                'Realidad\nAumentada',
                'Reseñas',
                'Compartidos',
            ]
            for text in items:
                lbl = tk.Label(container, text=text, bg=SIDEBAR_BG, fg=fg, font=self.item_font_norm, justify='left', cursor='hand2')
                lbl.pack(anchor='w', padx=padx, pady=pady)
                lbl.bind('<Enter>', lambda e, w=lbl: w.config(font=self.item_font_under))
                lbl.bind('<Leave>', lambda e, w=lbl: w.config(font=self.item_font_norm))
                lbl.bind('<Button-1>', lambda _e, label=text: self._handle_sidebar_item(label))

            # Botón Ajustes colocado visible bajo la lista (en la zona media)
            hover_bg = '#6d86b6'
            settings_row = tk.Frame(container, bg=SIDEBAR_BG, cursor='hand2')
            settings_row.pack(anchor='w', padx=padx, pady=(16, 10))
            settings_lbl = tk.Label(settings_row, text='Ajustes', bg=SIDEBAR_BG, fg=fg, font=self.item_font_norm, cursor='hand2')
            settings_lbl.pack(side='left')
            gear = tk.Canvas(settings_row, width=18, height=18, bg=SIDEBAR_BG, highlightthickness=0, cursor='hand2')
            gear.pack(side='left', padx=8)
            # engrane simple compacto
            gear.create_oval(3, 3, 15, 15, outline=fg, width=2)
            gear.create_oval(7, 7, 11, 11, outline=fg, width=1)

            def s_enter(_=None):
                settings_lbl.config(font=self.item_font_under, bg=hover_bg)
                settings_row.config(bg=hover_bg)
                gear.config(bg=hover_bg)
            def s_leave(_=None):
                settings_lbl.config(font=self.item_font_norm, bg=SIDEBAR_BG)
                settings_row.config(bg=SIDEBAR_BG)
                gear.config(bg=SIDEBAR_BG)
            for w in (settings_row, settings_lbl, gear):
                w.bind('<Enter>', s_enter)
                w.bind('<Leave>', s_leave)
                w.bind('<Button-1>', lambda e: self._handle_settings_click())

            # Espaciador inferior para que quede aire hacia abajo
            spacer = tk.Frame(container, bg=SIDEBAR_BG)
            spacer.pack(expand=True, fill='both')

        build_sidebar_contents(self.sidebar)

        def animate_to(target_x, step=20):
            try:
                current = self.sidebar.winfo_x()
            except tk.TclError:
                return
            if current == target_x:
                if target_x < 0:
                    hide_overlay()
                return
            direction = 1 if target_x > current else -1
            nxt = current + direction * step
            if (direction == 1 and nxt > target_x) or (direction == -1 and nxt < target_x):
                nxt = target_x
            # Mantener altura relativa
            try:
                self.sidebar.place(x=nxt, y=SIDEBAR_TOP, height=SIDEBAR_HEIGHT_PX)
            except tk.TclError:
                self.sidebar.place(x=nxt, y=SIDEBAR_TOP)
            # Sin overlay que actualizar
            self.after(10, lambda: animate_to(target_x, step))

        # Cerrar la barra al hacer click fuera del rectángulo
        def _global_click(event=None):
            if not self.sidebar_open:
                return
            try:
                sx = self.sidebar.winfo_rootx()
                sy = self.sidebar.winfo_rooty()
                sw = self.sidebar.winfo_width()
                sh = self.sidebar.winfo_height()
                ex, ey = event.x_root, event.y_root
                inside = (sx <= ex <= sx + sw) and (sy <= ey <= sy + sh)
                if not inside:
                    close_sidebar()
            except tk.TclError:
                pass

        def open_sidebar():
            if self.sidebar_open:
                return
            self.sidebar_open = True
            show_overlay()
            animate_to(0)
            try:
                self.bind_all('<Button-1>', _global_click, add='+')
            except tk.TclError:
                pass

        def close_sidebar():
            if not self.sidebar_open:
                return
            self.sidebar_open = False
            animate_to(-SIDEBAR_WIDTH)
            try:
                self.unbind_all('<Button-1>')
            except tk.TclError:
                pass

        def toggle_sidebar(event=None):
            if self.sidebar_open:
                close_sidebar()
            else:
                open_sidebar()

        def reposition_sidebar(event=None):
            try:
                self.sidebar.place(y=SIDEBAR_TOP, height=SIDEBAR_HEIGHT_PX)
            except tk.TclError:
                pass

        # eventos para reacomodar barra al cambiar tamaño
        self.bind('<Configure>', lambda e: reposition_sidebar())

        # Establecer tamaño inicial de la barra
        reposition_sidebar()
        # click en el ícono de hamburguesa
        menu_button.bind('<Button-1>', toggle_sidebar)
        self._close_sidebar = close_sidebar
        self._open_sidebar = open_sidebar
        self._sidebar_toggle_handler = toggle_sidebar

    def on_image_click(self, image_path):
        print(f"Imagen seleccionada: {image_path}")

    def on_settings_click(self):
        self._handle_settings_click()

    def on_icon_click(self, icon_path):
        route = resolve_icon_route(icon_path)
        if route:
            self._navigate(route)
        else:
            print(f"Icono clickeado: {icon_path}")

    def _handle_sidebar_item(self, label):
        route = resolve_sidebar_route(label)
        self._navigate(route)

    def _handle_settings_click(self):
        self._navigate(SETTINGS_ROUTE)

    def _navigate(self, route):
        if not route:
            return
        if hasattr(self, '_close_sidebar') and callable(self._close_sidebar):
            try:
                self._close_sidebar()
            except Exception:
                pass
        if self.controller and hasattr(self.controller, 'show_screen'):
            self.controller.show_screen(route)
        else:
            print(f'Navegar a: {route}')

    def on_preferences_changed(self, prefs):
        new_color = prefs.get('accent', self.header_color)
        if new_color != self.header_color:
            self.header_color = new_color
            if self.controller and hasattr(self.controller, 'recreate_screen'):
                self.controller.recreate_screen('home')


if __name__ == "__main__":
    root = tk.Tk()
    root.title('Pantalla 10')
    app = Screen10(root, None)
    app.pack(fill='both', expand=True)
    # Dimensiones solicitadas: 430x500 (un poco menos alta)
    root.geometry('430x800')
    try:
        root.minsize(430, 800)
        root.maxsize(430, 800)
        root.resizable(True, True)
    except Exception:
        pass
    root.mainloop()
