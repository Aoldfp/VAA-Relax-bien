import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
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

class Screen12(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.accent_color = get_accent_color(self, DEFAULT_ACCENT)
        self._current_lang = get_language(self)

        # Obtener la ruta base del proyecto
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))

        # Rutas de tus imágenes
        self.img_paths = [
            os.path.join(root_dir, "Reseña1.jpg"),
            os.path.join(root_dir, "Reseña2.jpg")
        ]

        # Contenedor desplazable
        self.canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vscroll.set)

        self._build_header()
        self._build_sidebar()

        self.canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self.content_frame = tk.Frame(self.canvas, bg='white')
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        def on_frame_cfg(_=None):
            self.canvas.configure(scrollregion=self.canvas.bbox('all'))

        self.content_frame.bind('<Configure>', on_frame_cfg)
        self._img_refs = []
        self._img_originals = []
        self._img_labels = []
        self._build_gallery()

    def _build_header(self):
        if hasattr(self, 'header_frame') and self.header_frame.winfo_exists():
            self.header_frame.destroy()

        header = tk.Frame(self, bg=self.accent_color, height=56)
        before = getattr(self, 'canvas', None)
        if before and before.winfo_manager():
            header.pack(fill='x', before=before)
        else:
            header.pack(fill='x')
        header.pack_propagate(False)
        self.header_frame = header

        left = tk.Frame(header, bg=self.accent_color)
        left.pack(side='left', padx=8)
        self.menu_icon_ref = get_menu_icon(bg_color=self.accent_color)
        self.menu_button = tk.Label(left, image=self.menu_icon_ref, bg=self.accent_color,
                                    cursor='hand2', borderwidth=0, highlightthickness=0)
        self.menu_button.pack(side='left', padx=(6, 6))
        self.menu_button.bind('<Button-1>', self._toggle_sidebar)

        self.title_label = tk.Label(header, text=self._title_text(), bg=self.accent_color,
                                    fg='white', font=('Arial', 16, 'bold'))
        self.title_label.place(relx=0.5, rely=0.5, anchor='center')

    def _build_gallery(self):
        content = self.content_frame
        for widget in content.winfo_children():
            widget.destroy()
        self._img_refs = []
        self._img_originals = []
        self._img_labels = []
        try:
            self.canvas.unbind('<Configure>')
        except tk.TclError:
            pass

        def add_separator(parent):
            sep = tk.Frame(parent, bg=self.accent_color, height=18)
            sep.pack(fill='x', pady=(8, 8))

        max_width = 360
        max_height = 720

        for idx, p in enumerate(self.img_paths):
            add_separator(content)
            if not os.path.exists(p):
                tk.Label(content, text=f'No se encontró la imagen: {os.path.basename(p)}',
                         bg='white', fg='red', font=('Arial', 10)).pack(fill='x', padx=10, pady=10)
                continue

            try:
                img = Image.open(p).convert('RGB')
                w, h = img.size
                scale = min(max_width / w, max_height / h, 1)
                if scale != 1:
                    img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                self._img_originals.append(img)
                photo = ImageTk.PhotoImage(img)
                self._img_refs.append(photo)

                lbl = tk.Label(content, image=photo, bg='white')
                lbl.pack(padx=8, pady=4)
                self._img_labels.append(lbl)
            except Exception as e:
                tk.Label(content, text=f'Error cargando {os.path.basename(p)}: {e}',
                         bg='white', fg='red', font=('Arial', 10)).pack(fill='x', padx=10, pady=10)

        add_separator(content)

        def render_images_for_width(width):
            if not self._img_originals:
                return
            target_w = max(280, min(width - 40, 360))
            new_refs = []
            for img, lbl in zip(self._img_originals, self._img_labels):
                w, h = img.size
                scale = target_w / float(w)
                nh = int(h * scale)
                scaled = img.resize((target_w, nh), Image.Resampling.LANCZOS)
                ref = ImageTk.PhotoImage(scaled)
                lbl.configure(image=ref)
                new_refs.append(ref)
            self._img_refs = new_refs

        def on_canvas_cfg(event):
            try:
                self.canvas.itemconfigure(self.canvas_window, width=event.width)
                render_images_for_width(event.width)
            except Exception:
                pass

        self.canvas.bind('<Configure>', on_canvas_cfg)
        self.after(0, lambda: self.sidebar.tkraise())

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
        return translate_text(self, 'title_reviews', 'Reseñas')

    def on_preferences_changed(self, prefs):
        new_color = prefs.get('accent', self.accent_color)
        new_lang = prefs.get('language', self._current_lang)
        color_changed = new_color != self.accent_color
        lang_changed = new_lang != self._current_lang

        if color_changed:
            self.accent_color = new_color
            self._build_header()
            self._build_sidebar()
            self._build_gallery()

        if lang_changed or color_changed:
            self._current_lang = new_lang
            if hasattr(self, 'title_label'):
                self.title_label.configure(text=self._title_text())

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 12 - Reseñas')
    app = Screen12(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
