"""Home page location card: weather now and the next tides for a chosen place."""
import hashlib
import json
from html import escape as E


def install(pages, root):
    # Authority UX 2026-12-14: keep / focused (<=5 sections); live weather & tides live on /tools/weather/, /tools/tides/, and /near-me/.
    return
