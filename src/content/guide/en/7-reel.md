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
- **A hook** in the first sentence: a number, a surprise, a question. It must be true, and the video must deliver on it.
- **12-20 words per scene**, written to be spoken. Spell numbers out.
- **A question** at the end, to continue in the comments.
- **A different topic** from that day's carousel.

A tutorial needs more time: Segnale's run from 40 to 60 seconds.

## What people see

The only words in the video are the subtitles, and the title appears only on the cover. For the background you can choose:

- **Photos with depth**, when the story has a recognisable protagonist.
- **Animated drawings**, for data, surveys and explanations. No photo to find and no licence to check.
- **Stock clips**, calm and at least as long as the scene.
- **Real screens**, in tutorials: public official pages, never the data of an account.

Change the images from one reel to the next, starting with the first: if the opening is the same, it looks like a video people have already seen.

Segnale's first subtitles changed too fast. Now a whole phrase stays still and only the word being spoken changes colour. You can follow it with the sound off.

## The voice

For Segnale we use [VoiceStudio](https://github.com/debpalash/VoiceStudio), a free, open source app that runs on your own computer. You create a voice, even from a recording of your own, and use it in every reel, so followers learn to recognise it. Only clone your own voice, or one you have permission to use.

In the kit, write the name of the voice in `brand.json` and keep the app open:

```json
{
  "voicestudio_voice": "My voice",
  "say": { "Nvidia": "en-viddia" }
}
```

In `say` you list the words the voice gets wrong and how to say them. Subtitles keep the correct spelling. To get them perfectly in time, also install Whisper in VoiceStudio, the model that recognises words.

If the field is empty or the app is closed, the kit uses a backup voice through [edge-tts](https://github.com/rany2/edge-tts), with nothing else to install. It is the voice in the example you see here.

**Want to earn from the page? Check the licence of the voice model.** You can use the app for business, but OmniVoice, its default model, is not for commercial use, even when the voice is yours. You can choose another one in the app. For edge-tts, an unofficial project, Microsoft does not document commercial rights either.

## The AI label is required

Instagram asks you to label reels narrated with a **realistic AI-generated voice** ([Meta's rules](https://help.instagram.com/761121959519495)). Before you publish, turn on the AI label option on the post screen.

Since December 2026, realistic AI content without a label can be excluded from recommendations, while the label itself does not reduce reach ([TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)).

## With the kit

```bash
python3 .claude/skills/faceless-page/scripts/reel.py posts/2026-01-31-reel-topic --stills 1,6,12
python3 .claude/skills/faceless-page/scripts/reel.py posts/2026-01-31-reel-topic
```

The first command creates only a few frames, so you can check them. The second creates the video, the cover and the publishing notes. You need Node.js and ffmpeg.
