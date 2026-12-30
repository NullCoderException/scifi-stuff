"""Put the cover and the four chapters together as one website.

    python3 tools/site.py _site

The cover is the front page and each chapter gets a folder. In the source, the
chapters link to each other's published pages on claude.ai; here those links
are pointed at the folders instead. It needs nothing but Python.
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# folder in the site: (folder in the repo, id of its page on claude.ai)
PAGES = {
    '': ('storybook', 'TP2enbUzjdn4scqhma2eSq'),
    'one-slow-thought': ('.', '8KyeFq4i5KtpNejBC5AC4Q'),
    'funeral-of-a-ship': ('chapters/funeral', 'S7yrcD2rW9oaYVj2TXGQmC'),
    'forty-thousand-years-of-mail': ('mail', 'M1kpVRGgDPWW7ZBxr1K4eP'),
    'the-last-baseline': ('baseline', '1j4qfJiPGFyRAeWt97ocSJ'),
}
PARTS = ['index.html', 'style.css', 'book.css', 'paper.json', 'src', 'assets', 'vendor']
LINK = re.compile(r'https://claude\.ai/artifact/(\w+)')

out = Path(sys.argv[1] if len(sys.argv) > 1 else '_site').resolve()
if out.exists() and any(out.iterdir()) and not (out / '.nojekyll').exists():
    sys.exit(f'{out} has other files in it')
shutil.rmtree(out, ignore_errors=True)

folder = {page: name for name, (_, page) in PAGES.items()}
for name, (source, _) in PAGES.items():
    here = out / name
    here.mkdir(parents=True, exist_ok=True)
    for part in PARTS:
        p = ROOT / source / part
        if p.is_dir(): shutil.copytree(p, here / part)   # follows the links to vendor/
        elif p.exists(): shutil.copy(p, here / part)
    up = '../' if name else './'
    def local(m):
        if m[1] not in folder: sys.exit(f'{source} links to {m[0]}, which is not a page in tools/site.py')
        return up + (folder[m[1]] + '/' if folder[m[1]] else '')
    for f in [here / 'index.html', *(here / 'src').rglob('*')]:
        if f.suffix in ('.html', '.js', '.json'):
            text = f.read_text('utf-8'); new = LINK.sub(local, text)
            if new != text: f.write_text(new, 'utf-8')

(out / '.nojekyll').touch()
size = sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
if size > 1e9: sys.exit(f'{size / 1e6:.0f} MB is over the 1 GB that GitHub Pages allows')
print(f'{len(PAGES)} pages, {size / 1e6:.0f} MB, in {out}')
