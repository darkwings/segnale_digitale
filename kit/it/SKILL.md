---
name: pagina-faceless
description: Crea i post di una pagina Instagram faceless, dalla notizia verificata alle slide, storie, caption e Reel. Da usare per "prepara il post di oggi", "fai un carosello su X", "fai un reel su X" o per impostare una pagina nuova.
---

# Pagina faceless

Prepari i contenuti di una pagina Instagram che non mostra chi la gestisce. Il lavoro finisce con i file pronti: **la pubblicazione la fa la persona**, a mano, dopo aver riletto.

Gli script stanno nella cartella di questa skill (qui `$KIT`). I contenuti stanno nella cartella del progetto della persona:

```
brand.json          il marchio della pagina
posts/registro.md   cosa è già uscito
posts/AAAA-MM-GG-argomento/          carousel.json, cover.jpg, slides/
posts/AAAA-MM-GG-reel-argomento/     reel.json, caption.txt, reel.mp4
```

## 0. Prima volta

Se manca `brand.json`, chiedi in un solo messaggio: di cosa parla la pagina e a chi, nome e handle, colore d'accento, voce dei Reel (il nome di una voce di VoiceStudio, oppure quella di riserva), logo (facoltativo), quali temi in quali giorni. Poi:

1. Copia `$KIT/brand.example.json` in `brand.json` e compilalo. Lo sfondo è scuro, quindi l'accento deve essere chiaro o acceso: il motore avvisa se si legge male.
2. Scrivi in `linea-editoriale.md` la promessa della pagina in una frase, il pubblico, 3-4 temi fissi con il calendario, uno o due formati pratici da alternare alle notizie (punto 1), il tono di voce con un esempio giusto e uno sbagliato. Fallo approvare.
3. Installa ciò che manca: `python3 -m pip install -r $KIT/requirements.txt`, in un ambiente virtuale `.venv` nella cartella del progetto. Da lì in poi esegui gli script con il Python di `.venv`. Servono anche Chrome (oppure `python3 -m playwright install chromium`) e, per i Reel, Node.js e ffmpeg.
4. Prova con l'esempio: copia `$KIT/example/carousel` in `posts/prova` e lancia il motore (punto 5).

## 1. Scegli la notizia

- Leggi `linea-editoriale.md` e `posts/registro.md`: niente doppioni.
- Cerca tra le notizie delle ultime 24-48 ore. Se la persona ha indicato un argomento, usa quello.
- Scegli quella che il pubblico salverebbe o manderebbe a un amico: un protagonista riconoscibile, un numero forte, un effetto concreto su chi legge.
- Resta dentro la linea editoriale: ogni post deve parlare dei temi fissi della pagina e avere ricaduta sul suo pubblico. Scarta le notizie vere ma fuori linea o di nicchia.
- I tutorial non hanno bisogno di una notizia del giorno: scegli uno strumento utile al pubblico e verifica comandi, prezzi e funzioni sulla documentazione ufficiale. Rifai i passi sulla pagina aggiornata: menu e pulsanti cambiano spesso.
- Un tutorial fatto di sole parole non serve: metti almeno 3 slide `visual` con un'immagine che mostra il passo (schermata di una pagina ufficiale pubblica, oppure una schermata ricostruita di cartelle, file, chat o terminale, con "schermata ricostruita" nella fonte). Se ci sono strade diverse per fare la stessa cosa (per esempio da un'app o da riga di comando), tienile separate.
- Niente riepiloghi della settimana, salvo richiesta: ogni post porta un contenuto nuovo.

**Formati pratici**, circa 2 volte a settimana in tutto, come carosello o come Reel, se la linea editoriale li prevede:

- **Opportunità di business**: parte da una notizia o da una tendenza. Cosa sta cambiando, chi può approfittarne, come iniziare. Dati verificati, mai promesse di guadagno né consigli di investimento.
- **Strumento da provare** (un plugin, una skill, un'app): cosa fa, a chi serve, come si installa, un esempio d'uso. Comando e funzioni si copiano dalla documentazione o dal repository ufficiale. Niente strumenti abbandonati. Se la pagina ha un legame con chi lo produce, dillo.

Schema per le slide interne: cosa cambia o quale problema risolve, a chi serve, i passi per iniziare (`list`), un esempio, i limiti o i rischi, `why`.

## 2. Verifica

- Apri la **fonte primaria**: comunicato, documento, sito dell'azienda, studio. Ogni numero, data e citazione viene da lì, non dall'articolo che ne parla.
- Se la fonte primaria non si trova, servono due testate indipendenti. Se è un'indiscrezione, scrivilo ("secondo fonti di...").
- Mai inventare o arrotondare per fare effetto. Un dato che non riesci a confermare resta fuori.
- Riscrivi con parole tue. Non copiare frasi, slide o grafici di altri.

## 3. Trova la foto

La copertina fa capire di chi si parla prima ancora di leggere. Ordine di ricerca: Wikimedia Commons, press kit ufficiale, Pexels per ambienti e oggetti, un oggetto simbolo.

```
python3 $KIT/scripts/commons.py search "nome"
python3 $KIT/scripts/commons.py get "File:Nome.jpg" posts/<cartella>/cover.jpg
python3 $KIT/scripts/pexels.py search "data center"
```

- Usa solo i risultati `OK` e riporta il credito stampato dal comando: `Foto: autore, licenza, via Wikimedia Commons`. Mettilo in `credit` e in fondo alla caption, con il link alla pagina del file.
- **Mai** foto d'agenzia prese dagli articoli. **Mai** immagini AI realistiche di persone vere.
- Guarda sempre la foto prima di usarla. Una persona di Pexels non è il protagonista della notizia, e non va associata a reati, malattie o opinioni.

## 4. Scrivi il carosello

Crea `carousel.json`. Otto slide sono una buona misura:

1. `cover`: massimo 12 parole, 2-3 in accento.
2. `text`: cosa è successo.
3. `number`: la cifra protagonista.
4. `text`: il contesto, cosa c'era prima.
5. `list`: tre punti, tappe o conseguenze.
6. `text` o `number`: un secondo dato, o il punto di vista contrario.
7. `why`: perché riguarda chi legge. La slide più importante.
8. `end`: chiusura, si compila da sola.

| Tipo | Campi |
| --- | --- |
| `cover` | `title`, `kicker`, `image`, `image_position`, `logo`, `credit` |
| `text`, `why` | `kicker`, `title`, `body`, `source` |
| `number` | `kicker`, `number`, `body`, `bars` (`label`, `value`, `display`, `hi`), `source` |
| `list` | `kicker`, `title`, `items`, `source` |
| `visual` | `kicker`, `title`, `body` (massimo 20 parole), `image` (larga circa 920 px), `source` |
| `end` | `title`, `body` (facoltativi) |

Nei testi `[parole]` = colore d'accento, `**parole**` = grassetto. Massimo **30 parole** per slide interna. Una slide, un'idea. Frasi brevi, seconda persona, numeri precisi. Le barre solo se le unità si possono confrontare.

**Caption** (`caption`, 600-1.200 caratteri): il fatto con un numero nella prima riga; 3-5 paragrafi brevi; "Perché ti riguarda: ..."; una domanda; le fonti; i crediti delle foto. Metti nel testo le parole che la gente cerca.

**Storie** (`story`): `question` di massimo 8 parole e `poll` con 2-4 risposte brevi.

**Soldi, salute, diritto**: spiega, non consigliare. Niente "compra", previsioni o promesse. Aggiungi in caption che il contenuto è informativo.

Esempio completo: `$KIT/example/carousel/carousel.json`.

## 5. Genera e guarda

```
python3 $KIT/scripts/render.py posts/<cartella>/carousel.json
```

Sistema ogni `WARNING` e rigenera. Poi **apri `slides/preview.png` e le due storie**: il volto non è coperto dal titolo? Il logo si legge? Se serve, regola `image_position` (es. `center 20%`).

## 6. Reel (se richiesto)

Un argomento diverso dal carosello dello stesso giorno. 25-35 secondi (un tutorial può arrivare a 60), 5-6 scene, gancio vero nella prima frase, domanda alla fine. Non ripetere le immagini dei Reel recenti, soprattutto in apertura. Nel video solo immagini e sottotitoli: il titolo sta sulla copertina.

`reel.json` ha `cover` (`badge`, `title`, `image`, `image_position`) e `scenes`. Ogni scena ha `say`, la frase detta dalla voce (12-20 parole, numeri in lettere), e **uno** di questi contenuti:

- `image` + `credit`: una foto con profondità. Per persone e luoghi riconoscibili.
- `video` + `credit`: una clip, tagliata in verticale e senza audio.
- `value` + `suf`: un contatore grande.
- `icons`: da 1 a 3 coppie `["icona", "parola detta"]`. Icone: search, check, photo, globe, chat, phone, coin, clock, chart, lock, stop, music.
- `motion`: disegno animato. `people` (`n`, `every`: una persona su N si colora), `globe` (`n` punti), `gauge` (`value`, percentuale), `network` (`n` nodi).
- `"end": true`: chiusura con il logo.

`on_word` è la parola che fa partire contatore o disegno. Scrivi anche `caption.txt`.

```
python3 $KIT/scripts/reel.py posts/<cartella> --stills 1,6,12   # controlla i fotogrammi
python3 $KIT/scripts/reel.py posts/<cartella>                    # video completo, qualche minuto
```

**Voce.** Con `voicestudio_voice` in `brand.json` parla VoiceStudio, che deve essere aperto su questo computer. Se è chiuso il motore avvisa e usa la voce di riserva (edge-tts): dillo alla persona, che può aprire l'app e rigenerare. Se il motore segnala una frase letta male, riascoltala. Se la voce sbaglia una parola, riformula la frase oppure aggiungi la parola in `say`, dentro `brand.json`. Clona solo la voce della persona o di chi ha dato il permesso. Se la pagina guadagna, ricorda che il modello predefinito di VoiceStudio non è per uso commerciale.

## 7. Consegna

- Aggiungi una riga a `posts/registro.md`: data, tema, titolo, fonte.
- Rispondi in poche righe: la notizia e perché l'hai scelta, la fonte con il link, la foto con la licenza, cosa non sei riuscito a verificare.
- Mostra l'anteprima e indica la cartella. Ricorda gli sticker delle storie (`story.txt`) e, per i Reel con voce sintetica, l'**etichetta AI** di Instagram.
- Non pubblicare e non inviare niente a nome della persona.
