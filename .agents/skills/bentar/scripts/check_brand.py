"""Check the BENTAR. brand kit and, optionally, an authored HyperFrames index.html."""
import argparse
from dataclasses import dataclass, field
from decimal import Decimal
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]
CREDIT = 'BENTAR. by abdtirtayasa24'
FONT = 'assets/fonts/space-grotesk-latin.woff2'
STYLES = ('assets/tokens.css', 'components/credit.css')
SVG = '{http://www.w3.org/2000/svg}'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())


class BrandError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise BrandError(message)


@dataclass
class Element:
    tag: str
    attrs: dict[str, str | None]
    children: list['Element | str'] = field(default_factory=list)

    @property
    def text(self) -> str:
        return ''.join(child.text if isinstance(child, Element) else child for child in self.children)

    def structure(self) -> tuple:
        children = tuple(child.structure() if isinstance(child, Element) else ' '.join(child.split())
                         for child in self.children if isinstance(child, Element) or child.strip())
        return self.tag, self.attrs, children


class Markup(HTMLParser):
    """Track explicit HTML nesting; never execute scripts or resolve URLs."""

    def __init__(self, source: str):
        super().__init__()
        self.elements: list[Element] = []
        self.stack: list[Element] = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        element = Element(tag, dict(attrs))
        self.elements.append(element)
        if self.stack:
            self.stack[-1].children.append(element)
        if tag not in VOID:
            self.stack.append(element)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.stack:
            self.stack[-1].children.append(data)


def text(path: Path) -> str:
    return path.read_text(encoding='utf-8')


def number(value: str | None) -> Decimal:
    raw = (value or '').strip()
    if not re.fullmatch(r'(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)', raw):
        raise BrandError(f'Expected a decimal timing or dimension, got {value!r}')
    return Decimal(raw)


def only(elements: list[Element], key: str, value: str) -> Element:
    matches = [element for element in elements if element.attrs.get(key) == value]
    require(len(matches) == 1, f'Expected exactly one {key}="{value}"')
    return matches[0]


def declarations(style: str) -> dict[str, str]:
    return {name.strip(): value.strip() for pair in style.split(';')
            for name, _, value in [pair.partition(':')] if name.strip() and _}


def check_credit_css() -> None:
    css = text(SKILL / STYLES[1])
    for selector, expected in {
        '@font-face': {'font-family': '"Space Grotesk"', 'src': f'url("../{FONT}") format("woff2")'},
        '#bentar-credit': {'position': 'absolute', 'inset': '0', 'z-index': 'var(--bentar-credit-z-index)'},
        '#bentar-credit .bentar-credit__badge': {
            'position': 'absolute', 'right': 'var(--bentar-safe-right)',
            'top': 'var(--bentar-safe-top)', 'color': 'var(--bentar-brand-alternative-light)',
            'background-color': 'var(--bentar-brand-background)', 'padding': '8px 16px',
            'font': 'var(--bentar-credit-weight) var(--bentar-credit-size)/1.125 var(--bentar-headline)',
        },
        '#bentar-credit .bentar-credit__badge > .bentar-credit__brand': {
            'color': 'var(--bentar-brand-foreground)',
        },
    }.items():
        match = re.search(rf'{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
        require(match is not None and expected.items() <= declarations(match[1]).items(),
                f'Credit CSS does not match the brand contract: {selector}')
        if selector == '#bentar-credit .bentar-credit__badge':
            require('bottom' not in declarations(match[1]), 'Credit CSS must not anchor the badge to the bottom')
    require(not re.search(r'\b(?:animation|transition)(?:-[\w-]+)?\s*:', css),
            'Credit CSS must not animate')


def check_library() -> None:
    tokens = json.loads(text(SKILL / 'tokens.json'))
    branding = tokens['branding']
    require((tokens['brand'], branding['author'], branding['tagline'], branding['symbol']) ==
            ('BENTAR.', 'abdtirtayasa24', 'Emang sesederhana itu?', 'B.'), 'Brand identity changed')
    require((branding['foreground'], branding['background'], branding['alternatives']) ==
            ('#C8F560', '#111418', ['#F3F0E7', '#111418']), 'Brand palette changed')
    require(branding['credit'] == {
        'text': CREDIT, 'fontFamily': 'Space Grotesk', 'fontWeight': 600, 'fontSizePx': 32,
        'topPx': 160, 'rightPx': 160, 'brandColor': '#C8F560', 'authorColor': '#F3F0E7',
        'background': '#111418', 'zIndex': 10000,
    }, 'Credit tokens changed')
    css_tokens = declarations(text(SKILL / STYLES[0]).split('{', 1)[1])
    for name, expected in {
        'lime': '#C8F560', 'ink': '#111418', 'paper': '#F3F0E7',
        'headline': '"Space Grotesk", Arial, sans-serif',
        'brand-foreground': 'var(--bentar-lime)', 'brand-background': 'var(--bentar-ink)',
        'brand-alternative-light': 'var(--bentar-paper)', 'brand-alternative-dark': 'var(--bentar-ink)',
        'credit-weight': '600', 'credit-size': '32px', 'credit-z-index': '10000',
        'safe-top': '160px', 'safe-right': '160px', 'safe-bottom': '340px',
    }.items():
        require(css_tokens.get(f'--bentar-{name}') == expected, f'CSS token mismatch: {name}')
    credit = only(Markup(text(SKILL / 'components/credit.html')).elements, 'id', 'bentar-credit')
    require(' '.join(credit.text.split()) == CREDIT, 'Canonical credit text changed')
    check_credit_css()
    require(sha256((SKILL / FONT).read_bytes()).hexdigest() ==
            '0640890476fc1198ab4de571fb658de443c4d85b66466ec09534a8737ab1ce9d',
            'Missing or modified Space Grotesk WOFF2')
    require((SKILL / 'assets/fonts/OFL-Space-Grotesk.txt').is_file(), 'Missing font license')

    for stem, fill in {'monogram-primary': '#C8F560', 'monogram-inverted': '#111418',
                       'monogram-monochrome': '#F3F0E7', 'wordmark': '#C8F560'}.items():
        width = 458 if stem == 'wordmark' else 112
        svg = SKILL / f'assets/brand/{stem}.svg'
        png = svg.with_suffix('.png')
        source, raster = text(svg).encode(), png.read_bytes()
        for file, contents in [(svg, source), (png, raster)]:
            require(sha256(contents).hexdigest() == branding['logoSha256'].get(file.name),
                    f'Canonical logo changed: {file.name}')
        logo = ET.fromstring(source)
        paths = logo.findall(f'{SVG}path')
        require(logo.tag == f'{SVG}svg' and logo.get('viewBox') == f'0 0 {width} 112' and
                bool(paths) and all(e.tag in (f'{SVG}title', f'{SVG}path') for e in logo) and
                all(p.get('fill') == fill and p.get('d') for p in paths),
                f'Invalid outlined SVG: {svg.name}')
        require(raster.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR') and
                raster[16:26] == struct.pack('>IIBB', 4 * width, 448, 8, 6),
                f'Expected a 4× RGBA PNG: {png.name}')


def check_composition(index: Path) -> None:
    """Check the root mount, canonical local includes, text, and static clip lifetime."""
    project = index.parent
    page = Markup(text(index))
    root = only(page.elements, 'id', 'root')
    credit = only(page.elements, 'id', 'bentar-credit')
    require(any(child is credit for child in root.children), 'Credit must be a direct root child')
    require(any(node.tag == 'body' and any(child is root for child in node.children)
                for node in page.elements), 'Root composition must be a direct child of <body>')
    require(bool(root.attrs.get('data-composition-id')) and
            not {'hidden', 'data-hidden', 'data-composition-src'}.intersection(root.attrs),
            'Expected a visible HyperFrames root')
    duration = number(root.attrs.get('data-duration'))
    require(duration > 0 and number(root.attrs.get('data-start', '0')) == 0,
            'Root must start at 0 with a positive data-duration')
    require(number(credit.attrs.get('data-start')) == 0 and
            number(credit.attrs.get('data-duration')) == duration,
            'Credit must start at 0 and match the root data-duration exactly')
    require(re.fullmatch(r'[0-9]+', credit.attrs.get('data-track-index') or '') is not None,
            'Credit needs a numeric graphics track index')

    fragment = text(SKILL / 'components/credit.html')
    canonical = only(Markup(fragment).elements, 'id', 'bentar-credit')
    for key in ('data-duration', 'data-track-index'):
        canonical.attrs[key] = credit.attrs[key]
    require(credit.structure() == canonical.structure() and ' '.join(credit.text.split()) == CREDIT,
            'Copy the unmodified credit fragment apart from its duration and track placeholders')

    width = number(root.attrs.get('data-width'))
    height = number(root.attrs.get('data-height'))
    require(width > 0 and height > 0, 'Root canvas must have positive dimensions')
    offsets = declarations(root.attrs.get('style') or '')
    for axis, default, size in [('top', '160px', height), ('right', '160px', width)]:
        offset = offsets.get(f'--bentar-safe-{axis}')
        if (width, height) == (1080, 1920):
            require(offset in (None, default), f'Portrait credit requires {axis}: {default}')
        else:
            require(bool(offset and re.fullmatch(r'[0-9]+px', offset)) and
                    0 < number(offset[:-2]) < size, f'Set a valid --bentar-safe-{axis} on the root')

    head = next((node for node in page.elements if node.tag == 'head'), None)
    for file in STYLES:
        require(head is not None and any(
            isinstance(link, Element) and link.tag == 'link' and
            link.attrs.get('rel') == 'stylesheet' and
            link.attrs.get('href') in (file, f'./{file}') and
            not {'disabled', 'media', 'title'}.intersection(link.attrs) for link in head.children
        ), f'Include {file} as an unconditional stylesheet in index.html <head>')
        require(text(project / file) == text(SKILL / file), f'Use the canonical copy of {file}')
    require((project / FONT).read_bytes() == (SKILL / FONT).read_bytes(),
            f'Use the canonical local credit font: {FONT}')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('composition', nargs='?', type=Path, help='Episode project folder or index.html')
    args = parser.parse_args()
    try:
        check_library()
        print('PASS: canonical identity, tokens, four logo pairs, credit text and local font')
        if args.composition is not None:
            index = args.composition / 'index.html' if args.composition.is_dir() else args.composition
            check_composition(index)
            print(f'PASS: {index} has the canonical root credit for its full declared duration')
            print('REVIEW REQUIRED: inspect the final render for visibility, placement and occlusion.')
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
