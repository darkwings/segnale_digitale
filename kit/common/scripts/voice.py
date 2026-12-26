"""Narration: one line per scene, read by a synthetic voice, with the start and end of every word."""
import asyncio, os, re, subprocess
from pathlib import Path

PAD = 0.45        # silence after each scene
GAP = 0.18        # what is left of a long pause inside a line

# How to say a word that the voice gets wrong. Only the audio changes: subtitles keep the original spelling.
# Each word must stay one word (no spaces), so that word n of the audio is word n of the subtitles.
SAY = {"it": [(r"^(.*')?AI([^\w]*)$", r"\1ei-ai\2"), (r"^OpenAI([^\w]*)$", r"open-ei-ai\1")], "en": []}


def spoken(text, lang):
    out = []
    for word in text.split():
        for pattern, repl in SAY[lang]:
            word = re.sub(pattern, repl, word)
        out.append(word)
    return " ".join(out)


async def synth(text, voice, rate, out):
    """Writes the mp3 and returns [start, end, word] for every word, punctuation included."""
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    audio, marks = bytearray(), []
    async for ch in edge_tts.Communicate(text, voice, rate=rate, proxy=proxy, boundary="WordBoundary").stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            marks.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    Path(out).write_bytes(bytes(audio))
    words, cur = [], 0
    for a, b, w in marks:
        i = text.find(w, cur)
        if i < 0:
            continue
        j = i + len(w)
        while j < len(text) and not text[j].isspace() and not text[j].isalnum():
            j += 1
        if words and i == cur and cur > 0 and not text[cur - 1].isspace():   # second half of one word, e.g. "all'estero"
            words[-1][1] = b
            words[-1][2] += text[i:j]
        else:
            words.append([a, b, text[i:j]])
        cur = j
    return words


def tighten(raw, out, words, longest=0.25):
    """Cuts every pause longer than `longest` down to GAP and moves the word times accordingly."""
    runs = []
    for w in words:
        if runs and w[0] - runs[-1][-1][1] <= longest:
            runs[-1].append(w)
        else:
            runs.append([w])
    chains, pos, moved = [], 0.0, []
    for k, run in enumerate(runs):
        a, b = max(0.0, run[0][0] - 0.06), run[-1][1] + 0.12
        pad = GAP if k < len(runs) - 1 else 0
        chains.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={pad}[s{k}]")
        moved += [(pos + s - a, pos + e - a, w) for s, e, w in run]
        pos += b - a + pad
    chains.append("".join(f"[s{k}]" for k in range(len(runs))) + f"concat=n={len(runs)}:v=0:a=1[o]")
    ffmpeg("-i", raw, "-filter_complex", ";".join(chains), "-map", "[o]", "-ar", "48000", out)
    return moved


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def seconds(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout)


def narrate(scenes, brand, work):
    """Returns (seconds of each scene, voice.wav, words). Each scene lasts as long as its line."""
    lengths, lines, words, start = [], [], [], 0.0
    for i, sc in enumerate(scenes):
        text, said = sc["say"], spoken(sc["say"], brand["lang"])
        raw, wav = work / f"line{i}.mp3", work / f"line{i}.wav"
        timed = asyncio.run(synth(said, brand["voice"], brand["voice_rate"], raw))
        if not timed:
            raise SystemExit(f"scene {i + 1}: the voice returned no words")
        spelling = dict(zip(said.split(), text.split()))
        timed = [(a, b, spelling.get(w, w)) for a, b, w in tighten(raw, wav, timed)]
        words += [{"t": round(start + 0.1 + a, 3), "e": round(start + 0.1 + b, 3), "w": w, "s": i} for a, b, w in timed]
        lines.append((wav, start))
        lengths.append(round(max(seconds(wav) + PAD, sc.get("min", 0)), 2))
        start += lengths[-1]
    inputs = [x for wav, _ in lines for x in ("-i", wav)]
    delays = [f"[{k}:a]adelay={int(s * 1000 + 100)}:all=1[a{k}]" for k, (_, s) in enumerate(lines)]
    mix = "".join(f"[a{k}]" for k in range(len(lines))) + f"amix=inputs={len(lines)}:normalize=0,apad,atrim=0:{start:.2f},loudnorm=I=-16:TP=-1.5[o]"
    ffmpeg(*inputs, "-filter_complex", ";".join([*delays, mix]), "-map", "[o]", "-ar", "48000", work / "voice.wav")
    return lengths, work / "voice.wav", words
