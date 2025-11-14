import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os

try:
    from .nav_routes import canonical_route
except ImportError:
    from nav_routes import canonical_route

BG_IMAGE = 'Fondo 2.jpg'

HEADER_COLOR = '#1f3f84'


class AuthScreenBase(tk.Frame):
    def __init__(self, parent, controller=None, active_tab='login'):
        super().__init__(parent, bg='white')
        self.controller = controller
        self.active_tab = active_tab

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.abspath(os.path.join(current_dir, '..', '..'))
        self.assets_dir = os.path.join(self.root_dir, 'Archivos de pantalla')

        self.bg_canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.bg_canvas.pack(fill='both', expand=True)
        self.bg_canvas.bind('<Configure>', self._draw_background)

        self.bg_ref = None
        self.logo_ref = None

       
        self._build_card()

    # ------------------------------------------------------------------
    def _asset_path(self, name):
        primary = os.path.join(self.assets_dir, name)
        fallback = os.path.join(self.root_dir, name)
        return primary if os.path.exists(primary) else fallback

    def _draw_background(self, event):
        bg_path = self._asset_path(BG_IMAGE)
        width, height = event.width, event.height
        if os.path.exists(bg_path):
            img = Image.open(bg_path).convert('RGB').resize((width, height), Image.Resampling.LANCZOS)
            self.bg_ref = ImageTk.PhotoImage(img)
            self.bg_canvas.create_image(0, 0, image=self.bg_ref, anchor='nw')
        else:
            self.bg_canvas.create_rectangle(0, 0, width, height, fill='#e0e4ea', outline='')

    

        

    def _build_card(self):
        card = tk.Frame(self.bg_canvas, bg='#f8f8fa', bd=0, highlightbackground='#d0d4db', highlightthickness=2)
        card.place(relx=0.5, rely=0.62, anchor='center')

        tabs = tk.Frame(card, bg='#f8f8fa')
        tabs.pack(fill='x', pady=(8, 0))
        self.login_btn = tk.Button(tabs, text='Log In', width=10, font=('Arial', 11, 'bold'), bd=0, cursor='hand2',
                                   command=self._on_login_tab)
        self.signup_btn = tk.Button(tabs, text='Sign Up', width=10, font=('Arial', 11, 'bold'), bd=0, cursor='hand2',
                                    command=self._on_signup_tab)
        self.login_btn.pack(side='left', padx=(12, 6))
        self.signup_btn.pack(side='left')
        self._update_tabs()

        self.form = tk.Frame(card, bg='white', padx=22, pady=18)
        self.form.pack(padx=12, pady=12)
        self._build_form_contents()

    def _update_tabs(self):
        if self.active_tab == 'login':
            self.login_btn.configure(bg=HEADER_COLOR, fg='white')
            self.signup_btn.configure(bg='#d9dbe3', fg='#2b2c33')
        else:
            self.signup_btn.configure(bg=HEADER_COLOR, fg='white')
            self.login_btn.configure(bg='#d9dbe3', fg='#2b2c33')

    def _create_entry(self, label, show=None):
        tk.Label(self.form, text=label, bg='white', fg='#444', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(8, 0))
        entry = tk.Entry(self.form, relief='flat', bg='#f4f5f8', fg='#222', font=('Arial', 11), width=28)
        if show:
            entry.configure(show=show)
        entry.pack(fill='x', ipady=6)
        ttk.Separator(self.form, orient='horizontal').pack(fill='x', pady=(0, 6))
        return entry

    def _on_login_tab(self):
        if self.active_tab != 'login':
            self.active_tab = 'login'
            self._update_tabs()

    def _on_signup_tab(self):
        self._go('signup')

    def _switch(self, target):
        self._go(target)

    def _go(self, route):
        target = canonical_route(route) if 'canonical_route' in globals() else route
        if self.controller and hasattr(self.controller, 'show_screen'):
            self.controller.show_screen(target or route)
        else:
            messagebox.showinfo('Navegar', f'Ir a {route}')

    def _build_form_contents(self):
        raise NotImplementedError


class Screen8(AuthScreenBase):
    """Pantalla de Log In."""

    def __init__(self, parent, controller=None, active_tab='login'):
        super().__init__(parent, controller, active_tab='login')

    def _build_form_contents(self):
        tk.Label(self.form, text='Bienvenido a VAA Relax', bg='white', fg='#22324f',
                 font=('Arial', 14, 'bold')).pack(anchor='w')
        self._create_entry('E-mail')
        self._create_entry('Contrasena', show='*')

        def _do_login():
            route = canonical_route('home') if 'canonical_route' in globals() else 'home'
            if self.controller and hasattr(self.controller, 'show_screen'):
                self.controller.show_screen(route or 'home')
            else:
                messagebox.showinfo('Log In', 'Ingresando...')

        btn = tk.Button(self.form, text='Log In', bg=HEADER_COLOR, fg='white', font=('Arial', 12, 'bold'), cursor='hand2',
                        relief='flat', command=_do_login)
        btn.pack(fill='x', pady=(6, 2), ipady=6)

        tk.Label(self.form, text='Olvido su contrasena?', bg='white', fg='#3c67c9', font=('Arial', 10, 'underline'),
                 cursor='hand2').pack(pady=(6, 0))



if __name__ == '__main__':
    root = tk.Tk()
    root.title('Pantalla 8 - Log In')
    screen = Screen8(root)
    screen.pack(fill='both', expand=True)
    root.geometry('430x932')
    root.resizable(False, False)
    root.mainloop()
