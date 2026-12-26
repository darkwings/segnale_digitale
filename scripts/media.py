#!/usr/bin/env python3
"""Rebuilds the site's example images and videos (public/media) with the kit itself.

  python3 scripts/media.py          # slides and stories, under a minute
  python3 scripts/media.py --reel   # also the two example reels, a few minutes

Needs the kit's requirements (pip install -r kit/common/requirements.txt).
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KIT, EX, OUT = ROOT / "kit" / "common" / "scripts", ROOT / "examples", ROOT / "public" / "media"


def webp(src, out, width):
    im = Image.open(src).convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(out, quality=84, method=6)


def run(script, *args):
    subprocess.run([sys.executable, str(KIT / script), *map(str, args)], check=True)


def main():
    with tempfile.TemporaryDirectory() as t:
        work = Path(t)
        shutil.copytree(EX / "segnale", work, dirs_exist_ok=True)
        for lang in ("it", "en"):
            out = OUT / lang
            run("render.py", work / lang / "carousel" / "carousel.json")
            slides = work / lang / "carousel" / "slides"
            for f in sorted(slides.glob("0*.png")):
                webp(f, out / f"slide-{f.stem}.webp", 810)
            for n in (1, 2):
                webp(slides / f"story-{n}.png", out / f"story-{n}.webp", 540)
            # the same carousel.json under other brands: only brand.json (and the picture's colour) changes
            for name in ("green", "yellow"):
                b = work / name / lang
                shutil.copytree(EX / "brands" / name, b, dirs_exist_ok=True)
                brand = json.loads((b / "brand.json").read_text(encoding="utf-8"))
                (b / "brand.json").write_text(json.dumps({**brand, "lang": lang}), encoding="utf-8")
                data = json.loads((work / lang / "carousel" / "carousel.json").read_text(encoding="utf-8"))
                data = {**data, "slides": [{**data["slides"][0], "image": "cover.jpg"}]}
                (b / "carousel.json").write_text(json.dumps(data), encoding="utf-8")
                run("render.py", b / "carousel.json")
                webp(b / "slides" / "01.png", out / f"brand-{name}.webp", 540)
            if "--reel" in sys.argv:
                reel = work / lang / "reel"
                run("reel.py", reel)
                publish_reel(reel, out)


def publish_reel(reel, out):
    webp(reel / "reel-cover.png", out / "reel-cover.webp", 720)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(reel / "reel.mp4"), "-vf", "scale=720:-2", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "26", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out / "reel.mp4")], check=True)


if __name__ == "__main__":
    main()
