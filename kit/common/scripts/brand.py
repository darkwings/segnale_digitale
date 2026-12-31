"""Shared pieces: the page's brand (brand.json), the browser that takes the pictures, small text helpers."""
import html, json, os, re, shutil
from contextlib import contextmanager
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FONTS = KIT / "assets" / "fonts"

# Words that the engine itself writes on slides and in the publishing notes.
LABELS = {
    "it": {"swipe": "Scorri →", "why": "Perché ti riguarda", "new_post": "Nuovo post", "poll": "Sondaggio",
           "vote": "Vota qui sopra. La notizia completa è nel post di oggi su {handle}", "read": "Leggi il post"},
    "en": {"swipe": "Swipe →", "why": "Why it matters to you", "new_post": "New post", "poll": "Poll",
           "vote": "Vote above. The full story is in today's post on {handle}", "read": "Read the post"},
}
DEFAULTS = {"lang": "it", "voice": "en-US-AvaMultilingualNeural", "voice_rate": "+8%", "mark": "",
            "voicestudio_voice": "", "voicestudio_model": "tts-1", "say": {},   # tts-1: the engine chosen in the app
            "colors": {"accent": "#3DDC97", "ink": "#0B0B0C", "panel": "#16181D", "paper": "#F5F2EC"}}


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise SystemExit(f"brand.json: '{hex_colour}' is not a #RRGGBB colour")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(a, b):
    """WCAG contrast ratio between two #RRGGBB colours."""
    def lum(c):
        v = [x / 255 / 12.92 if x / 255 <= 0.03928 else ((x / 255 + 0.055) / 1.055) ** 2.4 for x in rgb(c)]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def load_brand(start):
    """The nearest brand.json, going up from the post folder. Relative paths in it start from its own folder."""
    start = Path(start).resolve()
    for d in [start, *start.parents]:
        f = d / "brand.json"
        if f.exists():
            b = json.loads(f.read_text(encoding="utf-8"))
            break
    else:
        raise SystemExit("brand.json not found: copy brand.example.json to brand.json in your project folder and fill it in")
    b = {**DEFAULTS, **b, "colors": {**DEFAULTS["colors"], **b.get("colors", {})}}
    if b["lang"] not in LABELS:
        raise SystemExit(f"brand.json: lang must be one of {', '.join(LABELS)}")
    if b["mark"]:
        b["mark"] = str((f.parent / b["mark"]).resolve())
        if not Path(b["mark"]).exists():
            raise SystemExit(f"brand.json: logo not found: {b['mark']}")
    for c in b["colors"].values():
        rgb(c)
    b["labels"] = {k: v.format(handle=b["handle"]) for k, v in LABELS[b["lang"]].items()}
    if contrast(b["colors"]["accent"], b["colors"]["ink"]) < 4.5:
        print("WARNING: the accent colour is hard to read on the background (contrast under 4.5:1). Pick a lighter one.")
    return b


def mark_html(brand, cls="mark"):
    """The logo from brand.json or, without one, the first letter of the name on the accent colour."""
    if brand["mark"]:
        return f'<div class="{cls} logo-mark"><img src="{Path(brand["mark"]).as_uri()}" alt=""></div>'
    return f'<div class="{cls} logo-mark letter"><svg viewBox="0 0 100 100"><text x="50" y="78" text-anchor="middle">{html.escape(brand["name"][:1].upper())}</text></svg></div>'


def base_css(brand):
    fonts = re.sub(r"url\(([^)]+)\)", lambda m: f"url({(FONTS / m.group(1)).as_uri()})",
                   (FONTS / "fonts.css").read_text(encoding="utf-8"))
    c = brand["colors"]
    return fonts + f""":root{{--ink:{c['ink']};--panel:{c['panel']};--accent:{c['accent']};--paper:{c['paper']};--ink-rgb:{','.join(map(str, rgb(c['ink'])))};
--line:rgba(255,255,255,.18);--white:#fff;--muted:#A3A6AE;--m:72px;--fd:"Barlow Condensed","Arial Narrow",sans-serif;--fb:Inter,system-ui,sans-serif}}
*{{box-sizing:border-box}}html,body{{margin:0;background:transparent}}
.acc{{color:var(--accent)}}.logo-mark{{width:64px;height:64px;overflow:hidden}}.logo-mark img,.logo-mark svg{{display:block;width:100%;height:100%;object-fit:contain}}
.logo-mark.letter{{background:var(--accent);border-radius:20%}}.logo-mark text{{font:800 84px "Barlow Condensed";fill:var(--ink)}}
"""


def rich(text):
    """[words] = accent colour, **words** = bold."""
    t = html.escape(text or "", quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\[(.+?)\]", r'<span class="acc">\1</span>', t).replace("\n", "<br>")


def plain(text):
    return re.sub(r"[\[\]*]", "", text or "")


def count_words(*texts):
    return sum(len(plain(t).split()) for t in texts)


def chrome():
    """An installed Chrome or Chromium, or None: Playwright then uses the browser it downloaded itself."""
    found = [os.environ.get("CHROME"), *map(shutil.which, ("google-chrome", "chromium", "chromium-browser")),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    return next((p for p in found if p and Path(p).exists()), None)


# Shrinks every [data-shrink] text until its [data-fit] box holds it; flags the page if it still does not fit.
FIT = r"""async () => {
  await document.fonts.ready;
  const over = box => { const r = box.getBoundingClientRect(); let top = 1e9, bot = -1e9;
    for (const c of box.children) { const q = c.getBoundingClientRect(); if (q.height) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } }
    return bot - top > r.height + 1; };
  let ok = true;
  for (const el of document.querySelectorAll('[data-shrink]')) {
    const box = el.closest('[data-fit]'); let fs = parseFloat(getComputedStyle(el).fontSize);
    const wide = () => el.scrollWidth > el.clientWidth + 1;
    while ((over(box) || wide()) && fs > +el.dataset.shrink) { fs -= 2; el.style.fontSize = fs + 'px'; }
    ok = ok && !over(box) && !wide();
  }
  return ok; }"""


@contextmanager
def camera(workdir):
    """shot(body, out, width, height, css) takes one picture and returns False when the text does not fit."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome(), args=["--allow-file-access-from-files"])
        page = browser.new_page()

        def shot(body, out, width, height, css, transparent=False):
            f = Path(workdir) / "page.html"
            f.write_text(f'<!doctype html><meta charset="utf-8"><style>{css}</style><body>{body}', encoding="utf-8")
            page.set_viewport_size({"width": width, "height": height})
            page.goto(f.as_uri())
            fits = page.evaluate(FIT)
            page.screenshot(path=str(out), omit_background=transparent)
            return fits

        yield shot
        browser.close()
