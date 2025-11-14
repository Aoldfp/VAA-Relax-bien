import copy

DEFAULT_APP_PREFERENCES = {
    'language': 'es',
    'theme': 'light',
    'accent': '#5b78a8',
    'notifications': {
        'promos': True,
        'reminders': True,
        'security_alerts': True,
    },
}


def clone_preferences(state=None):
    source = state or DEFAULT_APP_PREFERENCES
    cloned = {
        'language': source.get('language', DEFAULT_APP_PREFERENCES['language']),
        'theme': source.get('theme', DEFAULT_APP_PREFERENCES['theme']),
        'accent': source.get('accent', DEFAULT_APP_PREFERENCES['accent']),
        'notifications': {},
    }
    notif_src = source.get('notifications', {})
    for key, default in DEFAULT_APP_PREFERENCES['notifications'].items():
        cloned['notifications'][key] = notif_src.get(key, default)
    return cloned


def merge_preferences(current, new_state):
    base = clone_preferences(current)
    incoming = new_state or {}
    for key in ('language', 'theme', 'accent'):
        if key in incoming:
            base[key] = incoming[key]
    if 'notifications' in incoming:
        base['notifications'].update(incoming['notifications'])
    return base


__all__ = ['DEFAULT_APP_PREFERENCES', 'clone_preferences', 'merge_preferences']
