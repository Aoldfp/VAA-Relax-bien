import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageOps
import os

try:
    from .theme_utils import get_accent_color, get_language, translate_text
except ImportError:
    from theme_utils import get_accent_color, get_language, translate_text

DEFAULT_ACCENT = '#5b78a8'
PRIMARY_COLOR = '#3f60a8'
PRIMARY_DARK = '#2f4b86'
MUTED_GRAY = '#b8bcc6'


class Screen11(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.header_color = get_accent_color(self, DEFAULT_ACCENT)
        self._current_lang = get_language(self)
        self.avatar_canvas = None
        self.avatar_photo_ref = None

        # Paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        assets_dir = os.path.join(root_dir, 'Archivos pantalla 10')
        # Buscar la imagen de fondo en varias ubicaciones conocidas
        candidates = [
            os.path.join(assets_dir, 'Imagen de fondo.jpg'),
            os.path.join(root_dir, 'Imagen de fondo.jpg'),
        ]
        bg_path = next((p for p in candidates if os.path.exists(p)), candidates[0])

        # (El fondo se dibuja dentro del canvas principal más abajo)

        self.canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vscroll.set)
        self.main_canvas = self.canvas

        self._build_header()

        self.canvas.pack(side='left', fill='both', expand=True)
        self.vscroll.pack(side='right', fill='y')

        self._bg_path = bg_path
        self._bg_img_ref = None
        self._bg_img_item = None

        self.content_frame = tk.Frame(self.canvas, bg='white', padx=12, pady=8)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor='nw')

        def on_frame_cfg(_=None):
            self.canvas.configure(scrollregion=self.canvas.bbox('all'))

        def _render_canvas_bg(width=None, height=None):
            try:
                if not os.path.exists(self._bg_path):
                    return
                w = width or max(1, self.canvas.winfo_width())
                h = height or max(1, self.canvas.winfo_height())
                if w <= 1 or h <= 1:
                    return
                img = Image.open(self._bg_path).convert('RGB')
                iw, ih = img.size
                scale = max(w / iw, h / ih)
                nw, nh = int(iw * scale), int(ih * scale)
                img = img.resize((nw, nh), Image.Resampling.LANCZOS)
                left = max(0, (nw - w) // 2)
                top = max(0, (nh - h) // 2)
                img = img.crop((left, top, left + w, top + h))
                self._bg_img_ref = ImageTk.PhotoImage(img)
                if self._bg_img_item is None:
                    self._bg_img_item = self.canvas.create_image(0, 0, image=self._bg_img_ref, anchor='nw')
                else:
                    self.canvas.itemconfigure(self._bg_img_item, image=self._bg_img_ref)
                self.canvas.tag_lower(self._bg_img_item)
            except Exception:
                pass

        def on_canvas_cfg(event):
            try:
                content_w = min(max(300, event.width - 40), 360)
                self.canvas.itemconfigure(self.canvas_window, width=content_w)
                cx = max(0, (event.width - content_w) // 2)
                self.canvas.coords(self.canvas_window, cx, 0)
                _render_canvas_bg(event.width, event.height)
            except Exception:
                pass

        self.content_frame.bind('<Configure>', on_frame_cfg)
        self.canvas.bind('<Configure>', on_canvas_cfg)
        self.after(100, _render_canvas_bg)
        self.bind('<Configure>', lambda _e: _render_canvas_bg())

        content = self.content_frame
        self._build_profile_content(content)

    def _build_header(self):
        if hasattr(self, 'header_frame') and self.header_frame.winfo_exists():
            self.header_frame.destroy()

        header = tk.Frame(self, bg=self.header_color, height=56)
        before = getattr(self, 'canvas', None)
        if before and before.winfo_manager():
            header.pack(fill='x', before=before)
        else:
            header.pack(fill='x')
        header.pack_propagate(False)
        self.header_frame = header

        left = tk.Frame(header, bg=self.header_color)
        left.pack(side='left', padx=8)
        back = tk.Label(left, text='←', bg=self.header_color, fg='black', font=('Arial', 16), cursor='hand2')
        back.pack(side='left', padx=(6, 6))
        back.bind('<Button-1>', lambda e: self._go('home'))
        self.back_button = back

        self.title_label = tk.Label(header, text=self._title_text(), bg=self.header_color,
                                    fg='white', font=('Arial', 16, 'bold'))
        self.title_label.place(relx=0.5, rely=0.5, anchor='center')
        # Primer render tras construir y también al redimensionar el contenedor

    def _build_profile_content(self, content):
        tk.Label(content, text='Foto', bg='white', fg='black',
                 font=('Arial', 16, 'bold')).pack(pady=(10, 6))
        avatar = tk.Canvas(content, width=120, height=120, bg='white', highlightthickness=0)
        avatar.pack()
        self.avatar_canvas = avatar
        self._render_avatar()

        tk.Button(
            content,
            text='Cambiar foto',
            command=self._choose_profile_photo,
            bg=PRIMARY_COLOR,
            fg='white',
            relief='flat',
            cursor='hand2'
        ).pack(pady=(6, 12))

        card_w = 360
        card_h = 260
        card_container = tk.Frame(content, bg='white', pady=8)
        card_container.pack(pady=(10, 12))

        card_bg = tk.Canvas(card_container, width=card_w, height=card_h, bg='white', highlightthickness=0)
        card_bg.pack()

        def round_rect(cnv, x1, y1, x2, y2, r=18, **kw):
            points = [
                x1+r, y1, x2-r, y1, x2, y1, x2, y1+r,
                x2, y2-r, x2, y2, x2-r, y2, x1+r, y2,
                x1, y2, x1, y2-r, x1, y1+r, x1, y1,
            ]
            return cnv.create_polygon(points, smooth=True, **kw)

        round_rect(card_bg, 2, 2, card_w-2, card_h-2, r=24, fill='white', outline='white')

        inputs_frame = tk.Frame(card_container, bg='white')
        inputs_frame.place(relx=0.5, rely=0.5, anchor='center', width=card_w-40, height=card_h-40)

        placeholders = [
            'Nombre completo',
            'Correo',
            'Telefono',
            'Fecha de Nacimiento',
            'Domicilio',
            'Pais',
        ]

        self.entries = []

        def make_row(parent, text):
            row = tk.Frame(parent, bg='white')
            row.pack(fill='x', pady=6)
            entry = tk.Entry(row, relief='flat', bg='white', fg='#333', insertbackground='#333', font=('Arial', 12))
            entry.pack(fill='x', padx=4)
            entry.insert(0, text)
            entry.config(fg='#888')

            def on_focus_in(_):
                if entry.get() == text:
                    entry.delete(0, 'end')
                    entry.config(fg='#222')
                underline.config(bg='#7a7d86')

            def on_focus_out(_):
                if not entry.get():
                    entry.insert(0, text)
                    entry.config(fg='#888')
                underline.config(bg='#d0d2d8')

            entry.bind('<FocusIn>', on_focus_in)
            entry.bind('<FocusOut>', on_focus_out)

            underline = tk.Frame(row, height=2, bg='#d0d2d8')
            underline.pack(fill='x', padx=4, pady=(2, 0))
            return entry

        for placeholder in placeholders:
            self.entries.append(make_row(inputs_frame, placeholder))

        def make_btn(parent, text, bg, fg='white'):
            btn = tk.Label(parent, text=text, bg=bg, fg=fg, font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
            btn.pack(fill='x', pady=6)

            def enter(_):
                btn.config(bg=PRIMARY_DARK if bg == PRIMARY_COLOR else '#9aa3ba')

            def leave(_):
                btn.config(bg=bg)

            btn.bind('<Enter>', enter)
            btn.bind('<Leave>', leave)
            return btn

        buttons_box = tk.Frame(content, bg='white')
        buttons_box.pack(fill='x', padx=22, pady=(6, 10))

        edit_btn = make_btn(buttons_box, 'Editar Informacion', PRIMARY_COLOR)
        edit_btn.bind('<Button-1>', lambda _e: print('Accion: Editar informacion'))

        save_btn = make_btn(buttons_box, 'Guardar Cambios', PRIMARY_COLOR)
        save_btn.bind('<Button-1>', lambda _e: print('Accion: Guardar cambios'))

        bottom_row = tk.Frame(content, bg='white')
        bottom_row.pack(fill='x', padx=22, pady=(2, 16))

        logout = tk.Label(bottom_row, text='Cerrar Sesion', bg=PRIMARY_COLOR, fg='white', font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
        logout.pack(side='left', fill='x', expand=True, padx=(0, 8))
        logout.bind('<Enter>', lambda e: logout.config(bg=PRIMARY_DARK))
        logout.bind('<Leave>', lambda e: logout.config(bg=PRIMARY_COLOR))
        logout.bind('<Button-1>', lambda e: self._go('welcome'))

        delete = tk.Label(bottom_row, text='Eliminar Cuenta', bg=MUTED_GRAY, fg='white', font=('Arial', 13, 'bold'), padx=18, pady=10, cursor='hand2')
        delete.pack(side='left', fill='x', expand=True, padx=(8, 0))
        delete.bind('<Enter>', lambda e: delete.config(bg='#a5aaba'))
        delete.bind('<Leave>', lambda e: delete.config(bg=MUTED_GRAY))
        delete.bind('<Button-1>', lambda e: print('Accion: Eliminar cuenta'))

    def _go(self, route):
        if self.controller and hasattr(self.controller, 'show_screen'):
            self.controller.show_screen(route)
        else:
            print(f'Iria a {route}')

    def _choose_profile_photo(self):
        filetypes = [
            ('Imagenes', '*.png *.jpg *.jpeg *.gif *.bmp'),
            ('Todos los archivos', '*.*'),
        ]
        path = filedialog.askopenfilename(title='Selecciona una foto', filetypes=filetypes)
        if not path:
            return
        try:
            img = Image.open(path).convert('RGB')
            self._render_avatar(img)
        except Exception as exc:
            messagebox.showerror('Foto de perfil', f'No pudimos cargar la imagen:\n{exc}')

    def _render_avatar(self, pil_image=None):
        if not self.avatar_canvas:
            return
        size = 120
        if pil_image is None:
            avatar_img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(avatar_img)
            draw.ellipse((2, 2, size-2, size-2), fill='#d3d5db', outline='#7a7d86', width=2)
        else:
            base = ImageOps.fit(pil_image, (size, size), Image.Resampling.LANCZOS)
            mask = Image.new('L', (size, size), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, size, size), fill=255)
            avatar_img = Image.new('RGBA', (size, size))
            avatar_img.paste(base, (0, 0), mask)
            draw = ImageDraw.Draw(avatar_img)
            draw.ellipse((1, 1, size-2, size-2), outline='white', width=2)

        photo = ImageTk.PhotoImage(avatar_img)
        self.avatar_canvas.delete('all')
        self.avatar_canvas.create_image(size // 2, size // 2, image=photo)
        self.avatar_photo_ref = photo

    def _title_text(self):
        return translate_text(self, 'title_profile', 'PERFIL DE USUARIO')

    def on_preferences_changed(self, prefs):
        new_color = prefs.get('accent', self.header_color)
        new_lang = prefs.get('language', self._current_lang)
        color_changed = new_color != self.header_color
        lang_changed = new_lang != self._current_lang

        if color_changed:
            self.header_color = new_color
            self._build_header()

        if lang_changed or color_changed:
            self._current_lang = new_lang
            if hasattr(self, 'title_label'):
                self.title_label.configure(text=self._title_text())


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 11 - Perfil de Usuarios')
    app = Screen11(root)
    app.pack(fill='both', expand=True)
    root.geometry('430x932')
    try:
        root.minsize(430, 800)
        root.maxsize(430, 800)
        root.resizable(True, True)
    except Exception:
        pass
    root.mainloop()

