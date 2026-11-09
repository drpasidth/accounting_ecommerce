"""Post-render HTML translation for English UI mode (Thai fixed text → English)."""

import re

from .ui_i18n import translate_phrase

_THAI_RE = re.compile(r'[\u0E00-\u0E7F]')
_TEXT_NODE_RE = re.compile(r'>([^<]+)<', re.DOTALL)
_ATTR_RE = re.compile(
    r'\b(title|placeholder|aria-label|alt|data-loading-message|data-confirm)=("|\')(.*?)\2',
    re.IGNORECASE | re.DOTALL,
)
_SKIP_BLOCK_RE = re.compile(
    r'(<(?:style|noscript)\b[^>]*>)(.*?)(</(?:style|noscript)>)',
    re.IGNORECASE | re.DOTALL,
)


def _contains_thai(text):
    return bool(text and _THAI_RE.search(text))


def _translate_segment(text, lang):
    if not _contains_thai(text):
        return text
    return translate_phrase(text, lang)


def _translate_text_nodes(html, lang):
    def repl(match):
        inner = match.group(1)
        if not _contains_thai(inner):
            return match.group(0)
        return '>' + _translate_segment(inner, lang) + '<'

    return _TEXT_NODE_RE.sub(repl, html)


def _translate_attributes(html, lang):
    def repl(match):
        attr, quote, value = match.group(1), match.group(2), match.group(3)
        if not _contains_thai(value):
            return match.group(0)
        return f'{attr}={quote}{_translate_segment(value, lang)}{quote}'

    return _ATTR_RE.sub(repl, html)


def _translate_script_blocks(html, lang):
    """Translate inline JS strings (DataTables language, confirm dialogs)."""

    def repl(match):
        open_tag, body, close_tag = match.group(1), match.group(2), match.group(3)
        if not _contains_thai(body):
            return match.group(0)
        return open_tag + _translate_segment(body, lang) + close_tag

    return re.sub(
        r'(<script\b[^>]*>)(.*?)(</script>)',
        repl,
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )


def translate_html_content(content, lang='en'):
    """
    Translate Thai UI literals in rendered HTML when language is English.
    Skips <style> and <noscript> blocks; translates text nodes, common
    attributes, and inline <script> string literals.
    """
    if lang != 'en':
        return content
    if isinstance(content, bytes):
        try:
            html = content.decode('utf-8')
        except UnicodeDecodeError:
            return content
        encoding = 'utf-8'
    else:
        html = content
        encoding = None

    if not _contains_thai(html):
        return content

    # Preserve style/noscript blocks verbatim
    preserved = []

    def stash(match):
        preserved.append(match.group(0))
        return f'<!--UI_SKIP_{len(preserved) - 1}-->'

    html = _SKIP_BLOCK_RE.sub(stash, html)
    html = _translate_attributes(html, lang)
    html = _translate_text_nodes(html, lang)
    html = _translate_script_blocks(html, lang)

    for idx, block in enumerate(preserved):
        html = html.replace(f'<!--UI_SKIP_{idx}-->', block)

    if encoding:
        return html.encode(encoding)
    return html


def should_translate_response(request, response):
    if response.status_code != 200:
        return False
    content_type = response.get('Content-Type', '')
    if 'text/html' not in content_type:
        return False
    path = (request.path or '').lower()
    if any(path.endswith(ext) for ext in ('.pdf', '.xlsx', '.xls', '.csv', '.json', '.png', '.jpg')):
        return False
    if path.startswith('/admin/'):
        return False
    return True
