# Kit pagina faceless

Una skill per Claude e il motore che trasforma un file di testo in caroselli, storie e Reel per Instagram.

## Installazione

Copia l'intera cartella `pagina-faceless` in `.claude/skills/` nella cartella del tuo progetto. Per averla in tutti i progetti di quel computer usa `~/.claude/skills/`. Poi, dalla cartella del progetto:

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r .claude/skills/pagina-faceless/requirements.txt

Su Windows il secondo comando è `.venv\Scripts\activate`. Ripetilo ogni volta che riapri il terminale.

Servono Python 3.10 o successivo e Google Chrome (oppure `python3 -m playwright install chromium`). Per i Reel anche Node.js e ffmpeg.

Apri Claude Code in quella cartella e scrivi: *"Imposta la mia pagina faceless"*.

## Anche senza Claude

    cp .claude/skills/pagina-faceless/brand.example.json brand.json
    mkdir -p posts && cp -r .claude/skills/pagina-faceless/example/carousel posts/prova
    python3 .claude/skills/pagina-faceless/scripts/render.py posts/prova/carousel.json

I campi di `carousel.json` e `reel.json` sono spiegati in `SKILL.md`.

## Chiavi (facoltative)

`PEXELS_API_KEY` per Pexels, `WIKIMEDIA_TOKEN` per limiti più alti su Commons, `KIT_CONTACT` con l'indirizzo della tua pagina. Sono variabili d'ambiente: non scriverle nei file.

## Licenza

Il kit è distribuito con licenza MIT (file `LICENSE`): puoi usarlo, modificarlo e guadagnarci, tenendo la nota di copyright. Le parti di terzi hanno la propria licenza:

- **Barlow Condensed** e **Inter**: SIL Open Font License, testi in `assets/fonts/`.
- **Remotion** (motore video, scaricato al primo Reel): gratis per singoli e aziende fino a 3 persone, a pagamento oltre. https://www.remotion.dev/docs/license
- **edge-tts** (voce): progetto non ufficiale che usa le voci di Microsoft Edge. Microsoft non documenta i diritti d'uso commerciale: se la pagina è un'attività, valuta un servizio vocale con licenza o la tua voce.
