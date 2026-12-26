---
step: 2
slug: marchio
title: Un nome, un colore, [sempre uguali]
short: Marchio
lead: Chi scorre deve riconoscere il post prima di leggere il nome della pagina. Bastano poche scelte, ripetute ogni giorno.
done:
  - Il nome è libero su Instagram e si legge bene anche nell'avatar.
  - Il file brand.json è compilato.
  - Hai generato il carosello di esempio con i tuoi colori e si legge bene sul telefono.
prompt: Aiutami a scegliere il marchio della pagina. Proponi 5 nomi corti con l'handle, poi compila brand.json con il nome che scelgo e un colore d'accento che si legga bene sul nero. Genera il carosello di esempio e mostramelo.
---

## Scegli un solo colore

Segnale usa nero, bianco e arancio. L'arancio compare solo su due o tre parole per slide, quindi l'occhio sa subito dove andare.

Guarda le pagine che parlano dei tuoi stessi temi e scegli un colore che non usa nessuna di loro. Su fondo scuro funzionano i colori chiari o accesi. Il motore ti avvisa se il contrasto è troppo basso.

## Scegli due caratteri

- **Titoli:** un carattere condensato e pesante. Entrano più parole e restano grandi. Segnale usa Barlow Condensed.
- **Testo:** un carattere nato per gli schermi. Segnale usa Inter.

Tutti e due sono gratuiti e già dentro il kit.

## Scrivi il marchio in un file

Il file `brand.json` contiene nome, colori, logo e frase di chiusura. Tutto quello che il motore produce parte da qui.

```json
{
  "name": "La tua pagina",
  "handle": "@latuapagina",
  "lang": "it",
  "colors": { "accent": "#3DDC97" },
  "mark": "logo.svg",
  "tagline": "Una promessa in [sei parole], non di più",
  "end_cta": "Salva il post e segui @latuapagina"
}
```

Non hai un logo? Lascia `mark` vuoto: il motore usa l'iniziale del nome sul tuo colore.

## Prepara il profilo

- **Avatar:** il logo da solo, senza testo. Sul telefono è grande pochi millimetri.
- **Nome visualizzato:** aggiungi le parole che la gente cerca, per esempio "Segnale | AI, Finanza & Tech".
- **Bio:** la promessa del passo 1.
- **Primo post fissato in alto:** cosa trovi qui, ogni quanto, perché fidarsi.
