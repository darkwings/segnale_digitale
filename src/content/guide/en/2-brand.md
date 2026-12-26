---
step: 2
slug: brand
title: One name, one colour, [every time]
short: Brand
lead: People scrolling should recognise the post before they read the page's name. A few choices are enough, if you repeat them every day.
done:
  - The name is free on Instagram and still readable inside the avatar.
  - Your brand.json file is filled in.
  - You have generated the example carousel in your colours and it reads well on a phone.
prompt: Help me choose the page's brand. Suggest 5 short names with their handles, then fill in brand.json with the one I pick and an accent colour that reads well on black. Generate the example carousel and show it to me.
---

## Pick a single colour

Segnale uses black, white and orange. Orange appears on only two or three words per slide, so the eye knows where to go.

Look at the pages that cover your topics and choose a colour none of them uses. Light or vivid colours work on a dark background. The engine warns you when the contrast is too low.

## Pick two typefaces

- **Titles:** a heavy condensed typeface. More words fit and they stay large. Segnale uses Barlow Condensed.
- **Text:** a typeface made for screens. Segnale uses Inter.

Both are free and already in the kit.

## Write the brand in one file

The `brand.json` file holds the name, colours, logo and closing line. Everything the engine produces starts here.

```json
{
  "name": "Your page",
  "handle": "@yourpage",
  "lang": "en",
  "colors": { "accent": "#3DDC97" },
  "mark": "logo.svg",
  "tagline": "One promise in [six words], no more",
  "end_cta": "Save this post and follow @yourpage"
}
```

No logo yet? Leave `mark` empty: the engine uses the first letter of the name on your colour.

## Set up the profile

- **Avatar:** the logo alone, no text. On a phone it is a few millimetres wide.
- **Display name:** add the words people search for, such as "Segnale | AI, Finance & Tech".
- **Bio:** the promise from step 1.
- **First post, pinned:** what people will find here, how often, why they can trust it.
