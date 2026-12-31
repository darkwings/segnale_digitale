---
step: 7
slug: reel
title: Il reel [senza volto]
short: Reel
lead: Una voce, immagini in movimento e sottotitoli. Basta questo per raccontare una notizia in trenta secondi.
done:
  - La prima frase incuriosisce anche senza audio.
  - I sottotitoli restano fermi abbastanza da essere letti.
  - Hai attivato l'etichetta AI, se la voce è sintetica.
prompt: Prepara un reel su un argomento diverso dal carosello di oggi. 5 scene, 25-35 secondi, gancio nella prima frase e domanda alla fine. Mostrami prima i fotogrammi di prova, poi genera il video.
---

## La ricetta

- **25-35 secondi**, 5 o 6 scene.
- **Gancio** nella prima frase: un numero, una sorpresa, una domanda. Deve essere vero, e il video deve mantenerlo.
- **12-20 parole per scena**, scritte per essere dette. I numeri vanno in lettere.
- **Una domanda** alla fine, da continuare nei commenti.
- **Un argomento diverso** dal carosello dello stesso giorno.

Un tutorial ha bisogno di più tempo: quelli di Segnale durano dai 40 ai 60 secondi.

## Cosa si vede

Le uniche parole nel video sono i sottotitoli, il titolo sta solo sulla copertina. Sullo sfondo puoi scegliere:

- **Foto con profondità**, se la notizia ha un protagonista riconoscibile.
- **Disegni animati**, per dati, sondaggi e spiegazioni. Nessuna foto da cercare e nessuna licenza da controllare.
- **Clip di repertorio**, calme e lunghe almeno quanto la scena.
- **Schermate vere**, nei tutorial: pagine ufficiali pubbliche, mai i dati di un account.

Cambia le immagini da un reel all'altro, a partire dalla prima: se l'apertura è uguale, sembra un video già visto.

I primi sottotitoli di Segnale cambiavano troppo in fretta. Ora una frase intera resta ferma e si colora solo la parola che la voce sta dicendo. Si segue bene anche senza audio.

## La voce

Per Segnale usiamo [VoiceStudio](https://github.com/debpalash/VoiceStudio), un'app gratuita e open source che gira sul tuo computer. Crei una voce, anche partendo dalla tua registrata, e la usi in ogni reel: chi segue la pagina impara a riconoscerla. Clona solo la tua voce, o quella di chi ti ha dato il permesso.

Nel kit basta scrivere il nome della voce in `brand.json` e tenere l'app aperta:

```json
{
  "voicestudio_voice": "La mia voce",
  "say": { "plugin": "plàghin" }
}
```

In `say` metti le parole che la voce sbaglia e come vanno dette. I sottotitoli restano scritti giusti. Per averli perfettamente a tempo, installa in VoiceStudio anche Whisper, il modello che riconosce le parole.

Se il campo è vuoto o l'app è chiusa, il kit usa una voce di riserva con [edge-tts](https://github.com/rany2/edge-tts), senza installare altro. È la voce dell'esempio che vedi qui.

**Vuoi guadagnare con la pagina? Controlla la licenza del modello vocale.** L'app si può usare anche per lavoro, ma OmniVoice, il suo modello predefinito, non è per uso commerciale, nemmeno se la voce è la tua. Nell'app puoi sceglierne un altro. Anche per edge-tts, che è un progetto non ufficiale, Microsoft non documenta i diritti commerciali.

## L'etichetta AI è obbligatoria

Instagram chiede di segnalare i reel narrati con una **voce realistica generata dall'AI** ([regole di Meta](https://help.instagram.com/761121959519495)). Prima di pubblicare, attiva l'opzione dell'etichetta AI nella schermata del post.

Da dicembre 2026 i contenuti AI realistici senza etichetta possono essere esclusi dai consigliati, mentre l'etichetta di per sé non riduce la diffusione ([TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)).

## Con il kit

```bash
python3 .claude/skills/pagina-faceless/scripts/reel.py posts/2026-01-31-reel-argomento --stills 1,6,12
python3 .claude/skills/pagina-faceless/scripts/reel.py posts/2026-01-31-reel-argomento
```

Il primo comando crea solo qualche fotogramma, per controllare. Il secondo crea il video, la copertina e le istruzioni per pubblicarlo. Servono Node.js e ffmpeg.
