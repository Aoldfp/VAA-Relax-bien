try:
    from ..app_preferences import DEFAULT_APP_PREFERENCES
except ImportError:
    from app_preferences import DEFAULT_APP_PREFERENCES

ACCENT_FALLBACK = DEFAULT_APP_PREFERENCES['accent']

TRANSLATIONS = {
    'es': {
        'title_shared': 'Compartidos',
        'title_reviews': 'Reseñas',
        'title_places': 'Mis lugares',
        'title_reservations': 'Mis reservas',
        'title_cart': 'Compras',
        'title_support': 'Ayuda',
        'title_coupons': 'Cupones',
        'title_payments': 'Pagos y reembolsos',
        'title_ar': 'Imágenes en Realidad Aumentada',
        'title_profile': 'Perfil de usuario',
    },
    'en': {
        'title_shared': 'Shared',
        'title_reviews': 'Reviews',
        'title_places': 'My places',
        'title_reservations': 'My bookings',
        'title_cart': 'Shopping',
        'title_support': 'Help center',
        'title_coupons': 'Coupons',
        'title_payments': 'Payments & refunds',
        'title_ar': 'Augmented Reality gallery',
        'title_profile': 'User profile',
    },
    'pt': {
        'title_shared': 'Compartilhados',
        'title_reviews': 'Avaliações',
        'title_places': 'Meus lugares',
        'title_reservations': 'Minhas reservas',
        'title_cart': 'Compras',
        'title_support': 'Ajuda',
        'title_coupons': 'Cupons',
        'title_payments': 'Pagamentos e reembolsos',
        'title_ar': 'Galeria de Realidade Aumentada',
        'title_profile': 'Perfil do usuário',
    },
}


def get_accent_color(host, default=ACCENT_FALLBACK):
    controller = getattr(host, 'controller', None)
    if controller and hasattr(controller, 'get_preferences'):
        prefs = controller.get_preferences() or {}
        return prefs.get('accent', default)
    return default


def get_language(host, default=DEFAULT_APP_PREFERENCES['language']):
    controller = getattr(host, 'controller', None)
    if controller and hasattr(controller, 'get_preferences'):
        prefs = controller.get_preferences() or {}
        return prefs.get('language', default)
    return default


def translate_text(host_or_lang, key, fallback=''):
    if isinstance(host_or_lang, str):
        lang = host_or_lang or DEFAULT_APP_PREFERENCES['language']
    else:
        lang = get_language(host_or_lang)
    bundle = TRANSLATIONS.get(lang, {})
    if key in bundle:
        return bundle[key]
    return fallback or key


__all__ = ['get_accent_color', 'get_language', 'translate_text', 'ACCENT_FALLBACK']
