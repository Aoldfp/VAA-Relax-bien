import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import unicodedata

try:
    import cv2
except ImportError:
    cv2 = None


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
SIDEBAR_HEIGHT = 640
SIDEBAR_TOP = 12


class Screen13(tk.Frame):
    """Pantalla de Imágenes en Realidad Aumentada."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.accent_color = get_accent_color(self, DEFAULT_ACCENT)
        self._current_lang = get_language(self)

        # === RUTA DONDE ESTÁN TUS IMÁGENES ===
        self.assets_dir = r"C:\Users\jaurx\OneDrive\Escritorio\app_System_reservations-master"

        self._build_header()
        self._build_main_canvas()
        self._build_sidebar()
        self._populate_gallery()

    # ------------------------------------------------------------------
    # Header y sidebar reutilizando el estilo existente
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

        self.content_frame = tk.Frame(self.main_canvas, bg='white')
        self.canvas_window = self.main_canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        self.content_frame.bind('<Configure>', self._update_scroll_region)
        self.main_canvas.bind('<Configure>', self._sync_content_width)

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
        return translate_text(self, 'title_ar', 'Imágenes en Realidad Aumentada')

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
    # Scroll helpers
    # ------------------------------------------------------------------
    def _update_scroll_region(self, _event=None):
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all'))

    def _sync_content_width(self, event):
        try:
            self.main_canvas.itemconfigure(self.canvas_window, width=event.width)
        except tk.TclError:
            pass

    # ------------------------------------------------------------------
    # Galería e interacción AR
    # ------------------------------------------------------------------
    def _populate_gallery(self):
        intro = tk.Label(self.content_frame,
                         text='Elige una imagen y presiona "Ver en AR" para abrir la cámara.',
                         bg='white', fg='black', font=('Arial', 13))
        intro.pack(padx=16, pady=(16, 8))

        image_roots = ['imagen1.jpg', 'imagen2.jpg', 'imagen3.jpg']
        self.preview_refs = []

        for img_name in image_roots:
            path = os.path.join(self.assets_dir, img_name)
            card = tk.Frame(self.content_frame, bg='white', bd=1, relief='solid')
            card.pack(fill='x', padx=16, pady=10)

            title = tk.Label(card, text=img_name, font=('Arial', 14, 'bold'),
                             bg='white', anchor='w')
            title.pack(fill='x', padx=12, pady=(12, 4))

            if os.path.exists(path):
                try:
                    img = Image.open(path).convert('RGB')
                    w, h = img.size
                    scale = min(360 / w, 200 / h, 1)
                    if scale != 1:
                        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.preview_refs.append(photo)
                    tk.Label(card, image=photo, bg='white').pack(padx=12, pady=6)
                except Exception as exc:
                    tk.Label(card, text=f'Error cargando la imagen: {exc}', fg='red', bg='white').pack(padx=12, pady=6)
            else:
                tk.Label(card, text='No se encontró la imagen.', fg='red', bg='white').pack(padx=12, pady=6)
                path = None

            btn = tk.Button(card, text='Ver en AR', bg=self.accent_color, fg='white',
                             font=('Arial', 12, 'bold'), cursor='hand2',
                             command=lambda p=path: self._open_ar_viewer(p))
            btn.pack(padx=12, pady=(0, 12))

    def _open_ar_viewer(self, image_path):
        if not image_path or not os.path.exists(image_path):
            messagebox.showerror('Imagen no encontrada', 'No se encontró la imagen seleccionada.')
            return
        if cv2 is None:
            messagebox.showerror('Cámara no disponible', 'Es necesario instalar OpenCV (cv2) para usar la cámara.')
            return
        ARCameraWindow(self, image_path)


class ARCameraWindow(tk.Toplevel):
    def __init__(self, parent, overlay_path):
        super().__init__(parent)
        self.title('Visor AR')
        self.overlay_path = overlay_path
        self.protocol('WM_DELETE_WINDOW', self._on_close)
        self.resizable(False, False)

        self.video_label = tk.Label(self, bg='black')
        self.video_label.pack()

        self.info_label = tk.Label(self, text='Mostrando cámara con superposición.', font=('Arial', 12))
        self.info_label.pack(pady=4)

        self.btn_close = tk.Button(self, text='Cerrar', command=self._on_close)
        self.btn_close.pack(pady=(0, 8))

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror('Cámara no disponible', 'No se pudo acceder a la cámara.')
            self.destroy()
            return

        self.overlay_img = cv2.imread(self.overlay_path, cv2.IMREAD_UNCHANGED)
        if self.overlay_img is None:
            messagebox.showwarning('Imagen', 'No se pudo cargar la imagen de superposición.')
        self.after(0, self._update_frame)

    def _update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            self.after(30, self._update_frame)
            return

        frame = cv2.flip(frame, 1)
        overlayed = self._apply_overlay(frame.copy())
        rgb = cv2.cvtColor(overlayed, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        photo = ImageTk.PhotoImage(img)
        self.video_label.configure(image=photo)
        self.video_label.image = photo
        self.after(30, self._update_frame)

    def _apply_overlay(self, frame):
        if self.overlay_img is None:
            return frame
        h, w = frame.shape[:2]
        overlay = self.overlay_img
        if overlay.shape[2] == 4:
            bgr = overlay[:, :, :3]
            alpha = overlay[:, :, 3] / 255.0
        else:
            bgr = overlay
            alpha = None

        target_width = int(w * 0.4)
        scale = target_width / bgr.shape[1]
        resized = cv2.resize(bgr, (target_width, int(bgr.shape[0] * scale)), interpolation=cv2.INTER_AREA)
        if alpha is not None:
            alpha = cv2.resize(alpha, (resized.shape[1], resized.shape[0]))

        x = w // 2 - resized.shape[1] // 2
        y = h // 2 - resized.shape[0] // 2
        x = max(0, min(x, w - resized.shape[1]))
        y = max(0, min(y, h - resized.shape[0]))

        roi = frame[y:y + resized.shape[0], x:x + resized.shape[1]]
        if alpha is None:
            blended = cv2.addWeighted(roi, 0.65, resized, 0.35, 0)
        else:
            alpha_mask = alpha[:, :, None]
            blended = (roi * (1 - alpha_mask) + resized * alpha_mask).astype('uint8')
        frame[y:y + resized.shape[0], x:x + resized.shape[1]] = blended
        return frame

    def _on_close(self):
        if hasattr(self, 'cap') and self.cap and self.cap.isOpened():
            self.cap.release()
        self.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 13 - Realidad Aumentada')
    app = Screen13(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x800')
    try:
        root.minsize(430, 800)
        root.maxsize(430, 800)
        root.resizable(True, True)
    except Exception:
        pass
    root.mainloop()
