import tkinter as tk
from tkinter import font as tkfont

SIDEBAR_ITEMS = [
    'Inicio',
    'Mis lugares',
    'Mis reservas',
    'Cupones',
    'Realidad Aumentada',
    'Resenas',
    'Compartidos',
]


def apply_sidebar_theme(host, *, header_color, width=233, height=620, top=12,
                       item_command=None, settings_command=None):
    """Create a sidebar styled like the one in screen10."""
    sidebar = tk.Frame(host, width=width, bg=header_color, height=height)
    sidebar.place_forget()
    host.sidebar = sidebar
    host.sidebar_open = getattr(host, 'sidebar_open', False)
    host._sidebar_width = width
    host._sidebar_height = height
    host._sidebar_top = top
    host._sidebar_shown = False

    padx = 16
    fg = 'white'

    tk.Label(sidebar, text='Buscar', bg=header_color, fg=fg,
             font=('Arial', 20, 'bold')).pack(anchor='w', padx=padx, pady=(18, 8))

    search_row = tk.Frame(sidebar, bg=header_color)
    search_row.pack(fill='x', padx=padx)
    tk.Entry(search_row, bg=header_color, fg=fg, insertbackground=fg,
             relief='flat', font=('Arial', 12)).pack(side='left', fill='x', expand=True)

    lupa = tk.Canvas(search_row, width=22, height=22, bg=header_color, highlightthickness=0)
    lupa.pack(side='left', padx=(8, 0))
    lupa.create_oval(5, 5, 16, 16, outline='white', width=2)
    lupa.create_line(13, 13, 20, 20, fill='white', width=2)

    tk.Frame(sidebar, bg='white', height=2).pack(fill='x', padx=padx, pady=(4, 12))

    font_norm = tkfont.Font(family='Arial', size=18, weight='bold')
    font_hover = tkfont.Font(family='Arial', size=18, weight='bold', underline=1)

    for text in SIDEBAR_ITEMS:
        lbl = tk.Label(sidebar, text=text, bg=header_color, fg=fg,
                       font=font_norm, cursor='hand2', justify='left')
        lbl.pack(anchor='w', padx=padx, pady=8)
        lbl.bind('<Enter>', lambda e, w=lbl: w.config(font=font_hover))
        lbl.bind('<Leave>', lambda e, w=lbl: w.config(font=font_norm))
        if callable(item_command):
            lbl.bind('<Button-1>', lambda _e, name=text: item_command(name))

    spacer = tk.Frame(sidebar, bg=header_color)
    spacer.pack(expand=True, fill='both')

    ajustes_row = tk.Frame(sidebar, bg=header_color, cursor='hand2')
    ajustes_row.pack(anchor='w', padx=padx, pady=(0, 18))
    ajustes_lbl = tk.Label(ajustes_row, text='Ajustes', bg=header_color, fg=fg,
                           font=font_norm, cursor='hand2')
    ajustes_lbl.pack(side='left')
    gear = tk.Canvas(ajustes_row, width=24, height=24, bg=header_color, highlightthickness=0, cursor='hand2')
    gear.pack(side='left', padx=6)
    gear.create_oval(4, 4, 20, 20, outline='white', width=2)
    gear.create_oval(9, 9, 15, 15, outline='white', width=1)

    def _settings_action(_event=None):
        if callable(settings_command):
            settings_command()

    for widget in (ajustes_row, ajustes_lbl, gear):
        widget.bind('<Button-1>', _settings_action)

    click_binding = {'active': False}

    def _bind_global_click():
        if click_binding['active']:
            return
        try:
            host.bind_all('<Button-1>', _global_click, add='+')
            click_binding['active'] = True
        except tk.TclError:
            pass

    def _unbind_global_click():
        if not click_binding['active']:
            return
        try:
            host.unbind_all('<Button-1>')
        except tk.TclError:
            pass
        click_binding['active'] = False

    def _global_click(event=None):
        if not host.sidebar_open:
            return
        try:
            sx = sidebar.winfo_rootx()
            sy = sidebar.winfo_rooty()
            sw = sidebar.winfo_width()
            sh = sidebar.winfo_height()
            ex = event.x_root if event else 0
            ey = event.y_root if event else 0
            inside = (sx <= ex <= sx + sw) and (sy <= ey <= sy + sh)
            if not inside:
                close_sidebar()
        except tk.TclError:
            pass

    def _ensure_visible():
        if host._sidebar_shown:
            return
        try:
            sidebar.place(x=-width, y=top, height=height)
        except tk.TclError:
            sidebar.place(x=-width, y=top)
        host._sidebar_shown = True

    def _hide_sidebar():
        try:
            sidebar.place_forget()
        except tk.TclError:
            pass
        host._sidebar_shown = False

    def animate_to(target_x, step=20):
        _ensure_visible()
        try:
            current = sidebar.winfo_x()
        except tk.TclError:
            return
        if current == target_x:
            if target_x < 0:
                _hide_sidebar()
            return
        direction = 1 if target_x > current else -1
        nxt = current + direction * step
        if (direction == 1 and nxt > target_x) or (direction == -1 and nxt < target_x):
            nxt = target_x
        try:
            sidebar.place(x=nxt, y=top, height=height)
        except tk.TclError:
            sidebar.place(x=nxt, y=top)
        host.after(10, lambda: animate_to(target_x, step))

    def open_sidebar(event=None):
        _ensure_visible()
        if host.sidebar_open:
            return
        host.sidebar_open = True
        animate_to(0)
        _bind_global_click()

    def close_sidebar(event=None):
        if not host.sidebar_open:
            return
        host.sidebar_open = False
        animate_to(-width)
        _unbind_global_click()

    def toggle_sidebar(event=None):
        if host.sidebar_open:
            close_sidebar()
        else:
            open_sidebar()

    def reposition_sidebar(event=None):
        if not host._sidebar_shown:
            return
        try:
            current_x = sidebar.winfo_x()
            sidebar.place(x=current_x, y=top, height=height)
            host._sidebar_shown = True
        except tk.TclError:
            pass

    host._sidebar_toggle_handler = toggle_sidebar
    host._sidebar_open_handler = open_sidebar
    host._sidebar_close_handler = close_sidebar
    host._sidebar_reposition_handler = reposition_sidebar
    host._sidebar_global_click = _global_click

    try:
        host.bind('<Configure>', lambda e: reposition_sidebar(), add='+')
    except tk.TclError:
        pass

    return sidebar
