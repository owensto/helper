"""Shared responsive editorial figure helper for Castward interactive tools."""
from html import escape as E
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL_IMG_PATH = ROOT / 'src/tool-images.json'
_CACHE = None

TOOL_HERO_CSS = (
    '.tool-hero-figure{margin:1.1rem 0 1.4rem;border-radius:14px;overflow:hidden;'
    'border:1px solid #d7dccb;background:#fff}'
    '.tool-hero-figure img{display:block;width:100%;height:auto;max-height:320px;object-fit:cover}'
    '@media(max-width:760px){.tool-hero-figure img{max-height:210px}}'
    '@media print{.tool-hero-figure{display:none!important}}'
)


def _load():
    global _CACHE
    if _CACHE is None:
        _CACHE = json.loads(TOOL_IMG_PATH.read_text())['images'] if TOOL_IMG_PATH.exists() else {}
    return _CACHE


def tool_hero_figure(slug):
    pic = _load().get(slug)
    if not pic:
        return ''
    srcset = ', '.join(f'{E(u, quote=True)} {int(w)}w' for u, w in pic['srcset'])
    return (
        f'<figure class="tool-hero-figure"><img src="{E(pic["src"], quote=True)}" '
        f'srcset="{srcset}" sizes="(max-width:760px) calc(100vw - 32px), 920px" '
        f'width="{int(pic["width"])}" height="{int(pic["height"])}" '
        f'alt="{E(pic["alt"], quote=True)}" loading="lazy" decoding="async"></figure>'
    )
