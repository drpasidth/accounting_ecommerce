"""UI language switching (session-based Thai / English)."""

from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from .ui_i18n import SESSION_KEY, SUPPORTED_LANGUAGES


@require_POST
def set_language_view(request):
    """Switch UI language (th/en) stored in session."""
    lang = (request.POST.get('language') or '').strip().lower()
    if lang in SUPPORTED_LANGUAGES:
        request.session[SESSION_KEY] = lang
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    tenant = getattr(request, 'tenant', None)
    if tenant:
        slug_prefix = f'/{tenant.slug}'
        if not next_url.startswith(slug_prefix):
            if next_url.startswith('/'):
                next_url = f'{slug_prefix}{next_url}'
            else:
                next_url = f'{slug_prefix}/{next_url}'
    return redirect(next_url)
