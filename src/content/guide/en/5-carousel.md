---
step: 5
slug: carousel
title: Eight slides, [one story]
short: Carousel
lead: The carousel is the format that explains. Each slide has a single job, which is to lead to the next one.
done:
  - The cover title has 12 words at most.
  - No inner slide goes over 30 words.
  - You have checked the preview on a phone, not just on a computer.
prompt: Create the carousel for this story, in 8 slides. Respect the word limits, put the source on the slides with numbers and close with "Why it matters to you". Then generate it and show me the preview.
---

## The structure

| Slide | Job |
| --- | --- |
| 1. Cover | Who, and what happened. Stops the scroll. |
| 2. The fact | The story in two sentences. |
| 3. The number | The key figure, huge. |
| 4. The context | What came before, who is involved. |
| 5. Three points | Stages, consequences or what changes. |
| 6. A second figure | Or the opposing view. |
| 7. Why it matters to you | The concrete consequence for the reader. |
| 8. Closing | Logo and invitation to follow. |

## Rules for readability

- **1080 × 1350 pixels**, or 4:5. It is the classic vertical format of the feed.
- **72-pixel margins.** The profile grid trims the sides of the cover: this margin keeps the text safe.
- **30 words at most** per inner slide. If it doesn't fit, you have two ideas.
- **Accent colour on 2 or 3 words.** If everything is highlighted, nothing is.
- **Page number and progress bar.** They show how much is left and invite people to finish.
- **Redrawn charts**, never screenshots of the source.

## In tutorials, images

A tutorial made only of words teaches nothing. If the post explains how to do something, at least three inner slides show the step with an image: the folder where a file goes, what the file contains, the chat or the terminal with the command. Use screenshots of public official pages, or rebuild the screen and write "rebuilt screen" in the source. If there are two different ways, for example from the app or from the command line, keep them apart and say so in the title.

In the kit this is the `visual` slide: a short title at the top, one line of explanation and the large image below.

## Write the content, not the layout

With the kit you write only the text, in a `carousel.json` file. Words inside `[ ]` take the accent colour.

```json
{
  "pillar": "Business",
  "slides": [
    { "type": "cover", "title": "A page [without a face]",
      "image": "cover.jpg", "credit": "Photo: ..." },
    { "type": "number", "number": "30 words",
      "body": "is the limit for every inner slide.",
      "source": "Source: ..." },
    { "type": "why", "title": "The judgement [stays yours]", "body": "..." },
    { "type": "end" }
  ]
}
```

```bash
python3 .claude/skills/faceless-page/scripts/render.py posts/2026-01-31-topic/carousel.json
```

In a few seconds you have the slides, stories, caption and a preview. If a text is too long, the engine tells you.
