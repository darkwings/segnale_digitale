---
step: 7
slug: reel
title: The reel [without a face]
short: Reel
lead: A voice, moving images and subtitles. That is enough to tell a story in thirty seconds.
done:
  - The first sentence makes people curious even with the sound off.
  - Subtitles stay still long enough to be read.
  - You have turned on the AI label, if the voice is synthetic.
prompt: Prepare a reel on a different topic from today's carousel. 5 scenes, 25-35 seconds, a hook in the first sentence and a question at the end. Show me test frames first, then generate the video.
---

## The recipe

- **25-35 seconds**, 5 or 6 scenes.
- **A hook** in the first sentence: a number, a surprise, a question.
- **12-20 words per scene**, written to be spoken. Spell numbers out.
- **A question** at the end, to continue in the comments.
- **A different topic** from that day's carousel.

## What people see

The only words in the video are the subtitles, and the title appears only on the cover. For the background you can choose:

- **Photos with depth**, when the story has a recognisable protagonist.
- **Animated drawings**, for data, surveys and explanations. No photo to find and no licence to check.
- **Stock clips**, calm and at least as long as the scene.

Segnale's first subtitles changed too fast. Now a whole phrase stays still and only the word being spoken changes colour. You can follow it with the sound off.

## The voice

The kit uses a free synthetic voice through [edge-tts](https://github.com/rany2/edge-tts), an unofficial project. Microsoft does not document the rights for commercial use. If your page becomes a business, move to a licensed voice service or record your own voice: faceless doesn't have to mean voiceless.

## The AI label is required

Instagram asks you to label reels narrated with a **realistic AI-generated voice** ([Meta's rules](https://help.instagram.com/761121959519495)). Before you publish, turn on the AI label option on the post screen.

Since December 2026, realistic AI content without a label can be excluded from recommendations, while the label itself does not reduce reach ([TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)).

## With the kit

```bash
python3 .claude/skills/faceless-page/scripts/reel.py posts/2026-01-31-reel-topic --stills 1,6,12
python3 .claude/skills/faceless-page/scripts/reel.py posts/2026-01-31-reel-topic
```

The first command creates only a few frames, so you can check them. The second creates the video, the cover and the publishing notes. You need Node.js and ffmpeg.
