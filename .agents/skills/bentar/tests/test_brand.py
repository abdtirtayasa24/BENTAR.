from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'scripts'))
import check_brand
from check_brand import BrandError, check_composition, check_library


class BrandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.index = self.project / 'index.html'
        for file in ('assets/tokens.css', 'assets/fonts/space-grotesk-latin.woff2',
                     'components/credit.css'):
            destination = self.project / file
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SKILL / file, destination)
        credit = (SKILL / 'components/credit.html').read_text(encoding='utf-8')
        self.credit = credit.replace('__ROOT_DURATION__', '12.500').replace('__GRAPHICS_TRACK__', '3')

    def write_project(self, credit=None, head=None, root=None):
        if head is None:
            head = ('<link rel="stylesheet" href="assets/tokens.css">'
                    '<link rel="stylesheet" href="components/credit.css">')
        if root is None:
            root = ('data-start="0" data-duration="12.5" '
                    'data-width="1080" data-height="1920"')
        if credit is None:
            credit = self.credit
        self.index.write_text(
            f'<!doctype html><html><head>{head}</head><body>'
            f'<main id="root" data-composition-id="main" {root}>'
            f'<div id="intro" data-start="0" data-duration="3"></div>{credit}'
            '</main></body></html>', encoding='utf-8')

    def test_canonical_library(self):
        check_library()

    def test_rejects_tampered_canonical_logo_or_placement(self):
        library = self.project / 'skill'
        shutil.copytree(SKILL / 'assets', library / 'assets')
        shutil.copytree(SKILL / 'components', library / 'components')
        shutil.copyfile(SKILL / 'tokens.json', library / 'tokens.json')
        with patch.object(check_brand, 'SKILL', library):
            logo = library / 'assets/brand/monogram-primary.png'
            original = logo.read_bytes()
            logo.write_bytes(original[:-1])
            with self.assertRaisesRegex(BrandError, 'Canonical logo changed'):
                check_library()
            logo.write_bytes(original)
            css = library / 'components/credit.css'
            original_css = css.read_text()
            for old, new in [('left: 50%;', 'right: 160px;'),
                             ('transform: translateX(-50%);', 'transform: none;'),
                             ('top: var(--bentar-credit-top);', 'top: var(--bentar-safe-top);'),
                             ('left: 50%;', 'left: 50%; right: 0;'),
                             ('left: 50%;', 'left: 50%; bottom: 0;')]:
                with self.subTest(placement=new):
                    css.write_text(original_css.replace(old, new))
                    with self.assertRaisesRegex(BrandError, 'Credit CSS'):
                        check_library()

    def test_portrait_credit_spans_the_complete_composition(self):
        self.write_project(credit=self.credit.replace('\n  ', '\n        '))
        check_composition(self.index)

    def test_rejects_missing_nested_duplicated_or_hidden_credit(self):
        for bad_credit in ('', f'<section>{self.credit}</section>', self.credit * 2,
                           self.credit.replace('class="clip"', 'class="clip" data-hidden="true"')):
            with self.subTest(credit=bad_credit):
                self.write_project(credit=bad_credit)
                with self.assertRaises(BrandError):
                    check_composition(self.index)

    def test_rejects_shortened_delayed_or_changed_credit(self):
        for old, new in [('12.500', '12.49'), ('12.500', '12.51'), ('12.500', 'NaN'), ('12.500', '1_2.500'),
                         ('data-start="0"', 'data-start="0.01"'),
                         ('abdtirtayasa24', 'abdtirtayasa25')]:
            with self.subTest(change=new):
                self.write_project(credit=self.credit.replace(old, new))
                with self.assertRaises(BrandError):
                    check_composition(self.index)

    def test_rejects_missing_or_modified_styles(self):
        self.write_project(head='<link rel="stylesheet" href="assets/tokens.css">')
        with self.assertRaises(BrandError):
            check_composition(self.index)
        self.write_project()
        (self.project / 'components/credit.css').write_text('#bentar-credit {opacity:0}')
        with self.assertRaises(BrandError):
            check_composition(self.index)

    def test_rejects_portrait_offset_override(self):
        root = 'data-start="0" data-duration="12.5" data-width="1080" data-height="1920"'
        for top in ('0px', '160px'):
            with self.subTest(top=top):
                self.write_project(root=f'{root} style="--bentar-credit-top: {top}"')
                with self.assertRaisesRegex(BrandError, 'Portrait credit requires top: 48px'):
                    check_composition(self.index)
        self.write_project(root=f'{root} style="--bentar-credit-top: 48px; --bentar-safe-top: 160px"')
        check_composition(self.index)

    def test_other_formats_require_explicit_credit_top_offset(self):
        root = 'data-start="0" data-duration="12.5" data-width="1920" data-height="1080"'
        for style in ('--bentar-safe-top: 72px', '--bentar-credit-top: 0px', '--bentar-credit-top: 1080px'):
            with self.subTest(style=style):
                self.write_project(root=f'{root} style="{style}"')
                with self.assertRaisesRegex(BrandError, '--bentar-credit-top'):
                    check_composition(self.index)
        self.write_project(root=f'{root} style="--bentar-credit-top: 32px"')
        check_composition(self.index)


if __name__ == '__main__':
    unittest.main()
