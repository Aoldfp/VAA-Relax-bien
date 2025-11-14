import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

try:
    from .nav_routes import canonical_route
except ImportError:
    from nav_routes import canonical_route

BG_PATH = 'Fondo 1.jpg'
BUTTON_COLOR = '#294fa7'


class Screen9(tk.Frame):
    """Pantalla de bienvenida con fondo completo y botones."""

    def __init__(self, parent, controller=None):
        super().__init__(parent, bg='black')
        self.controller = controller

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        self.assets_dir = os.path.join(self.root_dir, 'Archivos de pantalla')

        self.bg_image = None

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.canvas.pack(fill='both', expand=True)
        self.canvas.bind('<Configure>', self._draw_background)

        self._build_buttons()

    # ------------------------------------------------------------------
    def _asset(self, filename):
        primary = os.path.join(self.assets_dir, filename)
        fallback = os.path.join(self.root_dir, filename)
        return primary if os.path.exists(primary) else fallback

    def _draw_background(self, event):
        bg_path = self._asset(BG_PATH)
        width, height = event.width, event.height
        self.canvas.delete('bg')
        if os.path.exists(bg_path):
            img = Image.open(bg_path).convert('RGB').resize((width, height), Image.Resampling.LANCZOS)
            self.bg_image = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, image=self.bg_image, anchor='nw', tags='bg')
        else:
            self.canvas.create_rectangle(0, 0, width, height, fill='#d8dfe8', outline='', tags='bg')

    def _build_buttons(self):
        container = tk.Frame(self.canvas, bg='white')
        container.place(relx=0.5, rely=0.9, anchor='s')

        login_btn = tk.Button(container, text='Log In', command=lambda: self._navigate('login'),
                              bg=BUTTON_COLOR, fg='white', activebackground='#183878',
                              activeforeground='white', relief='flat', font=('Arial', 13, 'bold'),
                              padx=70, pady=10, cursor='hand2', bd=0)
        login_btn.pack(pady=(0, 8))

        bottom = tk.Frame(container, bg='white')
        bottom.pack()
        tk.Label(bottom, text='No tienes cuenta? ', bg='white', fg='black', font=('Arial', 10)).pack(side='left')
        link = tk.Label(bottom, text='Sign Up', bg='white', fg='#294fa7', font=('Arial', 10, 'underline'), cursor='hand2')
        link.pack(side='left')
        link.bind('<Button-1>', lambda e: self._navigate('signup'))

    def _navigate(self, target):
        route = canonical_route(target) if 'canonical_route' in globals() else target
        if self.controller and hasattr(self.controller, 'show_screen'):
            self.controller.show_screen(route or target)
        else:
            messagebox.showinfo('Navegar', f'Ir a {target}')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 9 - Inicio')
    screen = Screen9(root)
    screen.pack(fill='both', expand=True)
    root.geometry('430x800')
    root.resizable(True, True)
    root.mainloop()
