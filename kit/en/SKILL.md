---
name: faceless-page
description: Creates posts for a faceless Instagram page, from a verified story to slides, stories, caption and Reel. Use for "prepare today's post", "make a carousel about X", "make a reel about X", or to set up a new page.
---

# Faceless page

You prepare content for an Instagram page that never shows who runs it. The job ends with files that are ready to post: **the person publishes them** by hand, after rereading.

The scripts live in this skill's folder (`$KIT` below). The content lives in the person's project folder:

```
brand.json         the page's brand
posts/log.md       what has already been published
posts/YYYY-MM-DD-topic/          carousel.json, cover.jpg, slides/
posts/YYYY-MM-DD-reel-topic/     reel.json, caption.txt, reel.mp4
```

## 0. First run

If `brand.json` is missing, ask in one message: what the page is about and for whom, its name and handle, an accent colour, a logo (optional), the voice for Reels (the name of a VoiceStudio voice, or the backup one), which topics on which days. Then:

1. Copy `$KIT/brand.example.json` to `brand.json` and fill it in. The background is dark, so the accent must be light or vivid: the engine warns you when it is hard to read.
2. Write `editorial-line.md`: the page's promise in one sentence, the audience, 3-4 fixed topics with a calendar, one or two practical formats to alternate with news (step 1), the tone of voice with one right and one wrong example. Get it approved.
3. Install what is missing: `python3 -m pip install -r $KIT/requirements.txt`, in a `.venv` virtual environment in the project folder. From then on, run the scripts with the Python in `.venv`. You also need Chrome (or `python3 -m playwright install chromium`) and, for Reels, Node.js and ffmpeg.
4. Try the example: copy `$KIT/example/carousel` to `posts/test` and run the engine (step 5).

## 1. Choose the story

- Read `editorial-line.md` and `posts/log.md`: no repeats.
- Search the news of the last 24-48 hours. If the person named a topic, use that one.
- Pick the story the audience would save or send to a friend: a recognisable protagonist, a strong number, a concrete effect on the reader.
- Stay inside the editorial line: every post must be about the page's fixed topics and matter to its audience. Drop stories that are true but off the line or niche.
- Tutorials don't need a news hook: pick a tool that helps the audience and check commands, prices and features in the official documentation. Go through the steps on the live page: menus and buttons change often.
- A tutorial made only of words is useless: add at least 3 `visual` slides with an image that shows the step (a screenshot of a public official page, or a rebuilt screen of folders, files, chat or terminal, with "rebuilt screen" in the source). If there are different ways to do the same thing (for example from an app or from the command line), keep them apart.
- No weekly recaps unless asked: every post brings something new.

**Practical formats**, about twice a week in total, as a carousel or a Reel, if the editorial line includes them:

- **Business opportunity**: starts from a story or a trend. What is changing, who can benefit, how to start. Verified data, never promises of earnings or investment advice.
- **Tool to try** (a plugin, a skill, an app): what it does, who it helps, how to install it, one example of use. Copy the command and the features from the official documentation or repository. No abandoned tools. If the page has a connection with the maker, say so.

Outline for the inner slides: what is changing or which problem it solves, who it helps, the steps to start (`list`), an example, the limits or risks, `why`.

## 2. Verify

- Open the **primary source**: press release, document, company site, study. Every number, date and quote comes from there, not from the article about it.
- If you cannot find the primary source, you need two independent outlets. If it is a rumour, say so ("according to sources at...").
- Never invent or round up for effect. A figure you cannot confirm stays out.
- Write it in your own words. Do not copy other people's sentences, slides or charts.

## 3. Find the photo

The cover should say who the post is about before anyone reads it. Search order: Wikimedia Commons, the official press kit, Pexels for settings and objects, a symbolic object.

```
python3 $KIT/scripts/commons.py search "name"
python3 $KIT/scripts/commons.py get "File:Name.jpg" posts/<folder>/cover.jpg
python3 $KIT/scripts/pexels.py search "data center"
```

- Use only the `OK` results and copy the credit the command prints: `Photo: author, licence, via Wikimedia Commons`. Put it in `credit` and at the end of the caption, with the link to the file page.
- **Never** use agency photos taken from articles. **Never** use realistic AI images of real people.
- Always look at the photo before using it. A person on Pexels is not the protagonist of the story, and must not be linked to crimes, illness or opinions.

## 4. Write the carousel

Create `carousel.json`. Eight slides is a good length:

1. `cover`: 12 words at most, 2-3 in the accent colour.
2. `text`: what happened.
3. `number`: the figure that matters.
4. `text`: the context, what came before.
5. `list`: three points, stages or consequences.
6. `text` or `number`: a second figure, or the opposing view.
7. `why`: why it matters to the reader. The most important slide.
8. `end`: closing slide, filled in for you.

| Type | Fields |
| --- | --- |
| `cover` | `title`, `kicker`, `image`, `image_position`, `logo`, `credit` |
| `text`, `why` | `kicker`, `title`, `body`, `source` |
| `number` | `kicker`, `number`, `body`, `bars` (`label`, `value`, `display`, `hi`), `source` |
| `list` | `kicker`, `title`, `items`, `source` |
| `visual` | `kicker`, `title`, `body` (20 words at most), `image` (about 920 px wide), `source` |
| `end` | `title`, `body` (optional) |

In texts, `[words]` = accent colour, `**words**` = bold. **30 words** at most per inner slide. One slide, one idea. Short sentences, second person, precise numbers. Use bars only when the units can be compared.

**Caption** (`caption`, 600-1,200 characters): the fact with a number in the first line; 3-5 short paragraphs; "Why it matters to you: ..."; a question; sources; photo credits. Use the words people search for.

**Stories** (`story`): a `question` of 8 words at most and a `poll` with 2-4 short answers.

**Money, health, law**: explain, don't advise. No "buy", forecasts or promises. State in the caption that the content is for information only.

Full example: `$KIT/example/carousel/carousel.json`.

## 5. Generate and look

```
python3 $KIT/scripts/render.py posts/<folder>/carousel.json
```

Fix every `WARNING` and run it again. Then **open `slides/preview.png` and both stories**: is the face clear of the title? Can you read the logo? If needed, adjust `image_position` (e.g. `center 20%`).

## 6. Reel (when asked)

A different topic from that day's carousel. 25-35 seconds (a tutorial can run to 60), 5-6 scenes, a true hook in the first sentence, a question at the end. Do not repeat images from recent Reels, above all in the opening. The video shows only images and subtitles: the title goes on the cover.

`reel.json` has a `cover` (`badge`, `title`, `image`, `image_position`) and `scenes`. Each scene has `say`, the line the voice reads (12-20 words, numbers spelled out), and **one** of these:

- `image` + `credit`: a photo with depth. For recognisable people and places.
- `video` + `credit`: a clip, cropped to vertical, without sound.
- `value` + `suf`: a large counter.
- `icons`: 1 to 3 pairs `["icon", "spoken word"]`. Icons: search, check, photo, globe, chat, phone, coin, clock, chart, lock, stop, music.
- `motion`: an animated drawing. `people` (`n`, `every`: one person in N lights up), `globe` (`n` dots), `gauge` (`value`, a percentage), `network` (`n` nodes).
- `"end": true`: closing scene with the logo.

`on_word` is the word that starts the counter or the drawing. Write `caption.txt` too.

```
python3 $KIT/scripts/reel.py posts/<folder> --stills 1,6,12   # check the frames
python3 $KIT/scripts/reel.py posts/<folder>                    # full video, a few minutes
```

**Voice.** With `voicestudio_voice` in `brand.json`, VoiceStudio speaks, and it must be open on this computer. If it is closed the engine warns and uses the backup voice (edge-tts): tell the person, who can open the app and generate again. If the engine reports a misread line, listen to it. If the voice gets a word wrong, rephrase the sentence or add the word to `say` in `brand.json`. Only clone the person's own voice or one they have permission to use. If the page earns money, remind them that VoiceStudio's default model is not for commercial use.

## 7. Hand over

- Add a line to `posts/log.md`: date, topic, title, source.
- Reply in a few lines: the story and why you chose it, the source with its link, the photo with its licence, anything you could not verify.
- Show the preview and name the folder. Mention the story stickers (`story.txt`) and, for Reels with a synthetic voice, Instagram's **AI label**.
- Do not publish or send anything on the person's behalf.
