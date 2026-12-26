# Faceless page kit

A skill for Claude and the engine that turns a text file into Instagram carousels, stories and Reels.

## Install

Copy the whole `faceless-page` folder into `.claude/skills/` inside your project folder. To have it in every project on that computer, use `~/.claude/skills/`. Then, from the project folder:

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r .claude/skills/faceless-page/requirements.txt

On Windows the second command is `.venv\Scripts\activate`. Run it again whenever you reopen the terminal.

You need Python 3.10 or later and Google Chrome (or `python3 -m playwright install chromium`). Reels also need Node.js and ffmpeg.

Open Claude Code in that folder and type: *"Set up my faceless page"*.

## Without Claude

    cp .claude/skills/faceless-page/brand.example.json brand.json
    mkdir -p posts && cp -r .claude/skills/faceless-page/example/carousel posts/test
    python3 .claude/skills/faceless-page/scripts/render.py posts/test/carousel.json

The fields of `carousel.json` and `reel.json` are explained in `SKILL.md`.

## Keys (optional)

`PEXELS_API_KEY` for Pexels, `WIKIMEDIA_TOKEN` for higher limits on Commons, `KIT_CONTACT` with your page's address. They are environment variables: do not write them in files.

## Licence

The kit is released under the MIT licence (`LICENSE` file): you can use it, change it and earn from it, as long as you keep the copyright notice. Third-party parts have their own licence:

- **Barlow Condensed** and **Inter**: SIL Open Font License, texts in `assets/fonts/`.
- **Remotion** (video engine, downloaded on the first Reel): free for individuals and companies of up to 3 people, paid beyond that. https://www.remotion.dev/docs/license
- **edge-tts** (voice): an unofficial project that uses the Microsoft Edge voices. Microsoft does not document commercial rights: if your page is a business, consider a licensed voice service or your own voice.
