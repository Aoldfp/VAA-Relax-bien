import os
import sys
import tkinter as tk

from app_preferences import clone_preferences, merge_preferences

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)
if (pkg_parent := os.path.dirname(BASE_DIR)) not in sys.path:
    sys.path.append(pkg_parent)

from pages.screen7 import Screen7
from pages.screen8 import Screen8
from pages.screen9 import Screen9
from pages.screen10 import Screen10
from pages.screen11 import Screen11
from pages.screen12 import Screen12
from pages.screen13 import Screen13
from pages.screen14 import Screen14
from pages.screen15 import Screen15
from pages.screen16 import Screen16
from pages.screen17 import Screen17
from pages.screen18 import Screen18
from pages.screen19 import Screen19
from pages.screen20 import Screen20
from pages.screen_payments import ScreenPayments
from pages.nav_routes import canonical_route


SCREENS = {
    'welcome': Screen9,
    'login': Screen8,
    'signup': Screen7,
    'home': Screen10,
    'profile': Screen11,
    'reviews': Screen12,
    'ar': Screen13,
    'places': Screen14,
    'reservations': Screen15,
    'shared': Screen16,
    'settings': Screen17,
    'cart': Screen18,
    'support': Screen19,
    'coupons': Screen20,
    'payments': ScreenPayments,
}


class TkApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('VAA Relax')
        self.geometry('430x820')
        self.resizable(True, True)
        self.container = tk.Frame(self)
        self.container.pack(fill='both', expand=True)

        self.preferences = clone_preferences()
        self.frames = {}
        self.current_route = None
        self._active_frame = None
        self._animating = False
        self._transition_after = None

        self._build_frames()
        self.show_screen('welcome')

    def show_screen(self, route_name):
        canonical = canonical_route(route_name) or route_name
        frame = self.frames.get(canonical)
        if not frame:
            print(f'Pantalla no registrada: {route_name}')
            return
        if self._animating:
            return
        self.current_route = canonical
        self._start_transition(frame)

    def get_preferences(self):
        return clone_preferences(self.preferences)

    def apply_preferences(self, new_state):
        updated = merge_preferences(self.preferences, new_state)
        if updated == self.preferences:
            return
        self.preferences = updated
        snapshot = self.get_preferences()
        for frame in self.frames.values():
            handler = getattr(frame, 'on_preferences_changed', None)
            if callable(handler):
                try:
                    handler(snapshot)
                except Exception as exc:  # pragma: no cover
                    print(f'No se pudo actualizar preferencias en {frame}: {exc}')

    def _build_frames(self):
        for route, cls in SCREENS.items():
            frame = cls(self.container, controller=self)
            frame.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)
            frame.place_forget()
            self.frames[route] = frame

    def _rebuild_frames(self):
        current = self.current_route or 'welcome'
        for frame in self.frames.values():
            try:
                frame.destroy()
            except tk.TclError:
                pass
        self.frames = {}
        self._active_frame = None
        self._animating = False
        self._transition_after = None
        self._build_frames()
        self.show_screen(current)

    def recreate_screen(self, route):
        canonical = canonical_route(route) or route
        cls = SCREENS.get(canonical)
        if not cls:
            return
        old_frame = self.frames.get(canonical)
        was_current = self.current_route == canonical
        if old_frame:
            try:
                old_frame.destroy()
            except tk.TclError:
                pass
        new_frame = cls(self.container, controller=self)
        new_frame.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)
        new_frame.place_forget()
        self.frames[canonical] = new_frame
        if was_current:
            self._active_frame = None
            self.show_screen(canonical)

    def _start_transition(self, new_frame):
        self.container.update_idletasks()
        width = max(1, self.container.winfo_width())
        if width < 10:
            fallback = self.winfo_width()
            width = fallback if fallback > 10 else 430
        height = max(1, self.container.winfo_height())

        if self._transition_after:
            try:
                self.after_cancel(self._transition_after)
            except tk.TclError:
                pass
            self._transition_after = None

        old_frame = self._active_frame
        if old_frame is None:
            new_frame.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)
            new_frame.lift()
            self._active_frame = new_frame
            return

        old_frame.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)
        old_frame.lift()

        new_frame.place(in_=self.container, x=width, y=0, relwidth=1, relheight=1)
        new_frame.lift()

        steps = 18
        interval = 12
        self._animating = True

        def animate(step=0):
            if step > steps:
                new_frame.place_configure(x=0, y=0)
                old_frame.place_forget()
                self._active_frame = new_frame
                self._animating = False
                self._transition_after = None
                return

            offset = int(width * step / steps)
            old_frame.place_configure(x=-offset, y=0)
            new_frame.place_configure(x=width - offset, y=0)
            self._transition_after = self.after(interval, lambda: animate(step + 1))

        animate()

if __name__ == '__main__':
    app = TkApp()
    app.mainloop()
