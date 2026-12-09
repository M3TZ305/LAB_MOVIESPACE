from django import template

register = template.Library()

# Stable sample artwork, including for legacy demo members without a Profile.
DEMO_AVATARS = {
    'ms.noura94073': 'edge-of-the-world.webp',
    'ms.salman90319': 'diriyah.webp',
    'ms.haya24820': 'earthrise.webp',
    'ms.fahad14861': 'mountains.webp',
    'ms.reem36651': 'riyadh-kafd.webp',
    'ms.naif17701': 'desert.webp',
    'ms.sara30824': 'galaxy.webp',
    'ms.turki63941': 'riyadh.webp',
    'ms.alanoud38713': 'heritage.webp',
    'ms.rakan48206': 'saturn.webp',
}


@register.filter
def fallback_avatar(username):
    filename = DEMO_AVATARS.get(username)
    if filename:
        return f'defaults/reviewers/{filename}'
    return 'defaults/avatar.svg'
