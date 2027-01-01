#!/usr/bin/env python3
"""Build the English, self-contained Pi.Alert manual before creating a release.

Build dependencies only: mistune==3.1.4 and Pillow. From the project root run

    python3 install/generate_documentation.py --download-images
    python3 install/generate_documentation.py --check

For releases, --download-images fetches each linked image once via HTTPS.
Local favicons come from front/img/. No previous HTML or asset checkout is
needed. Offline builds can use --assets (first directory wins) and reuse
the embedded images from a previous build.
Include front/documentation.html in pialert_latest.tar. No runtime build or
network access is required. Only build from trusted project sources.
"""
import argparse
import base64
import json
import posixpath
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

import mistune
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUTPUT = ROOT / 'front' / 'documentation.html'
TEMPLATE = Path(__file__).with_name('documentation.html.in')
ASSET_URL = 'https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/'
PROJECT_URL = 'https://github.com/leiweibau/Pi.Alert/blob/main/'
DATA_TAG = '<script id="data" type="application/json">'
MARKDOWN = mistune.create_markdown(escape=False, plugins=['table', 'strikethrough', 'task_lists'])

# The first three entries on each card are visible before expanding it.
AREAS = [
    ('Getting started and appearance', 'rocket', [
        ('Install Pi.Alert', '../README.md#installation'),
        ('First start guide', 'FIRST_START_GUIDE.md'),
        ('Customize the interface and filters', 'APPEARANCE.md'),
        ('Check distribution requirements', 'LINUX-DISTRIBUTIONS.md'),
        ('Preview screens and themes', 'SCREENSHOTS.md'),
        ('Choose a favicon', 'ICONS.md'),
    ]),
    ('Scans and imports', 'radar', [
        ('Set up networks, VLANs and schedules', 'SCANNING.md'),
        ('Connect Pi-hole', 'IMPORTS.md#pi-hole-dns'),
        ('Connect a satellite', 'SATELLITES.md'),
        ('Use a satellite proxy', 'PROXY_MODE.md'),
        ('Set up proxy authentication', 'PROXY_MODE.md#http-basic-authentication'),
        ('Run without Internet access', 'OFFLINE_MODE.md'),
        ('Choose an import source', 'IMPORTS.md'),
        ('Import Pi-hole DHCP leases', 'IMPORTS.md#pi-hole-dhcp'),
        ('AdGuard Home', 'IMPORTS.md#adguard-home'),
        ('FRITZ!Box', 'IMPORTS.md#fritzbox'),
        ('MikroTik', 'IMPORTS.md#mikrotik'),
        ('UniFi', 'IMPORTS.md#unifi'),
        ('OpenWrt', 'IMPORTS.md#openwrt'),
        ('AsusWRT', 'IMPORTS.md#asuswrt'),
        ('pfSense', 'IMPORTS.md#pfsense'),
        ('OPNsense', 'IMPORTS.md#opnsense'),
        ('OPNsense permissions', 'IMPORTS.md#custom-least-privilege-acl'),
    ]),
    ('Devices and monitoring', 'devices', [
        ('Edit and group devices', 'DEVICE_MANAGEMENT.md'),
        ('Identify private MAC addresses', 'RAMDOM_MAC.md'),
        ('Monitor web services and ICMP hosts', 'guide/007.md#web-services'),
        ('Identify an iPhone or iPad', 'DEVICE_MANAGEMENT.md#ios'),
        ('Identify an Android device', 'DEVICE_MANAGEMENT.md#android'),
        ('Edit several devices at once', 'BULKEDITOR.md'),
        ('Assign vendors', 'VENDOR_ASSIGNMENT.md'),
        ('Map the network and ports', 'NETWORK_RELATIONSHIP.md'),
        ('Actions, Wake-on-LAN and speed tests', 'TOOLS.md'),
        ('Set up web services', 'WEBSERVICES.md'),
        ('Set up ICMP monitoring', 'ICMP_MONITORING.md'),
        ('Events, presence and journal', 'guide/006.md'),
        ('Read the dashboard', 'guide/008.md#read-the-dashboard'),
    ]),
    ('Notifications and integrations', 'bell', [
        ('Choose a notification channel', 'NOTIFICATIONS.md#choose-a-channel'),
        ('MQTT and Home Assistant', 'NOTIFICATIONS.md#mqtt-and-home-assistant'),
        ('Use the API and try examples', 'API-USAGE.md'),
        ('Set up email', 'NOTIFICATION_MAIL.md'),
        ('Set up Telegram', 'NOTIFICATION_TELEGRAM.md'),
        ('Set up ntfy', 'NOTIFICATION_NTFY.md'),
        ('Set up Pushsafer', 'NOTIFICATION_PUSHSAFER.md'),
        ('Set up Pushover', 'NOTIFICATION_PUSHOVER.md'),
        ('Home Assistant via REST', 'API-USAGE.md#home-assistant'),
        ('Homepage widget', 'API-USAGE.md#homepage'),
        ('Read reports', 'guide/001.md#reports'),
        ('Sample report · IP address change', 'report_sample_1.html'),
        ('Sample report · Device alerts', 'report_sample_2.html'),
    ]),
    ('Maintenance and security', 'shield', [
        ('Back up and restore', 'BACKUP_RESTORE.md'),
        ('Update Check', 'MAINTENANCE.md#update-check'),
        ('Set up two-factor authentication', 'OTP.md'),
        ('Update Pi.Alert from the terminal', '../README.md#updating'),
        ('Secure your installation', 'SECURITY.md'),
        ('Maintain and clean up records', 'MAINTENANCE.md'),
        ('Move or reinstall Pi.Alert', 'MIGRATION_HOME_TO_OPT.md'),
        ('Uninstall Pi.Alert', 'UNINSTALL.md'),
    ]),
    ('Help and troubleshooting', 'help', [
        ('Find a problem by symptom', 'TROUBLESHOOTING.md'),
        ('Frequently asked questions', 'HELP_FAQ.md'),
        ('Recover a lost authenticator', 'OTP.md#recover-access'),
        ('No devices after a scan', 'TROUBLESHOOTING.md#no-devices-after-a-scan'),
        ('Pi-hole returns no data', 'TROUBLESHOOTING.md#pi-hole-6-url-or-json-errors-during-a-scan'),
        ('A notification is missing', 'NOTIFICATIONS.md#trace-a-missing-notification'),
        ('Recover from a failed update', 'TROUBLESHOOTING.md#repair-after-a-failed-update'),
        ('A phone keeps appearing as new', 'DEVICE_MANAGEMENT.md#after-changing-the-wi-fi-address'),
    ]),
    ('Reference', 'book', [
        ('pialert.conf', 'PIALERT_CONF.md'),
        ('pialert-cli', 'PIALERTCLI.md'),
        ('Feature comparison', 'VERSIONCOMPARE.md'),
        ('Documentation index', 'README.md'),
    ]),
    ('For contributors', 'code', [
        ('Add a configuration setting', 'ADDING_CONFIGURATION_SETTINGS.md'),
        ('CSRF protection', 'CSRF_PROTECTION.md'),
        ('Report a security issue', 'SECURITY.md#reporting-security-vulnerabilities'),
    ]),
]


def page_id(path):
    # Use stable URLs even when the file list is reordered.
    special = {'../README.md': 'project', 'RAMDOM_MAC.md': 'private-mac'}
    return special.get(path, path.rsplit('.', 1)[0].lower().replace('_', '-').replace('/', '-'))


def slug(text):
    return re.sub(r'[^\w -]', '', text.lower().strip()).replace(' ', '-')


def previous_images():
    if not OUTPUT.is_file():
        return {}
    data = OUTPUT.read_text(encoding='utf-8').partition(DATA_TAG)[2].partition('</script>')[0]
    return json.loads(data)['images'] if data else {}


def download_image(url):
    if not url.startswith((ASSET_URL, 'https://9to5mac.com/wp-content/uploads/')):
        raise ValueError(f'Unsupported documentation image URL: {url}')
    # Use the system curl and its certificate store on the packaging host.
    result = subprocess.run([
        'curl', '-q', '--fail', '--silent', '--show-error', '--location',
        '--proto', '=https', '--max-redirs', '5', '--connect-timeout', '10',
        '--max-time', '30', '--retry', '2', '--max-filesize', '16777216',
        '--url', url,
    ], capture_output=True)
    if result.returncode:
        raise OSError(f'{url}: {result.stderr.decode(errors="replace").strip()}')
    return result.stdout


def image_bytes(url, assets, previous, download):
    if url.startswith('/front/img/'):
        local = (ROOT / url[1:]).resolve()
        local.relative_to((ROOT / 'front' / 'img').resolve())
        return local.read_bytes()
    if download:
        return download_image(url)
    rel = url[len(ASSET_URL):] if url.startswith(ASSET_URL) else Path(urlsplit(url).path).name
    if not rel or Path(rel).is_absolute() or '..' in Path(rel).parts:
        raise ValueError(f'Invalid image path: {url}')
    for directory in assets:
        source = directory / rel
        if source.is_file():
            return source.read_bytes()
    if url in previous:
        return base64.b64decode(previous[url].partition(',')[2], validate=True)
    raise FileNotFoundError(f'Provide {rel} via --assets for {url}')


def render_page(path, text, picture, references):
    headings = []

    def heading(match):
        level, title = match.groups()
        label = unescape(re.sub('<[^>]+>', '', title))
        tag = slug(label)
        headings.append((label, tag))
        return f'<h{level} id="{tag}">{title}</h{level}>'

    def link(match):
        url = unescape(match[1])
        if not url.startswith(('https://', 'http://', 'mailto:')):
            name, _, tag = url.partition('#')
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(path), name)) if name else path
            dest = dest.removeprefix('../docs/')
            if dest.endswith(('.md', '.html')):
                references.add((dest, tag))
                fragment = page_id(dest) + ('/' + tag if tag else '')
                return f'href="#{escape(fragment)}"'
            local = (DOCS / dest).resolve()
            if not local.is_file():
                raise FileNotFoundError(local)
            url = PROJECT_URL + local.relative_to(ROOT).as_posix()
        return f'target="_blank" rel="noopener noreferrer" href="{escape(url)}"'

    if path == '../README.md':
        text = ('# Installation and updates\n\n' +
                text[text.index('## Installation\n'):text.index('## Documentation\n')] +
                text[text.index('## Contact\n'):text.index('## Credits\n')])
    if path.endswith('.html'):
        title = {'report_sample_1.html': 'Internet IP changed',
                 'report_sample_2.html': 'New and down devices'}[path]
        text = re.sub(r'<a href="https://pialert.example.org/[^"]+">(.*?)</a>', r'<span>\1</span>', text)
        body = f'<h1>Sample report · {title}</h1><iframe sandbox title="{title}" srcdoc="{escape(text)}"></iframe>'
        return dict(path=path, title=title, head=[], body=body)

    body = MARKDOWN(text).replace('<a name=', '<a id=')
    body = re.sub(r'<h([1-6])>(.*?)</h\1>', heading, body, flags=re.S)
    body = re.sub(r'<img src="([^"]+)"', picture, body)
    body = re.sub(r'href="([^"]*)"', link, body)
    body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    if path == 'PIALERTCLI.md':
        body = re.sub(r'<tr>\s*<td>([a-z][a-z_]+)( |<)', r'<tr id="cmd-\1"><td>\1\2', body)
    if path == 'PIALERT_CONF.md':
        body = re.sub(r'<tr>\s*<td>([A-Z_0-9]+)</td>', r'<tr id="key-\1"><td>\1</td>', body)
    if body.count('data-image=') != len(re.findall(r'!\[[^]]*\][(\[]', text)):
        raise ValueError(f'Unresolved image in {path}')
    return dict(path=path, title=headings[0][0], head=headings[1:], body=body)


def build(assets, download=False):
    previous = {} if download else previous_images()
    urls = {}

    def picture(match):
        url = unescape(match[1])
        urls[url] = None
        return f'<img data-image="{escape(url)}"'

    def load_image(url):
        data = image_bytes(url, assets, previous, download)
        try:
            with Image.open(BytesIO(data), formats=('PNG', 'JPEG', 'GIF', 'WEBP')) as img:
                width, height = img.size
                image_format = img.format
                mime = img.get_format_mimetype()
                img.verify()
            # Some formats only detect truncated downloads while decoding pixels.
            with Image.open(BytesIO(data), formats=(image_format,)) as decoded:
                decoded.load()
        except (OSError, SyntaxError, ValueError) as error:
            raise ValueError(f'Invalid image at {url}: {error}') from error
        return width, height, f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')

    files = sorted(p.relative_to(DOCS).as_posix() for p in DOCS.rglob('*') if p.suffix in ('.md', '.html'))
    names = {path: page_id(path) for path in files + ['../README.md']}
    if len(set(names.values())) != len(names):
        raise ValueError('Duplicate document ID')
    references = set()
    pages = {key: render_page(path, (DOCS / path).read_text(encoding='utf-8'), picture, references)
             for path, key in names.items()}
    areas = [(title, icon, items.copy()) for title, icon, items in AREAS]
    for i, path in enumerate((p for p in files if p.startswith('guide/')), 1):
        areas[0][2].append((f"{i} · {pages[names[path]]['title']}", path))
    for _, _, items in areas:
        for _, target in items:
            path, _, tag = target.partition('#')
            references.add((path, tag))
    listed = {target.partition('#')[0] for _, _, items in areas for _, target in items}
    if set(names) - listed:
        raise ValueError(f'Add pages to AREAS: {set(names) - listed}')
    for path, tag in references:
        if path not in names or (tag and f'id="{tag}"' not in pages[names[path]]['body']):
            raise ValueError(f'Missing link target: {path}#{tag}')
    # Keep the original document order regardless of download completion order.
    images, dimensions = {}, {}
    with ThreadPoolExecutor(max_workers=5 if download else 1) as pool:
        for url, (width, height, src) in zip(urls, pool.map(load_image, urls)):
            images[url] = src
            dimensions[escape(url)] = (width, height)

    def size_image(match):
        width, height = dimensions[match[1]]
        return f'<img width="{width}" height="{height}" loading="lazy" data-image="{match[1]}"'

    for page in pages.values():
        page['body'] = re.sub(r'<img data-image="([^"]+)"', size_image, page['body'])
    data = dict(pages=pages, names=names, areas=areas, images=images)
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return TEMPLATE.read_text(encoding='utf-8').replace('DATA_HERE', payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--assets', type=Path, action='append', default=[])
    source.add_argument('--download-images', action='store_true',
                        help='Fetch current remote images without using a cached manual.')
    parser.add_argument('--check', action='store_true', help='Fail if the packaged manual is stale.')
    args = parser.parse_args()
    try:
        result = build(args.assets, download=args.download_images)
    except (OSError, ValueError) as error:
        raise SystemExit(f'Documentation build failed: {error}') from error
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding='utf-8') != result:
            raise SystemExit('Rebuild front/documentation.html before packaging.')
    else:
        OUTPUT.write_text(result, encoding='utf-8')
    print(f'{OUTPUT} ({len(result.encode("utf-8")):,} bytes)')


if __name__ == '__main__':
    main()
