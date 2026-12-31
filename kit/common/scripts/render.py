#!/usr/bin/env python3
"""Carousel engine: carousel.json -> 1080x1350 slides, two 1080x1920 stories, caption.txt, preview.png.

  python3 render.py posts/2026-01-31-topic/carousel.json [output folder]

The output folder is "slides" next to the JSON file unless you name another one.
In titles and texts: [words] = accent colour, **words** = bold.
"""
import html, json, sys, tempfile
from pathlib import Path

from brand import base_css, camera, count_words, load_brand, mark_html, plain, rich

W, H, STORY_H = 1080, 1350, 1920
MAX_COVER, MAX_SLIDE = 12, 30
TYPES = ("cover", "text", "number", "list", "visual", "why", "end")

CSS = r"""
.s,.st{position:relative;width:1080px;background:var(--ink);color:#fff;overflow:hidden;font-family:var(--fb)}
.s{height:1350px}.st{height:1920px}.s.alt{background:var(--panel)}
h1,h2,.big{font-family:var(--fd);font-weight:800;text-transform:uppercase;margin:0;overflow-wrap:break-word}
.mark{position:absolute;top:var(--m);left:var(--m);z-index:5}
.num{position:absolute;top:88px;right:var(--m);font:500 26px/1 var(--fb);color:var(--muted)}
.prog{position:absolute;left:var(--m);right:var(--m);bottom:56px;height:6px;background:var(--line);border-radius:9px}
.prog i{display:block;height:100%;background:var(--accent);border-radius:9px}
.src{position:absolute;left:var(--m);right:var(--m);bottom:84px;font:500 22px/1.3 var(--fb);color:var(--muted)}
.box{position:absolute;left:var(--m);right:var(--m);top:190px;bottom:150px;display:flex;flex-direction:column;justify-content:center}
.vbox{position:absolute;left:var(--m);right:var(--m);top:170px;height:250px;display:flex;flex-direction:column;justify-content:flex-end}
.vbox .vb{font:500 36px/1.3 var(--fb);margin:18px 0 0}
.fig{position:absolute;left:var(--m);right:var(--m);top:450px;bottom:140px;display:flex;align-items:center;justify-content:center}
.fig img{max-width:100%;max-height:100%;border-radius:22px;box-shadow:0 24px 70px rgba(0,0,0,.55)}
.kick{font:700 34px/1.1 var(--fd);letter-spacing:2px;text-transform:uppercase;color:var(--accent);margin:0 0 18px}
h2{font-size:96px;line-height:.98}
.body{font:500 46px/1.32 var(--fb);margin:40px 0 0}b{font-weight:700}
.big{font-size:220px;line-height:.88;color:var(--accent)}
.under{font:500 44px/1.3 var(--fb);margin:28px 0 0}
.card{background:var(--paper);color:#111216;border-radius:24px;padding:36px 36px 24px;margin-top:44px}
.bar{display:flex;align-items:center;gap:20px;margin:0 0 14px}
.bar .l{width:260px;font:700 34px/1.05 var(--fd);text-transform:uppercase}
.bar .t{flex:1;display:flex;align-items:center;gap:14px}
.bar i{display:block;height:44px;background:#B9B4A8;border-radius:6px}.bar.hi i{background:#111216}
.bar .v{font:700 34px/1 var(--fd)}
.list{margin:36px 0 0;padding:0;list-style:none}
.list li{font:500 46px/1.3 var(--fb);padding:0 0 34px 72px;position:relative}
.list li::before{content:attr(data-n);position:absolute;left:0;top:-4px;font:800 52px/1.2 var(--fd);color:var(--accent)}
.ph{position:absolute;left:0;top:0;width:1080px;height:960px;object-fit:cover}
.nophoto{background:linear-gradient(180deg,#3a3f4b,var(--panel))}
.fade{position:absolute;left:0;right:0;top:560px;height:420px;background:linear-gradient(180deg,rgba(var(--ink-rgb),0),rgba(var(--ink-rgb),.75) 55%,var(--ink) 92%)}
.topfade{position:absolute;left:0;right:0;top:0;height:220px;background:linear-gradient(180deg,rgba(var(--ink-rgb),.55),rgba(var(--ink-rgb),0))}
.company{position:absolute;right:96px;top:470px;width:170px;height:170px;border-radius:50%;background:#fff;box-shadow:0 0 0 8px var(--ink);display:flex;align-items:center;justify-content:center;overflow:hidden;z-index:4}
.company img{width:72%;height:72%;object-fit:contain}
.ctitle{position:absolute;left:var(--m);right:var(--m);bottom:140px;top:520px;display:flex;flex-direction:column;justify-content:flex-end}
.ctitle h1{font-size:120px;line-height:.94}
.credit{position:absolute;left:var(--m);right:260px;bottom:60px;font:500 22px/1.3 var(--fb);color:var(--muted)}
.swipe{position:absolute;right:var(--m);bottom:60px;font:700 28px/1 var(--fd);letter-spacing:2px;text-transform:uppercase}
.end{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 var(--m)}
.end .endmark{width:180px;height:180px;margin-bottom:56px}.end h2{font-size:108px;line-height:.95}
.end p{font:500 40px/1.3 var(--fb);color:var(--muted);margin:36px 0 0}
.st .ph{height:1180px}.st .fade{top:640px;height:560px}.st .mark{top:230px}.st .company{top:560px}
.badge{position:absolute;top:232px;left:172px;background:var(--accent);color:var(--ink);font:800 40px/1 var(--fd);letter-spacing:2px;padding:12px 26px;border-radius:99px;text-transform:uppercase;z-index:5}
.sttitle,.qbox{position:absolute;left:var(--m);right:var(--m);display:flex;flex-direction:column;justify-content:flex-end}
.sttitle{top:760px;height:440px}.sttitle h1{font-size:112px;line-height:.94}
.st .credit{top:1240px;bottom:auto;right:var(--m);font-size:24px}
.st.poll .ph{height:900px;opacity:.38}.st.poll .fade{top:300px;height:600px}
.qbox{top:400px;height:520px}.qbox h1{font-size:132px;line-height:.94}
.hint{position:absolute;left:var(--m);right:var(--m);top:1560px;font:500 30px/1.3 var(--fb);color:var(--muted)}
"""


def photo(cover, base):
    if not cover.get("image"):
        return '<div class="ph nophoto"></div>'
    return f'<img class="ph" src="{(base / cover["image"]).resolve().as_uri()}" style="object-position:{html.escape(cover.get("image_position", "center 25%"))}" alt="">'


def company(cover, base):
    return f'<div class="company"><img src="{(base / cover["logo"]).resolve().as_uri()}" alt=""></div>' if cover.get("logo") else ""


def slide_html(sl, i, n, data, base, brand):
    lab, kind = brand["labels"], sl["type"]
    mark = mark_html(brand)
    prog = f'<div class="prog"><i style="width:{round(100 * i / n)}%"></i></div>'
    frame = f'{mark}<span class="num">{i}/{n}</span>'
    src = f'<div class="src">{html.escape(sl["source"])}</div>' if sl.get("source") else ""
    kicker = sl.get("kicker") or (lab["why"] if kind == "why" else "")
    kick = f'<p class="kick">{html.escape(kicker)}</p>' if kicker else ""
    if kind == "cover":
        k = " · ".join(filter(None, [data.get("pillar"), sl.get("kicker")]))
        return f'''<div class="s">{photo(sl, base)}<div class="topfade"></div><div class="fade"></div>{company(sl, base)}{mark}
<div class="ctitle" data-fit><p class="kick">{html.escape(k)}</p><h1 data-shrink="84">{rich(sl["title"])}</h1></div>
<div class="credit">{html.escape(sl.get("credit", ""))}</div><div class="swipe">{lab["swipe"]}</div></div>'''
    if kind == "end":
        return f'''<div class="s end">{mark_html(brand, "endmark")}
<h2>{rich(sl.get("title", brand["tagline"]))}</h2><p>{html.escape(sl.get("body", brand["end_cta"]))}</p>{prog}</div>'''
    if kind == "visual":
        # tutorial slide: short title + an image that shows the step (screenshot, folder, file, terminal)
        img = (base / sl["image"]).resolve().as_uri()
        vb = f'<p class="vb">{rich(sl["body"])}</p>' if sl.get("body") else ""
        return f'''<div class="s">{frame}<div class="vbox" data-fit>{kick}<h2 data-shrink="58">{rich(sl["title"])}</h2>{vb}</div>
<div class="fig"><img src="{img}" alt=""></div>{src}{prog}</div>'''
    if kind == "number":
        bars, card = sl.get("bars") or [], ""
        if bars:
            top = max(b["value"] for b in bars) or 1
            card = '<div class="card">' + "".join(
                f'<div class="bar{" hi" if b.get("hi") else ""}"><span class="l">{html.escape(b["label"])}</span><span class="t">'
                f'<i style="width:{max(8, round(400 * b["value"] / top))}px"></i><span class="v">{html.escape(b.get("display", str(b["value"])))}</span></span></div>'
                for b in bars) + "</div>"
        inner = f'<div class="big" data-shrink="120">{rich(sl["number"])}</div><p class="under">{rich(sl.get("body"))}</p>{card}'
    elif kind == "list":
        items = "".join(f'<li data-n="{j}">{rich(t)}</li>' for j, t in enumerate(sl["items"], 1))
        inner = f'<h2 data-shrink="64">{rich(sl["title"])}</h2><ul class="list">{items}</ul>'
    else:
        inner = f'<h2 data-shrink="64">{rich(sl["title"])}</h2><p class="body">{rich(sl.get("body"))}</p>'
    return f'<div class="s{" alt" if kind == "number" else ""}">{frame}<div class="box" data-fit>{kick}{inner}</div>{src}{prog}</div>'


def story_news(st, cover, base, brand):
    """The news. The band from y 1320 to 1650 stays free for the Link sticker."""
    return f'''<div class="st">{photo(cover, base)}<div class="topfade"></div><div class="fade"></div>{company(cover, base)}{mark_html(brand)}
<div class="badge">{html.escape(st.get("badge", brand["labels"]["new_post"]))}</div>
<div class="sttitle" data-fit><h1 data-shrink="80">{rich(st.get("title") or cover["title"])}</h1></div>
<div class="credit">{html.escape(cover.get("credit", ""))}</div></div>'''


def story_poll(st, cover, base, brand):
    """The question. The band from y 1000 to 1500 stays free for the Poll sticker."""
    return f'''<div class="st poll">{photo(cover, base)}<div class="fade"></div>{mark_html(brand)}
<div class="badge">{html.escape(brand["labels"]["poll"])}</div>
<div class="qbox" data-fit><h1 data-shrink="80">{rich(st["question"])}</h1></div>
<div class="hint">{html.escape(brand["labels"]["vote"])}</div></div>'''


def story_notes(st, brand):
    q, opts, link = plain(st["question"]), " / ".join(st.get("poll", [])), st.get("link_text", brand["labels"]["read"])
    if brand["lang"] == "it":
        return f"""STORIE (due, in quest'ordine)

Prima pubblica il carosello e copia il link del post.

1. story-1.png, la notizia
   Sticker Link con il link del post, testo: {link}
   Mettilo nella fascia scura sotto il titolo.

2. story-2.png, il sondaggio
   Sticker Sondaggio: {q} ({opts})
   Mettilo al centro, sotto la domanda.
"""
    return f"""STORIES (two, in this order)

Publish the carousel first and copy the post link.

1. story-1.png, the news
   Link sticker with the post link, text: {link}
   Place it in the dark band under the title.

2. story-2.png, the poll
   Poll sticker: {q} ({opts})
   Place it in the centre, under the question.
"""


def check(data, base):
    """(errors, warnings): errors stop the render, warnings ask for a fix."""
    err, warn = [], []
    slides = data.get("slides") or []
    if not slides or slides[0].get("type") != "cover":
        err.append("the first slide must be a cover")
    if len(slides) > 20:
        err.append(f"{len(slides)} slides: Instagram accepts 20 at most")
    for i, sl in enumerate(slides, 1):
        kind = sl.get("type")
        if kind not in TYPES:
            err.append(f"slide {i}: unknown type '{kind}' (use {', '.join(TYPES)})")
            continue
        need = {"cover": ["title"], "text": ["title"], "why": ["title"], "number": ["number"], "list": ["title", "items"], "visual": ["title", "image"]}.get(kind, [])
        err += [f"slide {i}: '{k}' is missing" for k in need if not sl.get(k)]
        err += [f"slide {i}: file not found: {sl[k]}" for k in ("image", "logo") if sl.get(k) and not (base / sl[k]).exists()]
        n = count_words(sl.get("title"), sl.get("body"), *sl.get("items", []))
        if kind == "cover":
            if n > MAX_COVER:
                warn.append(f"slide {i}: cover title has {n} words (max {MAX_COVER})")
            if not sl.get("image"):
                warn.append(f"slide {i}: cover without a photo")
            elif not sl.get("credit"):
                warn.append(f"slide {i}: photo without a credit")
        elif kind != "end" and n > MAX_SLIDE:
            warn.append(f"slide {i}: {n} words (max {MAX_SLIDE})")
    if not data.get("caption"):
        warn.append("no caption")
    return err, warn


def preview(files, out):
    from PIL import Image
    cols, w, h, gap = 4, 432, 540, 12
    rows = -(-len(files) // cols)
    sheet = Image.new("RGB", (cols * (w + gap) - gap, rows * (h + gap) - gap), (40, 40, 44))
    for k, f in enumerate(files):
        with Image.open(f) as im:
            sheet.paste(im.convert("RGB").resize((w, h)), ((k % cols) * (w + gap), (k // cols) * (h + gap)))
    sheet.save(out)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.parent / "slides"
    data, base, brand = json.loads(src.read_text(encoding="utf-8")), src.parent, load_brand(src.parent)
    errors, warnings = check(data, base)
    if errors:
        raise SystemExit("\n".join("ERROR: " + e for e in errors))
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("[0-9][0-9].png"):   # a shorter carousel must not keep slides of a longer one
        old.unlink()
    css, n, files = base_css(brand) + CSS, len(data["slides"]), []
    with tempfile.TemporaryDirectory() as tmp, camera(tmp) as shot:
        for i, sl in enumerate(data["slides"], 1):
            files.append(out / f"{i:02d}.png")
            if not shot(slide_html(sl, i, n, data, base, brand), files[-1], W, H, css):
                warnings.append(f"slide {i}: the text does not fit even when smaller, shorten it")
        st = data.get("story")
        if st:
            cover = data["slides"][0]
            pages = {"story-1.png": story_news(st, cover, base, brand)}
            if st.get("question"):
                pages["story-2.png"] = story_poll(st, cover, base, brand)
                (out / "story.txt").write_text(story_notes(st, brand), encoding="utf-8")
            for name, body in pages.items():
                if not shot(body, out / name, W, STORY_H, css):
                    warnings.append(f"{name}: the text does not fit, shorten it")
    preview(files, out / "preview.png")
    (out / "caption.txt").write_text(data.get("caption", ""), encoding="utf-8")
    print(f"{n} slides in {out}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
