---
step: 4
slug: foto
title: La foto giusta, con la [licenza giusta]
short: Foto
lead: La copertina deve dire di chi si parla prima ancora del titolo. Una foto trovata su Google, però, quasi sempre non è tua da usare.
done:
  - La foto ha una licenza libera, o viene da un press kit che ne permette l'uso.
  - Autore e licenza sono scritti in copertina e nella caption.
  - Hai guardato la foto a grandezza piena, e il titolo non copre il volto.
prompt: Trova una foto di copertina per questo post su Wikimedia Commons. Mostrami 3 candidati con autore e licenza, poi scarica quello che scelgo e scrivi il credito.
---

## Cerca in quest'ordine

1. **[Wikimedia Commons](https://commons.wikimedia.org/).** Persone, sedi, prodotti. Le foto si possono usare anche per una pagina che guadagna, rispettando la licenza di ciascuna.
2. **Press kit ufficiali.** Le aziende mettono a disposizione foto e loghi per la stampa. Leggi le condizioni: a volte valgono solo per i giornalisti.
3. **[Pexels](https://www.pexels.com/).** Ambienti e oggetti: uffici, schermi, città. Non per i protagonisti.
4. **Un oggetto simbolo o una tua grafica.** Meglio di una foto dubbia.

## Capire le licenze

| Licenza | Cosa devi fare |
| --- | --- |
| CC0, pubblico dominio | Nessun obbligo. Il credito resta una buona abitudine. |
| CC BY | Citare autore e licenza, con i link, e dire se hai modificato la foto. |
| CC BY-SA | Come CC BY. In più, se la modifichi, la tua versione va condivisa con la stessa licenza. |
| CC BY-NC, CC BY-ND | Lascia stare. La prima vieta l'uso commerciale, la seconda le modifiche. |

Il credito completo è così: *Foto: Nome Autore, CC BY-SA 4.0, via Wikimedia Commons*. Nella caption aggiungi il link alla pagina del file.

## Cosa non fare

- **Foto d'agenzia prese dagli articoli.** Citare la fonte non basta: serve una licenza.
- **Immagini AI realistiche di persone vere.** Ingannano chi guarda e danneggiano chi è ritratto.
- **Una persona di Pexels al posto del protagonista.** E mai accanto a truffe, malattie o opinioni: è una persona vera.

Una licenza riguarda il diritto d'autore. Il volto e il marchio di qualcuno hanno tutele proprie, soprattutto in pubblicità: non far sembrare che sostengano la tua pagina.

## Con il kit

```bash
python3 .claude/skills/pagina-faceless/scripts/commons.py search "ASML Veldhoven"
python3 .claude/skills/pagina-faceless/scripts/commons.py get "File:Nome.jpg" cover.jpg
```

Il primo comando segna con `OK` le foto con licenza libera. Il secondo scarica la foto e stampa il credito da copiare.
