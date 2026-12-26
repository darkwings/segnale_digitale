# Segnale: guida alle pagine faceless

Il sito che spiega, in italiano e in inglese, come creare una pagina Instagram senza mostrare il volto. Contiene la guida in 8 passi e il kit da scaricare: una skill per Claude e il motore per caroselli, storie e reel.

## Provarlo

Serve Node.js 22.23.4 o successivo.

    npm install
    npm run dev       # http://localhost:4321
    npm run build     # controlla i tipi e crea il sito in dist/

## Dove sta cosa

| Cartella | Contenuto |
| --- | --- |
| `src/content/guide/it`, `en` | I testi degli 8 passi, un file Markdown per passo. `step` collega le due lingue. |
| `src/views` | Le pagine: inizio, passo, kit, crediti. Ogni file contiene i testi in tutte e due le lingue. |
| `src/styles/global.css` | Colori e caratteri, gli stessi delle slide. |
| `kit/common` | Il motore, uguale per tutti. |
| `kit/it`, `kit/en` | Skill, istruzioni ed esempi nelle due lingue. |
| `examples` | I contenuti con cui sono fatte le immagini del sito. |
| `public/media` | Immagini e video del sito. |

I due file zip del kit nascono da `kit/` a ogni build: non vanno modificati a mano.

Per rifare le immagini di esempio dopo una modifica al motore:

    python3 -m pip install -r kit/common/requirements.txt
    python3 scripts/media.py          # aggiungi --reel per rifare anche i video

## Pubblicarlo

`dist/` è un sito statico: va bene qualsiasi hosting (Netlify, Cloudflare Pages, S3 con CloudFront, GitHub Pages). Comando di build `npm run build`, cartella da pubblicare `dist`.

Imposta queste variabili durante la build:

- `SITE_URL`: l'indirizzo pubblico, per esempio `https://www.esempio.it`. Serve per le anteprime quando si condivide un link e per collegare le due lingue nei motori di ricerca.
- `BASE_PATH`: solo se il sito sta in una sottocartella, per esempio `/segnale_digitale` su GitHub Pages.

## Diritti

La cartella `kit/` ha licenza MIT (`kit/common/LICENSE`, inclusa negli zip). Autori e licenze delle foto sono nella pagina Crediti. Le copertine di Segnale contengono foto di terzi e non fanno parte del kit.
