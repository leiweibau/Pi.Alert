"""Format Pi.Alert report values and links for HTML and plain-text mail."""
from html import escape
import re
import socket
from urllib.parse import quote

from service_url_policy import ServiceUrlError, validate_service_url


_DASHBOARD_SLOT = '<!-- DASHBOARD_LINK -->'
_SECTION = re.compile(r'<SECTION_([A-Z_]+)>(.*?)</SECTION_\1>', re.DOTALL)


def render_sections(plain, rich, sections):
    """Render the templates once so text from earlier rows remains literal."""
    def render(match, index):
        name, template = match.groups()
        rows = sections.get(name)
        if not rows or not rows[index]:
            return ''
        return template.replace('<TABLE_{}>'.format(name), rows[index])

    return (_SECTION.sub(lambda match: render(match, 0), plain),
            _SECTION.sub(lambda match: render(match, 1), rich))


def _usable_url(url):
    """Validate the configured HTTP(S) link without resolving or fetching it."""
    try:
        validate_service_url(url)
    except ServiceUrlError:
        return False
    return True


def add_dashboard_link(plain_text, html_text, dashboard_url):
    """Add the mail-only footer after the content for all channels is built."""
    link = ''
    if _usable_url(dashboard_url):
        plain_text = plain_text.rstrip() + '\n\nOpen Pi.Alert Dashboard: ' + dashboard_url + '\n'
        link = ('<br><a style="color:#ffffff;text-decoration:underline" href="{}">'
                'Open Pi.Alert Dashboard</a>').format(escape(dashboard_url))
    if _DASHBOARD_SLOT in html_text:
        html_text = html_text.replace(_DASHBOARD_SLOT, link, 1)
    else:
        # DHCP, test and system messages arrive as escaped HTML fragments.
        html_text += ('<div style="background:#46802e;color:#ffffff;text-align:center;'
                      'font: bold 13px sans-serif;padding:8px;margin-top:12px">'
                      'Pi.Alert - {}{}</div>').format(escape(socket.gethostname()), link)
    return plain_text, html_text


def format_html(template, *values):
    """Interpolate database values as text, never as tags or attributes."""
    return template.format(*(escape(str(value)) for value in values))


def scan_source_label(source, satellites):
    if source == 'local':
        return 'local'
    return satellites.get(source) or 'Unknown satellite'


def report_device_id(mac, satellites):
    # Satellite internet entries use the access token as part of the device ID.
    identifier = str(mac)
    if identifier.lower().startswith('internet - '):
        return 'Internet - ' + scan_source_label(identifier[len('Internet - '):], satellites)
    return identifier


def device_html_row(prefix, mac, label, *values):
    """Keep regular MAC links, but never embed a satellite token in a URL."""
    device = escape(str(label))
    identifier = str(mac)
    if not identifier.lower().startswith('internet - ') and _usable_url(prefix):
        href = prefix + quote(identifier, safe=':')
        device = '<a href="{}">{}</a>'.format(escape(href), device)
    cells = [device] + [escape(str(value)) for value in values]
    return '<tr><td>' + '</td><td>'.join(cells) + '</td></tr>\n'
