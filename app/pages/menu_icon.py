from functools import lru_cache

from PIL import Image, ImageDraw, ImageTk


@lru_cache(maxsize=8)
def get_menu_icon(bg_color='#5b78a8', line_color='#1b1b1b', size=(45, 47)):
    """Return a reusable PhotoImage for the hamburger icon."""
    width, height = size
    img = Image.new('RGBA', size, bg_color)
    draw = ImageDraw.Draw(img)

    margin_x = int(width * 0.18)
    line_height = max(4, height // 14)
    spacing = line_height * 2
    start_y = height // 6

    for i in range(3):
        top = start_y + i * spacing
        draw.rounded_rectangle(
            (margin_x, top, width - margin_x, top + line_height),
            radius=line_height // 2,
            fill=line_color,
        )

    return ImageTk.PhotoImage(img)


__all__ = ['get_menu_icon']
