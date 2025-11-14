import os
import unicodedata
from typing import Optional

# Canonical route identifiers for the Tk screens
REGISTERED_ROUTES = {
    'welcome',      # screen9
    'login',        # screen8
    'signup',       # screen7
    'home',         # screen10
    'profile',      # screen11
    'reviews',      # screen12
    'ar',           # screen13
    'places',       # screen14
    'reservations', # screen15
    'shared',       # screen16
    'settings',     # screen17
    'cart',         # screen18
    'support',      # screen19
    'coupons',      # screen20
    'payments',     # pagos y reembolsos
}

ROUTE_ALIASES = {
    'pantalla 7': 'signup',
    'pantalla 8': 'login',
    'pantalla 9': 'welcome',
    'pantalla 10': 'home',
    'pantalla 11': 'profile',
    'pantalla 12': 'reviews',
    'pantalla 13': 'ar',
    'pantalla 14': 'places',
    'pantalla 15': 'reservations',
    'pantalla 16': 'shared',
    'pantalla 17': 'settings',
    'pantalla 18': 'cart',
    'pantalla 19': 'support',
    'pantalla 20': 'coupons',
    'inicio': 'welcome',
    'start': 'welcome',
    'home': 'home',
    'principal': 'home',
    'dashboard': 'home',
    'inicio sesion': 'login',
    'log in': 'login',
    'login': 'login',
    'sign up': 'signup',
    'registro': 'signup',
    'signup': 'signup',
    'perfil': 'profile',
    'usuario': 'profile',
    'resenas': 'reviews',
    'resen as': 'reviews',
    'resenas del dia': 'reviews',
    'compartidos': 'shared',
    'mis lugares': 'places',
    'lugares': 'places',
    'mis reservas': 'reservations',
    'cupones': 'coupons',
    'realidad aumentada': 'ar',
    'ayuda': 'support',
    'soporte': 'support',
    'carrito': 'cart',
    'compras': 'cart',
    'ajustes': 'settings',
    'configuracion': 'settings',
    'pagos': 'payments',
    'pagos y reembolsos': 'payments',
    'reembolsos': 'payments',
    'payment': 'payments',
}

SIDEBAR_ROUTE_MAP = {
    'inicio': 'home',
    'mis lugares': 'places',
    'mis reservas': 'reservations',
    'cupones': 'coupons',
    'realidad aumentada': 'ar',
    'resenas': 'reviews',
    'compartidos': 'shared',
}

ICON_ROUTE_KEYWORDS = {
    'usuario': 'profile',
    'perfil': 'profile',
    'carrito': 'cart',
    'compras': 'cart',
    'ayuda': 'support',
    'interrogacion': 'support',
    'faq': 'support',
}

SETTINGS_ROUTE = 'settings'


def _normalize(text: Optional[str]) -> str:
    if not text:
        return ''
    normalized = unicodedata.normalize('NFD', text)
    normalized = ''.join(ch for ch in normalized if unicodedata.category(ch) != 'Mn')
    normalized = normalized.replace('\n', ' ')
    return ' '.join(normalized.lower().split())


def canonical_route(name: Optional[str]) -> Optional[str]:
    norm = _normalize(name)
    if not norm:
        return None
    if norm in REGISTERED_ROUTES:
        return norm
    return ROUTE_ALIASES.get(norm)


def resolve_sidebar_route(label: Optional[str]) -> Optional[str]:
    norm = _normalize(label)
    return SIDEBAR_ROUTE_MAP.get(norm) or ROUTE_ALIASES.get(norm)


def resolve_icon_route(source: Optional[str]) -> Optional[str]:
    basename = _normalize(os.path.splitext(os.path.basename(source or ''))[0])
    for keyword, route in ICON_ROUTE_KEYWORDS.items():
        if keyword in basename:
            return route
    return ROUTE_ALIASES.get(basename)


__all__ = [
    'canonical_route',
    'resolve_sidebar_route',
    'resolve_icon_route',
    'SETTINGS_ROUTE',
]
