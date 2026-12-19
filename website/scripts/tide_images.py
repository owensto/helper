"""Shared responsive editorial figure helper for Castward coastal state tide hubs."""
from html import escape as E
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TIDE_IMG_PATH = ROOT / 'src/tide-images.json'
_CACHE = None

TIDE_HERO_STYLE = (
    '<style>'
    '.tide-state-figure{margin:0 0 1.4rem;border-radius:14px;overflow:hidden;'
    'border:1px solid #d7dccb;background:#fff}'
    '.tide-state-figure img{display:block;width:100%;height:auto;max-height:300px;object-fit:cover}'
    '@media(max-width:760px){.tide-state-figure img{max-height:200px}}'
    '@media print{.tide-state-figure{display:none!important}}'
    '</style>'
)


def _load():
    global _CACHE
    if _CACHE is None:
        _CACHE = json.loads(TIDE_IMG_PATH.read_text())['images'] if TIDE_IMG_PATH.exists() else {}
    return _CACHE


def tide_state_figure(state_slug):
    pic = _load().get(state_slug)
    if not pic:
        return ''
    srcset = ', '.join(f'{E(u, quote=True)} {int(w)}w' for u, w in pic['srcset'])
    return (
        TIDE_HERO_STYLE
        + f'<figure class="tide-state-figure"><img src="{E(pic["src"], quote=True)}" '
        f'srcset="{srcset}" sizes="(max-width:760px) calc(100vw - 32px), 1060px" '
        f'width="{int(pic["width"])}" height="{int(pic["height"])}" '
        f'alt="{E(pic["alt"], quote=True)}" loading="lazy" decoding="async"></figure>'
    )
