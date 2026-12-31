"""Narration: one line per scene, read by a synthetic voice, with the start and end of every word.

Two voices: VoiceStudio, a free app that runs on your own computer, when brand.json names one of its voices
(voicestudio_voice); edge-tts otherwise, or when VoiceStudio is not running.
"""
import array, asyncio, difflib, json, os, re, subprocess, unicodedata, urllib.error, urllib.request, uuid
from pathlib import Path

PAD = 0.45        # silence after each scene
GAP = 0.14        # added where a long pause inside a line is cut
VOICESTUDIO = os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900").rstrip("/")

# How to say a word that the voice gets wrong. Only the audio changes: subtitles keep the original spelling.
# Add your own in brand.json, e.g. "say": {"plugin": "plàghin"}. Each word must stay one word (no spaces),
# so that word n of the audio is word n of the subtitles.
SAY = {"it": [(r"^(.*')?AI([^\w]*)$", r"\1ei-ai\2"), (r"^OpenAI([^\w]*)$", r"open-ei-ai\1")], "en": []}


def spoken(text, brand):
    own = {k.lower(): v for k, v in brand["say"].items()}
    if bad := [k for k, v in own.items() if " " in v.strip()]:
        raise SystemExit(f"brand.json: in \"say\", {', '.join(bad)} must be replaced by one word, without spaces")
    out = []
    for word in text.split():
        for pattern, repl in SAY[brand["lang"]]:
            word = re.sub(pattern, repl, word)
        # [elision'][word][punctuation]: only the word changes
        if (m := re.match(r"^(\W*(?:\w+['’])?)(\w+)(\W*)$", word)) and m[2].lower() in own:
            new = own[m[2].lower()]
            word = m[1] + (new[0].upper() + new[1:] if m[2][0].isupper() else new) + m[3]
        out.append(word)
    return " ".join(out)


# ---------- VoiceStudio (https://github.com/debpalash/VoiceStudio), through its local OpenAI-compatible API ----------

class Refused(SystemExit):
    """VoiceStudio answered with an error. Without anyone catching it, the script stops and prints its message."""


def studio(path, body=None, kind="application/json"):
    """One call to the app. Raises OSError when it is not running, Refused when it answers with an error."""
    headers = {"Content-Type": kind} if body else {}
    if key := os.environ.get("VOICESTUDIO_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    # it is on this computer: never through a proxy
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(urllib.request.Request(VOICESTUDIO + path, body, headers), timeout=600 if body else 5) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise Refused(f"VoiceStudio refused {path} ({e.code}): {e.read().decode(errors='replace')[:600]}")


def studio_running():
    try:
        studio("/v1/audio/voices")
        return True
    except OSError:
        return False


def transcribe(wav, lang):
    """[start, end, word] as VoiceStudio's own speech recognition hears the line. None if it has no model for it."""
    edge = uuid.uuid4().hex
    fields = {"model": "whisper-1", "language": lang, "response_format": "verbose_json", "timestamp_granularities[]": "word"}
    body = b"".join(f'--{edge}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    body += f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="line.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()
    body += Path(wav).read_bytes() + f"\r\n--{edge}--\r\n".encode()
    try:
        heard = json.loads(studio("/v1/audio/transcriptions", body, f"multipart/form-data; boundary={edge}"))
    except Refused as e:
        if "(409)" in str(e):       # no speech-to-text model installed, or speech to text turned off
            return None
        raise
    return [[w["start"], w["end"], w["word"].strip()] for w in heard.get("words") or []]


def letters(text):
    t = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in t if c.isalnum())


def studio_line(said, text, brand, out):
    """Up to three takes, the one that sounds closest to the text is kept. Returns [start, end, word]."""
    best = None
    for seed in (42, 7, 1):
        out.write_bytes(studio("/v1/audio/speech", json.dumps({
            "model": brand["voicestudio_model"], "voice": brand["voicestudio_voice"], "input": said, "language": brand["lang"],
            "seed": seed, "num_step": 32, "response_format": "wav"}).encode()))
        heard = transcribe(out, brand["lang"])
        if not heard:
            return estimate(said, out)
        got = letters("".join(w[2] for w in heard))
        score = max(difflib.SequenceMatcher(None, letters(t), got, autojunk=False).ratio() for t in (said, text))
        if best is None or score > best[0]:
            best = (score, out.read_bytes(), heard)
        if score >= 0.97:
            break
    score, audio, heard = best
    out.write_bytes(audio)
    if score < 0.9:
        print(f'WARNING: listen to this line, the voice may have misread it: "{text}"\n         heard: {" ".join(w[2] for w in heard)}')
    return align(said, heard, out)


estimated = []     # lines timed without speech recognition


def estimate(text, wav):
    """Approximate times without speech recognition: words share the sound by length, and each punctuation mark
    is matched to the nearest real pause."""
    estimated.append(text)
    loud, words = loud_frames(wav), text.split()
    if not any(loud):
        raise SystemExit("the voice returned silence")
    first, last = loud.index(True), len(loud) - loud[::-1].index(True)
    pauses, i = [], first
    while i < last:
        j = i
        while not loud[j]:
            j += 1
        if j - i >= 12:
            pauses.append((i, j))
        i = max(j, i + 1)
    size = [len(letters(w)) + 1 for w in words]
    speech = last - first - sum(b - a for a, b in pauses)
    marks = [k for k, w in enumerate(words[:-1]) if w[-1] in ".,;:!?…"]

    # pair marks and pauses in order, with the smallest total distance (in frames of speech, pauses left out)
    at = [sum(size[:k + 1]) / sum(size) * speech for k in marks]
    where = [a - first - sum(d - c for c, d in pauses[:n]) for n, (a, _) in enumerate(pauses)]
    skip = 60
    best = {(0, 0): (0, ())}
    for m in range(len(marks) + 1):
        for n in range(len(pauses) + 1):
            options = [best[m, n]] if (m, n) in best else []
            if m:
                options.append((best[m - 1, n][0] + skip, best[m - 1, n][1]))
            if n:
                options.append((best[m, n - 1][0] + skip, best[m, n - 1][1]))
            if m and n:
                cost, pairs = best[m - 1, n - 1]
                options.append((cost + abs(at[m - 1] - where[n - 1]), pairs + ((marks[m - 1], pauses[n - 1]),)))
            best[m, n] = min(options)
    out, k0, t0 = [], 0, first
    for k1, (a, b) in (*best[len(marks), len(pauses)][1], (len(words) - 1, (last, last))):
        total, pos = sum(size[k0:k1 + 1]), t0
        for k in range(k0, k1 + 1):
            end = pos + (a - t0) * size[k] / total
            out.append([pos / 100, end / 100, words[k]])
            pos = end
        k0, t0 = k1 + 1, b
    return out


def align(text, heard, wav):
    """Times for every word of the text, from the words that were heard, moved onto the real sound."""
    words = text.split()
    times = [None] * len(words)
    size = [max(1, len(letters(w))) for w in words]

    def spread(ks, a, b):
        total, pos = sum(size[k] for k in ks), a
        for k in ks:
            times[k] = [pos, pos + (b - a) * size[k] / total]
            pos = times[k][1]

    same = difflib.SequenceMatcher(None, [letters(w) for w in words], [letters(h[2]) for h in heard], autojunk=False)
    for op, i1, i2, j1, j2 in same.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = list(heard[j1 + k][:2])
        elif op == "replace":
            spread(range(i1, i2), heard[j1][0], heard[j2 - 1][1])
    loud = loud_frames(wav)
    k = 0
    while k < len(words):           # words nobody heard: between their neighbours
        if times[k] is None:
            end = next((j for j in range(k, len(words)) if times[j]), len(words))
            spread(range(k, end), times[k - 1][1] if k else 0.0, times[end][0] if end < len(words) else len(loud) / 100)
        k += 1
    is_loud = lambda t: 0 <= int(t * 100) < len(loud) and loud[int(t * 100)]
    for k, (s, e) in enumerate(times):
        t = s
        while t < min(e + 0.8, len(loud) / 100) and not is_loud(t):
            t += 0.01
        s = t if is_loud(t) else s
        while e > s and not is_loud(e):
            e -= 0.01
        if k:
            s = max(s, times[k - 1][0] + 0.02)
            times[k - 1][1] = min(times[k - 1][1], s)
        times[k] = [s, max(e + 0.03, s + 0.08)]
    return [[s, e, w] for (s, e), w in zip(times, words)]


# ---------- edge-tts ----------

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


def loud_frames(f):
    """True for every hundredth of a second in which something is heard."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    pcm = array.array("h", raw[:len(raw) // 2 * 2])
    level = [(sum(x * x for x in pcm[i:i + 160:4]) / 40) ** 0.5 for i in range(0, len(pcm) - 159, 160)]
    floor = max(max(level, default=0) * 0.04, 150)
    return [x > floor for x in level]


def tighten(raw, out, words, longest=0.3, margin=0.1):
    """Shortens long pauses and moves the word times accordingly. Only real silence is cut, never on the word times
    alone: they can be 0.1-0.2 s late, and a cut there would eat the first letters of a word."""
    loud = loud_frames(raw)
    if not any(loud):
        raise SystemExit("the voice returned silence")

    def silence(t0, t1):
        best = run = (0, 0)
        for i in range(max(0, int(t0 * 100)), min(len(loud), int(t1 * 100))):
            run = (i + 1, i + 1) if loud[i] else (run[0] or i, i + 1)
            best = max(best, run, key=lambda r: r[1] - r[0])
        return best[0] / 100, best[1] / 100

    start = max(0.0, loud.index(True) / 100 - margin)
    end = (len(loud) - loud[::-1].index(True)) / 100 + 0.12
    pieces, cur = [], []
    for s, e, w in words:
        if cur and s - cur[-1][1] > 0.12:
            a, b = silence((cur[-1][0] + cur[-1][1]) / 2, (s + e) / 2)
            if b - a > longest:
                pieces.append((start, a + margin, cur))
                start, cur, s = b - margin, [], min(b, e)
        cur.append((s, e, w))
    pieces.append((start, end, cur))
    chains, pos, moved = [], 0.0, []
    for k, (a, b, run) in enumerate(pieces):
        pad = GAP if k < len(pieces) - 1 else 0
        chains.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={pad}[s{k}]")
        moved += [(pos + max(0.0, s - a), pos + max(0.05, e - a), w) for s, e, w in run]
        pos += b - a + pad
    chains.append("".join(f"[s{k}]" for k in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1[o]")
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
    own = bool(brand["voicestudio_voice"])
    if own and not studio_running():
        print(f"WARNING: VoiceStudio is not running at {VOICESTUDIO}: this reel uses the edge-tts voice instead. Open the app and run again.")
        own = False
    print(f"voice: VoiceStudio, {brand['voicestudio_voice']}" if own else f"voice: edge-tts, {brand['voice']}")
    for i, sc in enumerate(scenes):
        text, said = sc["say"], spoken(sc["say"], brand)
        raw, wav = work / f"raw{i}", work / f"line{i}.wav"
        timed = studio_line(said, text, brand, raw) if own else asyncio.run(synth(said, brand["voice"], brand["voice_rate"], raw))
        if not timed:
            raise SystemExit(f"scene {i + 1}: the voice returned no words")
        timed, shown = tighten(raw, wav, timed), text.split()
        # back to the original spelling: by position, or by word if the voice merged some
        spelling = dict(zip(said.split(), shown))
        timed = [(a, b, shown[k] if len(shown) == len(timed) else spelling.get(w, w)) for k, (a, b, w) in enumerate(timed)]
        words += [{"t": round(start + 0.1 + a, 3), "e": round(start + 0.1 + b, 3), "w": w, "s": i} for a, b, w in timed]
        lines.append((wav, start))
        lengths.append(round(max(seconds(wav) + PAD, sc.get("min", 0)), 2))
        start += lengths[-1]
    if estimated:
        print("WARNING: VoiceStudio has no speech recognition model: subtitle timing is approximate and misread words are not "
              "spotted. Install Whisper from its Model Catalogue for precise subtitles.")
    inputs = [x for wav, _ in lines for x in ("-i", wav)]
    delays = [f"[{k}:a]adelay={int(s * 1000 + 100)}:all=1[a{k}]" for k, (_, s) in enumerate(lines)]
    mix = "".join(f"[a{k}]" for k in range(len(lines))) + f"amix=inputs={len(lines)}:normalize=0,apad,atrim=0:{start:.2f},loudnorm=I=-16:TP=-1.5[o]"
    ffmpeg(*inputs, "-filter_complex", ";".join([*delays, mix]), "-map", "[o]", "-ar", "48000", work / "voice.wav")
    return lengths, work / "voice.wav", words
