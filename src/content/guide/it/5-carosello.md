---
step: 5
slug: carosello
title: Otto slide, [una storia]
short: Carosello
lead: Il carosello è il formato che spiega. Ogni slide ha un solo compito, portare alla successiva.
done:
  - Il titolo di copertina ha al massimo 12 parole.
  - Nessuna slide interna supera le 30 parole.
  - Hai guardato l'anteprima sul telefono, non solo sul computer.
prompt: Crea il carosello su questa notizia, in 8 slide. Rispetta i limiti di parole, metti la fonte nelle slide con i numeri e chiudi con "Perché ti riguarda". Poi generalo e mostrami l'anteprima.
---

## La struttura

| Slide | Compito |
| --- | --- |
| 1. Copertina | Chi, e cosa è successo. Fa fermare chi scorre. |
| 2. Il fatto | La notizia in due frasi. |
| 3. Il numero | La cifra protagonista, enorme. |
| 4. Il contesto | Cosa c'era prima, chi sono gli attori. |
| 5. Tre punti | Tappe, conseguenze o cosa cambia. |
| 6. Un secondo dato | Oppure il punto di vista contrario. |
| 7. Perché ti riguarda | La conseguenza concreta per chi legge. |
| 8. Chiusura | Logo e invito a seguire. |

## Le regole di leggibilità

- **1080 × 1350 pixel**, cioè 4:5. È il formato verticale classico del feed.
- **Margini di 72 pixel.** La griglia del profilo taglia i lati della copertina: con questo margine il testo si salva.
- **Massimo 30 parole** per slide interna. Se non ci sta, sono due idee.
- **Colore d'accento su 2 o 3 parole.** Se tutto è evidenziato, niente lo è.
- **Numero di pagina e barra in basso.** Dicono quanto manca e invitano a finire.
- **Grafici ridisegnati**, mai screenshot della fonte.

## Nei tutorial, le immagini

Un tutorial fatto di sole parole non insegna niente. Se il post spiega come si fa una cosa, almeno tre slide interne mostrano il passo con un'immagine: la cartella dove va un file, il contenuto del file, la chat o il terminale con il comando. Usa schermate di pagine ufficiali pubbliche, oppure ricostruisci la schermata e scrivi "schermata ricostruita" nella fonte. Se ci sono due strade diverse, per esempio dall'app o dalla riga di comando, tienile separate e dillo nel titolo.

Nel kit è la slide `visual`: un titolo breve in alto, una riga di spiegazione e sotto l'immagine grande.

## Scrivi il contenuto, non l'impaginazione

Con il kit scrivi solo il testo, in un file `carousel.json`. Le parole tra `[ ]` prendono il colore d'accento.

```json
{
  "pillar": "Business",
  "slides": [
    { "type": "cover", "title": "Una pagina [senza volto]",
      "image": "cover.jpg", "credit": "Foto: ..." },
    { "type": "number", "number": "30 parole",
      "body": "è il massimo per ogni slide interna.",
      "source": "Fonte: ..." },
    { "type": "why", "title": "Resta il [tuo giudizio]", "body": "..." },
    { "type": "end" }
  ]
}
```

```bash
python3 .claude/skills/pagina-faceless/scripts/render.py posts/2026-01-31-argomento/carousel.json
```

In pochi secondi hai le slide, le storie, la caption e un'anteprima. Se un testo è troppo lungo, il motore te lo dice.
