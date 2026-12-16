#!/usr/bin/env python3
"""vv: the command-line tools of the explainer video kit. Claude Code runs these for you; you can run them yourself too.

Needs ffmpeg and whisper-cli (Homebrew) and a whisper model in ~/.whisper (setup.sh installs all three; see SETUP.md).
Standard library only.

API keys live in your Mac's Keychain, never in a file. Copy a key, then run `vv.py set-key` (with --pixabay
or --runway for those services). It is stored as a generic password under one of these service names:
  gemini-api-key    Google AI Studio key: voice, stills, clips, music, reviews, stock picking
  pixabay-api-key   Pixabay key: stock video search (free account)
  runway-api-key    Runway key: the optional seedance and kling clip models
To look at or remove one: Keychain Access app, or `security delete-generic-password -s gemini-api-key`.
If there is no Keychain entry, the Gemini key is read from the GEMINI_API_KEY environment variable.
Commands that call a paid service say so below; local commands cost nothing.

  vv.py setup-check                      are the tools installed?
  vv.py new-project <folder>             make the standard project folders + versions log
  vv.py check-take <take.wav> [--script narration.md]
                                         did the voice say every line? any whine? how loud?
  vv.py clean-take <take.wav> [-o out.wav] [--notch 8120,9070]
                                         remove whine, even out the volume, level to -16 LUFS
  vv.py sentences <take.wav>             where each sentence starts (the cut points)
  vv.py shots <run.mp4>                  every shot in a video (an AI-made run, say): times, how frozen,
                                         contact sheets
  vv.py check-cut <cut.mp4> [--empty 1.5] [--still 8]
                                         empty or black screens and long still holds in a finished cut, with a
                                         frame sheet (a report: fades and planned holds are fine)
  vv.py build <edit.json>                cut the pictures to the voice (+ slow zooms on frozen shots)
  vv.py voice <script.md> -o take.wav [--voice Enzo] [--style friendly] [--line "one sentence"]
                                         voice a script with Google's voice model (paid; key in Keychain:
                                         gemini-api-key); keeps <short pause>-style tags
  vv.py set-key [--pixabay | --runway]   move a Gemini (or Pixabay, or Runway) API key from the clipboard into
                                         your Mac's Keychain
  vv.py join s1.wav s2.wav ... -o take.wav [--gap 0.6]
                                         join section takes with a fixed silence between them
  vv.py words <take.wav> -o words.json   word-by-word start times (best whisper model) for a code-built video
  vv.py slides <deck.html> --code <video code folder>   check the deck, capture every slide state, write
                                         src/states.json and the narration (script.md next to the deck)
  vv.py names <script.md|deck.html>      names, acronyms and odd words the voice may mispronounce
  vv.py pauses <take.wav> --words words.json -o paced.wav [--after 0.5] [--chapter "by default" ...]
                                         longer pauses between sentences, each in a real silence, checked by ear-proxy
  vv.py chapters <cut.mp4> --code <video code folder> [--offset 3.5]   (or --words words.json --chapter "first words" ...)
                                         a clip per chapter as well as the whole cut, each with captions
  vv.py pace <take.wav> --words words.json   words a minute, long pauses, and what to do if it's slow (target
                                         about 185 to 195)
  vv.py trim-pauses <take.wav> -o trimmed.wav [--max 1.0]   shortens every pause longer than --max seconds to --max
  vv.py captions words.json -o cut.srt [--script narration.md] [--audio take.wav] [--embed cut.mp4] [--drawn <code>]
                                         .srt and .vtt captions (42-character lines); --embed adds them to the MP4
                                         as a track viewers switch on
                                         --drawn: also one-phrase captions drawn on the picture (src/captions.json)
  vv.py still "<prompt>" -o pic.png [--aspect 16:9]
                                         one AI still with Google's image model (paid key);
                                         never for anything with numbers or words in it
  vv.py clip <still.png> "<what moves>" -o clip.mp4 [--model omni|seedance|kling] [--seconds 6]
                                         a few seconds of AI video from a still (paid: omni uses the Gemini key,
                                         seedance and kling a Runway key)
  vv.py stock "<what the voice says>" --query "tennis rally" [--query ...] -o clip.mp4 [--seconds 6]
                                         Pixabay stock video (key in Keychain: pixabay-api-key); Gemini (paid key) watches
                                         the candidates against the line, cuts the best stretch, or says none fits
  vv.py review <cut.mp4> --brief brief.md [--with narration.md ...] [-o review.md] [--fps 5]
                                         Gemini (paid key) watches the cut (5 frames/s by default) and listens to its voice track
                                         (sent separately so it's really heard); answers the brief
  vv.py bed "<what the video is about>" -o bed.mp3 [--minutes 3.5]
                                         an instrumental music bed from Google's music model (Lyria 3.5, paid
                                         key; calm, no vocals, no drums); then vv.py music
  vv.py music <cut.mp4> [<track>] -o cut-music.mp4 [--under 24] [--quieter 0:41-1:54 ...] [--between]
                                         lay a music bed under a finished cut: 24 dB under the voice by
                                         loudness (matched a well-mixed reference explainer), steady, faded in and out,
                                         looped with crossfades if short; the cut without music is kept
  vv.py compare <a> <b> [<c> <d>] [-o folder] [--start S --length L] [--ask "Which voice sounds more natural?"]
                                         blind side-by-side test: same stretch, same loudness, letters
                                         in random order, a page to rank them before the reveal

Lessons baked in: zooms use the `perspective` filter, never `zoompan` (shaky);
whisper sometimes skips a chunk, so a missing line gets a second, chunked pass before it's reported.
"""
import argparse, contextlib, difflib, glob, io, json, math, os, re, shlex, shutil, statistics, subprocess, sys, tempfile

WHISPER_MODEL = os.path.expanduser("~/.whisper/ggml-base.en.bin")
TARGET_LUFS = -16.0
FPS = 30
WHINE_DB = 12      # a steady tone this far above its neighbours is a whine; fix it
FAINT_DB = 8       # this far above: mention it, listen before fixing
MAX_SLOW = 1.35    # never slow a shot more than this (warn above 1.25)
ZOOM = 0.05        # 5% push-in / pull-out


# ---------- small helpers ----------

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)

def ff(*args):
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])

def ff_stderr(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out.strip())

def tmpdir():
    return tempfile.mkdtemp(prefix="vv-")

def to16k(src, dst, start=None, length=None):
    pre = (["-ss", str(start)] if start is not None else []) + (["-t", str(length)] if length is not None else [])
    ff(*pre, "-i", src, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", dst)

def loudness(path, af_prefix=""):
    """Two-pass loudnorm measurement; returns the dict ffmpeg prints."""
    af = (af_prefix + "," if af_prefix else "") + f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=7:print_format=json"
    err = ff_stderr("-i", path, "-af", af, "-f", "null", "-")
    return json.loads(err[err.rindex("{"):err.rindex("}") + 1])


# ---------- whisper ----------

def whisper_words(wav16, offset=0.0, model=None):
    """Word-level timings: list of (start, end, word)."""
    d = tmpdir()
    run(["whisper-cli", "-m", model or WHISPER_MODEL, "-f", wav16, "-ml", "1", "-sow", "-oj", "-of", d + "/w"],
        capture_output=True)
    data = json.load(open(d + "/w.json"))
    words = []
    for seg in data["transcription"]:
        t = seg["text"].strip()
        if not t or t.startswith("["):
            continue
        words.append((seg["offsets"]["from"] / 1000 + offset, seg["offsets"]["to"] / 1000 + offset, t))
    shutil.rmtree(d)
    return words

def norm_words(text):
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))

def script_text(path, keep_tags=False, paragraphs=False):
    """Spoken text only. Skips markdown headings, bold heading lines, italic notes (even multi-line ones),
    rules, quotes, comments and [bracketed] notes. keep_tags keeps <short pause>-style voice tags;
    paragraphs keeps paragraph breaks (for voicing)."""
    lines, in_note = [], False
    for line in open(path, encoding="utf-8"):
        s = line.strip()
        if in_note:
            in_note = not s.endswith("_"); continue
        if s.startswith("_"):
            in_note = not (len(s) > 1 and s.endswith("_")); continue
        if not s:
            if paragraphs and lines and lines[-1] != "":
                lines.append("")
            continue
        if s.startswith(("#", ">", "<!--", "---")) or re.fullmatch(r"\*\*.*\*\*", s):
            continue
        lines.append(re.sub(r"\[[^\]]*\]|\*+" if keep_tags else r"\[[^\]]*\]|<[^>]+>|\*+", "", s))
    if paragraphs:
        return "\n\n".join(" ".join(g.split("\n")).strip() for g in "\n".join(lines).split("\n\n") if g.strip())
    return " ".join(l for l in lines if l)

def missing_stretches(script_words, heard_words, min_len=4):
    sm = difflib.SequenceMatcher(a=script_words, b=heard_words, autojunk=False)
    gaps = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("delete", "replace") and i2 - i1 >= min_len and (i2 - i1) > 2 * (j2 - j1):
            gaps.append(" ".join(script_words[i1:i2]))
    matched = sum(b.size for b in sm.get_matching_blocks())
    return gaps, matched / max(1, len(script_words))


def added_stretches(script_words, heard_words, min_len=4):
    """Runs of heard words with no counterpart in the script: a voice model adding or repeating a sentence.
    Dec 1, 2026: a Gemini take added a whole sentence the script didn't have, then repeated a paragraph; the
    missing-words check passed both because nothing was missing."""
    sm = difflib.SequenceMatcher(a=script_words, b=heard_words, autojunk=False)
    extra = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("insert", "replace") and j2 - j1 >= min_len and (j2 - j1) > 2 * (i2 - i1):
            extra.append(" ".join(heard_words[j1:j2]))
    return extra


# ---------- whine detection ----------

def find_tones(wav):
    """Steady tones between 6 and 12 kHz. Returns [(hz, dB-ish above neighbours)], strongest first.
    Reads a spectrogram as a grayscale image: rows are frequencies, columns are time. A tone is a row
    that stays brighter than the rows around it for at least a quarter of the take."""
    d = tmpdir(); pgm = d + "/s.pgm"
    lo, hi, h, w = 6000, 12000, 1200, 400
    ff("-i", wav, "-lavfi", f"aformat=channel_layouts=mono,showspectrumpic=s={w}x{h}:legend=0:fscale=lin:"
       f"start={lo}:stop={hi}:scale=log:color=channel:gain=1,format=gray", "-frames:v", "1", pgm)
    raw = open(pgm, "rb").read(); shutil.rmtree(d)
    parts = raw.split(maxsplit=4); w, h, px = int(parts[1]), int(parts[2]), parts[4]
    rows = [sorted(px[r * w:(r + 1) * w])[int(w * .75)] for r in range(h)]
    hz = lambda r: hi - (r + .5) * (hi - lo) / h
    hits = []
    for r in range(h):
        nb = rows[max(0, r - 60):max(0, r - 12)] + rows[r + 12:r + 60]
        ex = rows[r] - statistics.median(nb)
        if ex > FAINT_DB:
            hits.append((r, ex))
    groups = []
    for r, ex in hits:
        if groups and r - groups[-1][-1][0] <= 3:
            groups[-1].append((r, ex))
        else:
            groups.append([(r, ex)])
    tones = [(round(hz(max(g, key=lambda x: x[1])[0]) / 10) * 10, max(x[1] for x in g)) for g in groups]
    return sorted(tones, key=lambda t: -t[1])


# ---------- commands ----------

def check_models():
    """Warn when a Google model this kit uses has gone (Veo's preview ids vanished on Oct 22 and nothing said so).
    Never fails the check: no key or no network just skips it."""
    try:
        names, tok = [], ""
        while True:
            r = json.load(gapi("/v1beta/models?pageSize=200" + (f"&pageToken={tok}" if tok else ""), timeout=20))
            names += [m["name"].split("/")[1] for m in r.get("models", [])]
            tok = r.get("nextPageToken")
            if not tok:
                break
    except (Exception, SystemExit) as e:
        print(f"skipped  Google model check ({str(e)[:80]})")
        return
    for m in (TTS_MODEL, IMAGE_MODEL, REVIEW_MODEL, PICK_MODEL, CLIP_MODELS["omni"], MUSIC_MODEL):
        print(f"{'ok ' if m in names else 'GONE'}  Google model {m}")
        if m not in names:
            print("       Update it at the top of its command in vv.py; deprecations: ai.google.dev/gemini-api/docs/deprecations")

def cmd_setup_check(a):
    ok = True
    for tool in ("ffmpeg", "ffprobe", "whisper-cli"):
        p = shutil.which(tool)
        print(f"{'ok ' if p else 'MISSING'}  {tool}  {p or ''}")
        ok &= bool(p)
    if shutil.which("ffmpeg"):
        filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        for f in ("perspective", "freezedetect", "loudnorm", "showspectrumpic"):
            has = re.search(rf"\s{f}\s", filters) is not None
            print(f"{'ok ' if has else 'MISSING'}  ffmpeg filter {f}"); ok &= has
    has_model = os.path.exists(WHISPER_MODEL)
    print(f"{'ok ' if has_model else 'MISSING'}  whisper model {WHISPER_MODEL}"); ok &= has_model
    # Needed only for code-built explainers (EXPLAINER-PLAYBOOK.md); not counted as missing.
    big = os.path.exists(os.path.expanduser("~/.whisper/ggml-large-v3-turbo.bin"))
    print(f"{'ok ' if big else 'optional, missing'}  whisper large-v3-turbo (exact word timings for `words`; setup.sh downloads it)")
    node = None
    for n in filter(None, [shutil.which("node"), "/usr/local/bin/node", "/opt/homebrew/bin/node"]):   # also where Homebrew and the nodejs.org installer put it
        try:
            v = subprocess.run([n, "--version"], capture_output=True, text=True, timeout=10)
        except OSError:
            continue
        if v.returncode == 0:
            node = f"{n} {v.stdout.strip()}"; break
    print(f"{'ok ' if node else 'MISSING'}  node (Remotion, needed for videos built in code)  {node or 'none that runs'}")
    check_models()
    if not ok:
        print("\nSomething's missing: run setup.sh in the kit folder (see SETUP.md).")
    elif not node:
        print("\nAll set for voice and slides. Videos built in code also need Node: brew install node, or the installer from nodejs.org.")
    else:
        print("\nAll set.")
    return 0 if ok else 1

def cmd_new_project(a):
    root = a.folder
    for sub in ("sources", "runs", "script", "voice", "cuts", "share"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    log = os.path.join(root, "VIDEO-VERSIONS.md")
    if not os.path.exists(log):
        name = os.path.basename(os.path.abspath(root))
        open(log, "w").write(f"# Video versions: {name}\n\n_One line per version, newest at the top. "
                             "Say what the video is in plain words, not just the filename._\n\n"
                             "| Date | File | What changed, and why | Status |\n|---|---|---|---|\n")
    print("Project ready:", os.path.abspath(root))

def cmd_check_take(a):
    take = a.take; d = tmpdir(); w16 = d + "/t.wav"
    to16k(take, w16)
    dur = duration(take)
    print(f"Take: {os.path.basename(take)}  ({int(dur // 60)}:{dur % 60:04.1f})")

    words = whisper_words(w16)
    heard = norm_words(" ".join(w for _, _, w in words))
    json.dump(words, open(d + "/words.json", "w"))
    if a.script:
        sw = norm_words(script_text(a.script))
        gaps, cover = missing_stretches(sw, heard)
        if gaps:   # whisper sometimes drops a chunk: re-listen in overlapping 45 s pieces before blaming the voice
            extra = []
            t = 0.0
            while t < dur:
                to16k(w16, d + "/c.wav", start=t, length=50)   # slice the clean copy; AI Studio WAVs don't seek
                extra += norm_words(" ".join(x for _, _, x in whisper_words(d + "/c.wav", t)))
                t += 45
            gaps2, cover2 = missing_stretches(sw, extra)
            gaps = [g for g in gaps if g in gaps2] if gaps2 else []
            cover = max(cover, cover2)
        print(f"\nScript match: {cover:.0%} of the script's words heard (whisper mishears some; 90%+ is normal)")
        if gaps:
            print("POSSIBLY NOT SPOKEN (listen to check):")
            for g in gaps:
                print("  -", g)
        else:
            print("Every line was spoken.")
        added = added_stretches(sw, heard)
        print(f"Word count: script {len(sw)}, heard {len(heard)}")
        if added:
            print("ADDED, NOT IN THE SCRIPT (the voice model may have made these up; listen, then re-voice that piece):")
            for g in added:
                print("  +", g)
        else:
            print("Nothing added beyond the script.")
    else:
        print("\nTranscript start:", " ".join(heard[:25]), "...")
        print("Transcript end:  ...", " ".join(heard[-25:]))

    tones = find_tones(take)
    strong = [t for t in tones if t[1] >= WHINE_DB]
    faint = [t for t in tones if t[1] < WHINE_DB]
    print()
    if strong:
        print("WHINE FOUND (steady tones):", ", ".join(f"{hz} Hz" for hz, _ in strong),
              "\n  clean-take removes these automatically.")
    else:
        print("No whine.")
    if faint:
        print("Faint tones, probably fine:", ", ".join(f"{hz} Hz" for hz, _ in faint))

    m = loudness(take)
    first = loudness(take, "atrim=0:60") if dur > 90 else None
    rest = loudness(take, "atrim=60") if dur > 90 else None
    print(f"\nLoudness: {float(m['input_i']):.1f} LUFS (target {TARGET_LUFS:.0f})")
    if first and rest:
        gap = float(rest["input_i"]) - float(first["input_i"])
        if abs(gap) > 1.5:
            print(f"  First minute is {abs(gap):.1f} dB {'quieter' if gap > 0 else 'louder'} than the rest; clean-take evens it out.")
    shutil.rmtree(d)

def cmd_clean_take(a):
    take = a.take
    out = a.output or re.sub(r"\.\w+$", "", take) + "-clean.wav"
    dur = duration(take)
    chain = []
    if a.notch is not None:
        freqs = [float(x) for x in a.notch.split(",") if x.strip()]
    else:
        freqs = [hz for hz, ex in find_tones(take) if ex >= WHINE_DB]
    for f in freqs:   # a wide notch for the tone, a narrow deep one for its core
        chain += [f"equalizer=f={f}:t=h:w=200:g=-30", f"equalizer=f={f}:t=h:w=80:g=-20"]
    if dur > 90:      # Gemini takes sometimes start quieter; ramp the first minute up to match
        first = float(loudness(take, "atrim=0:60")["input_i"])
        rest = float(loudness(take, "atrim=60")["input_i"])
        g = 10 ** ((rest - first) / 20)
        if abs(rest - first) > 1.5:
            chain.append(f"volume='if(lt(t,55),{g:.3f},if(lt(t,65),{g:.3f}-({g:.3f}-1)*(t-55)/10,1))':eval=frame")
    chain.append("acompressor=threshold=-24dB:ratio=2.5:attack=15:release=250")
    pre = ",".join(chain)
    m = loudness(take, pre)
    final = (pre + f",loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
             f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ff("-i", take, "-af", final, "-ar", "48000", "-c:a", "pcm_s16le", out)
    after = loudness(out)
    left = [hz for hz, ex in find_tones(out) if ex >= WHINE_DB]
    print(f"Saved {out}")
    print(f"  whine removed at: {', '.join(f'{f:.0f} Hz' for f in freqs) or 'none needed'}")
    print(f"  loudness now {float(after['input_i']):.1f} LUFS, peak {float(after['input_tp']):.1f} dBTP")
    if left:
        print("  STILL A TONE AT", ", ".join(f"{h} Hz" for h in left), "- listen; try --notch with these added")

def cmd_sentences(a):
    d = tmpdir(); w16 = d + "/t.wav"; to16k(a.take, w16)
    words = whisper_words(w16); shutil.rmtree(d)
    sents, cur = [], []
    for wd in words:
        cur.append(wd)
        if re.search(r"[.?!][\"”']?$", wd[2]):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    rows, prev_end = [], 0.0
    for s in sents:
        start = s[0][0]
        cut = max(prev_end, start - min(0.15, (start - prev_end) / 2))   # just before the first word, inside the pause
        rows.append({"cut": round(cut, 2), "start": round(start, 2), "end": round(s[-1][1], 2),
                     "text": " ".join(w for _, _, w in s).replace(" ,", ",")})
        prev_end = s[-1][1]
    out = a.output or re.sub(r"\.\w+$", "", a.take) + "-sentences.json"
    json.dump(rows, open(out, "w"), indent=1)
    for i, r in enumerate(rows):
        nxt = rows[i + 1]["cut"] if i + 1 < len(rows) else duration(a.take)
        print(f"{i:3d}  {r['cut']:7.2f}  ({nxt - r['cut']:4.1f}s)  {r['text'][:90]}")
    print("\nSaved", out)

def freeze_spans(video):
    err = ff_stderr("-i", video, "-vf", "freezedetect=n=0.003:d=1", "-an", "-f", "null", "-")
    st = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", err)]
    en = [float(x) for x in re.findall(r"freeze_end: ([0-9.]+)", err)]
    if len(en) < len(st):
        en.append(duration(video))
    return list(zip(st, en))

def frozen_share(spans, a, b):
    return sum(max(0, min(b, e) - max(a, s)) for s, e in spans) / max(1e-6, b - a)

def cmd_check_cut(a):
    """Report (never fail) stretches of a finished cut that are empty or black, or that don't move for a long time.
    On the dark template a frame with only the progress strip and a caption counts as black, which is the point:
    one test cut had 3.5 s of a chart title over an empty screen. A negated pass catches empty white
    screens on light looks. Still holds of 2 to 7 s are normal in these explainers (two cuts measured, Nov 29), so
    only holds of --still seconds or more are listed."""
    v = a.cut; dur = duration(v)
    def spans(err, kind):
        st = [float(x) for x in re.findall(kind + r"_start: ?([0-9.]+)", err)]
        en = [float(x) for x in re.findall(kind + r"_end: ?([0-9.]+)", err)]
        return list(zip(st, en + [dur] * (len(st) - len(en))))
    small = ""   # full size: scaling down blurred a title enough to hide an empty screen, and hid small motion
    err = ff_stderr("-i", v, "-vf", small + f"blackdetect=d={a.empty}:pix_th=0.10:pic_th=0.98,"
                    f"freezedetect=n=0.003:d={a.still}", "-an", "-f", "null", "-")
    found = [("empty or black", s, e) for s, e in spans(err, "black")]
    found += [(f"still for {e - s:.1f} s", s, e) for s, e in spans(err, "freeze")]
    err = ff_stderr("-i", v, "-vf", small + f"negate,blackdetect=d={a.empty}:pix_th=0.10:pic_th=0.98",
                    "-an", "-f", "null", "-")
    found += [("empty white", s, e) for s, e in spans(err, "black")]
    found.sort(key=lambda f: f[1])
    mmss = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
    if not found:
        print(f"  nothing flagged in {dur:.0f} s: no empty screen of {a.empty} s or more, no still hold of {a.still} s or more")
        return
    print(f"  {len(found)} stretch(es) to look at (a report, not a failure: fades and planned holds are fine):")
    for i, (what, s, e) in enumerate(found, 1):
        edge = "  (start or end: usually a fade)" if s < 0.6 or e > dur - 0.6 else ""
        print(f"  {i:2d}. {mmss(s)}-{mmss(e)}  {what}{edge}")
    d = tmpdir(); frames = []
    for i, (_, s, e) in enumerate(found):
        f = f"{d}/{i:03d}.jpg"; ff("-ss", f"{(s + e) / 2:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=480:-2", f)
        frames.append(f)
    while len(frames) % 4:
        frames.append(frames[-1].replace(".jpg", "-pad.jpg")); ff("-i", frames[0], "-vf", "drawbox=c=black:t=fill", frames[-1])
    out = a.output or re.sub(r"\.\w+$", "", v) + "-check.jpg"
    ins = [x for f in frames for x in ("-i", f)]
    rows = len(frames) // 4   # every frame is 480 wide; h0 is the first frame's height
    layout = "|".join(f"{c * 480}_{'+'.join(['h0'] * r) or '0'}" for r in range(rows) for c in range(4))
    ff(*ins, "-filter_complex", f"xstack=inputs={len(frames)}:layout={layout}", out)
    shutil.rmtree(d)
    print(f"  frames from the middle of each stretch, in order, 4 to a row: {out}; look at them")

def cmd_shots(a):
    v = a.video; dur = duration(v)
    err = ff_stderr("-i", v, "-vf", "select='gt(scene,0.2)',showinfo", "-an", "-f", "null", "-")
    cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", err)]
    bounds = [0.0] + [c for c in cuts if c > 0.3] + [dur]
    spans = freeze_spans(v)
    outdir = a.output or re.sub(r"\.\w+$", "", v) + "-shots"
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(outdir + "/*.jpg"):
        os.remove(f)
    shots = []
    for i in range(len(bounds) - 1):
        s, e = bounds[i], bounds[i + 1]
        if e - s < 0.2:
            continue
        n = len(shots)
        ff("-ss", f"{(s + e) / 2:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "4",
           f"{outdir}/shot{n:03d}.jpg")
        shots.append({"n": n, "start": round(s, 2), "end": round(e, 2), "len": round(e - s, 2),
                      "frozen": round(frozen_share(spans, s, e), 2)})
    # contact sheets, 4 x 4, in shot order (sheet k holds shots 16k..16k+15, left to right, top to bottom)
    for k in range(0, len(shots), 16):
        ff("-start_number", str(k), "-i", f"{outdir}/shot%03d.jpg", "-frames:v", "1",
           "-vf", "scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2,tile=4x4:padding=6",
           f"{outdir}/sheet{k // 16 + 1}.jpg")
    json.dump(shots, open(outdir + "/shots.json", "w"), indent=1)
    for s in shots:
        print(f"{s['n']:3d}  {s['start']:7.2f}-{s['end']:7.2f}  {s['len']:5.1f}s  frozen {s['frozen']:.0%}")
    print(f"\n{len(shots)} shots. Thumbnails, 4x4 sheets and shots.json in {outdir}")

def load_edit(path):
    """Edit list: {"video","audio","output", "shots": [[out_end, src_start, src_end, note, {opts}], ...],
    optional "end", "fade_out", "zoom": "auto"|"none"}. Paths are relative to the edit list's folder.
    A shot's opts may set "src" (another video or a still image) and "zoom": "in"|"out"|"none"."""
    base = os.path.dirname(os.path.abspath(path))
    e = json.load(open(path))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    for k in ("video", "audio", "output"):
        e[k] = rel(e[k])
    shots = []
    for s in e["shots"]:
        if isinstance(s, dict):
            o = dict(s); oe, a, b, note = o.pop("end"), o.pop("from"), o.pop("to"), o.pop("note", "")
        else:
            oe, a, b = s[:3]; note = s[3] if len(s) > 3 else ""; o = s[4] if len(s) > 4 else {}
        if "src" in o:
            o["src"] = rel(o["src"])
        shots.append((float(oe), float(a), float(b), note, o))
    e["shots"] = shots
    return e

def zoom_filter(n_frames, zin):
    Z = f"(1+{ZOOM}*in/{n_frames})" if zin else f"({1 + ZOOM}-{ZOOM}*in/{n_frames})"
    x0, x1, y0, y1 = f"W/2-W/(2*{Z})", f"W/2+W/(2*{Z})", f"H/2-H/(2*{Z})", f"H/2+H/(2*{Z})"
    return (f"perspective=x0='{x0}':y0='{y0}':x1='{x1}':y1='{y0}':x2='{x0}':y2='{y1}':x3='{x1}':y3='{y1}'"
            ":interpolation=cubic:sense=source:eval=frame")

def cmd_build(a):
    e = load_edit(a.edit)
    end = float(e.get("end") or duration(e["audio"]))
    fade = float(e.get("fade_out", 1.0))
    auto_zoom = e.get("zoom", "auto") == "auto"
    d = tmpdir(); listing = []; prev = 0.0; zoomed = 0; warnings = []
    size = None
    for i, (oe, sa, sb, note, o) in enumerate(e["shots"]):
        src = o.get("src", e["video"])
        dur_out = oe - prev
        if dur_out <= 0:
            sys.exit(f"Shot {i} ({note}): its end {oe} isn't after the previous shot's end {prev}")
        still = src.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        if still:
            inp = ["-loop", "1", "-t", f"{dur_out:.3f}", "-i", src]; speed = 1.0
        else:
            if dur_out < sb - sa:
                sb = sa + dur_out
            speed = dur_out / (sb - sa)
            if speed > MAX_SLOW:
                sys.exit(f"Shot {i} ({note}): needs slowing {speed:.2f}x; max is {MAX_SLOW}. Use a longer stretch.")
            if speed > 1.25:
                warnings.append(f"shot {i} ({note}) slowed {speed:.2f}x")
            inp = ["-ss", str(sa), "-t", f"{sb - sa:.3f}", "-i", src]
        if size is None:
            out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                  "stream=width,height", "-of", "csv=p=0", e["video"]], capture_output=True, text=True).stdout
            size = out.strip().split(",")[:2]
        vf = f"setpts=PTS*{speed:.5f},fps={FPS},scale={size[0]}:{size[1]}:force_original_aspect_ratio=decrease," \
             f"pad={size[0]}:{size[1]}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        seg = f"{d}/{i:03d}.mp4"
        ff(*inp, "-an", "-vf", vf + ",format=yuv420p", "-t", f"{dur_out:.3f}", "-c:v", "libx264", "-crf", "16", seg)
        want = o.get("zoom")
        if want is None and auto_zoom:
            want = "auto"
        if want in ("in", "out") or (want == "auto" and frozen_share(freeze_spans(seg), 0, dur_out) > 0.5):
            zin = want == "in" or (want == "auto" and zoomed % 2 == 0)
            z = f"{d}/{i:03d}z.mp4"
            ff("-i", seg, "-vf", zoom_filter(round(dur_out * FPS), zin) + ",format=yuv420p",
               "-c:v", "libx264", "-crf", "16", z)
            seg = z; zoomed += 1
        listing.append("file '" + seg.replace("'", "'\\''") + "'")
        prev = oe
    open(d + "/list.txt", "w").write("\n".join(listing))
    os.makedirs(os.path.dirname(e["output"]), exist_ok=True)
    vf = f"fade=t=out:st={end - fade:.3f}:d={fade}" if fade > 0 else "null"
    ff("-f", "concat", "-safe", "0", "-i", d + "/list.txt", "-i", e["audio"], "-map", "0:v", "-map", "1:a",
       "-vf", vf, "-af", "apad", "-t", f"{end:.3f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
       e["output"])
    shutil.rmtree(d)
    print(f"Saved {e['output']}")
    print(f"  {len(e['shots'])} shots, {zoomed} with a slow zoom, {end:.1f} s")
    if prev < end - 0.05:
        print(f"  NOTE: shots end at {prev:.1f} s but the video runs to {end:.1f} s; the last frame holds.")
    for w in warnings:
        print("  note:", w)


# ---------- voice a script with Google's voice model (Gemini API) ----------

TTS_MODEL = "gemini-3.8-flash-tts"

def gemini_key():
    # Keychain first, then the environment: a GEMINI_API_KEY set by some other tool could bill a different account.
    r = subprocess.run(["security", "find-generic-password", "-s", "gemini-api-key", "-w"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    k = os.environ.get("GEMINI_API_KEY")
    if k:
        print("  note: using GEMINI_API_KEY from the environment, not the Keychain key")
        return k
    sys.exit("No Gemini API key: run vv.py set-key (see README).")

def tts(text, voice, style, out):
    import base64, urllib.request, urllib.error
    part = {"type": "text", "text": text}
    if style:
        part["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = {"model": TTS_MODEL, "input": [{"type": "user_input", "content": [part]}],
            "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": voice}]}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": gemini_key()})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        sys.exit(f"Google said no (HTTP {e.code}): {e.read().decode()[:500]}")
    audio = [c for s in r.get("steps", []) for c in s.get("content", []) if c.get("type") == "audio"]
    if not audio:
        sys.exit("No audio came back: " + json.dumps(r)[:500])
    data = base64.b64decode(audio[0]["data"])
    if "wav" in audio[0].get("mime_type", ""):
        open(out, "wb").write(data)
    else:  # raw 16-bit PCM
        rate = int(re.search(r"rate=(\d+)", audio[0]["mime_type"]).group(1)) if "rate=" in audio[0]["mime_type"] else 24000
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1",
             "-i", "-", out], input=data)
    return r.get("usage", {}).get("total_output_tokens")

def cmd_set_key(a):
    """Copy the key (Gemini: AI Studio, API Keys page, copy icon; Pixabay: pixabay.com/api/docs/ when logged in),
    then run this. The key never touches a file. Keys live in each Mac's Keychain, so a new Mac needs this once."""
    service = "pixabay-api-key" if a.pixabay else "runway-api-key" if a.runway else "gemini-api-key"
    key = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
    if not re.fullmatch(r"\S{20,200}", key):
        sys.exit(f"The clipboard doesn't look like a key (length {len(key)}). Copy it again.")
    subprocess.run(["security", "add-generic-password", "-a", os.environ.get("USER", ""), "-s", service,
                    "-w", key, "-U"], check=True)
    subprocess.run(["pbcopy"], input="", text=True)
    print(f"Key stored in Keychain as {service} (starts {key[:3]}..., {len(key)} characters). Clipboard cleared.")

def cmd_voice(a):
    if a.line:
        text = a.line
    elif a.script:
        text = script_text(a.script, keep_tags=True, paragraphs=True)
    else:
        sys.exit("Give a script file or --line \"text\".")
    out = a.output or (os.path.splitext(a.script)[0] + f"-{a.voice.lower()}-api.wav" if a.script else "line.wav")
    words = len(re.sub(r"<[^>]+>", "", text).split())
    print(f"Voicing {words} words with {a.voice}" + (f" ({a.style})" if a.style else "") + " ...")
    tokens = tts(text, a.voice, a.style, out)
    d = duration(out)
    print(f"  saved {out}  ({d:.1f} s, {tokens} audio tokens)")
    wpm = words / max(1, d) * 60
    if words >= 40 and wpm < 140:   # Oct 27: 3 of 14 section takes came back ~100 s for ~190 words (about 110 wpm)
        print(f"  WARNING: {wpm:.0f} words a minute; this take is probably broken (long silences or repeats). Voice it again.")
    print("  next: vv.py check-take", out, ("--script " + a.script) if a.script else "")


# ---------- code-built videos: word timings, AI stills, Gemini review ----------

BEST_WHISPER = os.path.expanduser("~/.whisper/ggml-large-v3-turbo.bin")
IMAGE_MODEL = "gemini-nano-banana-2.1"
REVIEW_MODEL = "gemini-4-carbon"   # Argon retired Dec 15, 2026; calls to it go to Carbon
GAPI = "https://generativelanguage.googleapis.com"

def cmd_join(a):
    """Section takes -> one take, each section converted to the first one's sample rate, `gap` seconds of silence between."""
    d = tmpdir()
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                           "-of", "csv=p=0", a.sections[0]], capture_output=True, text=True).stdout.strip()
    ff("-f", "lavfi", "-i", f"anullsrc=r={rate}:cl=mono", "-t", str(a.gap), "-c:a", "pcm_s16le", d + "/gap.wav")
    lines = []
    for i, s in enumerate(a.sections):
        ff("-i", s, "-ac", "1", "-ar", rate, "-c:a", "pcm_s16le", f"{d}/s{i}.wav")
        lines += ([f"file '{d}/gap.wav'"] if i else []) + [f"file '{d}/s{i}.wav'"]
    open(d + "/list.txt", "w").write("\n".join(lines) + "\n")
    ff("-f", "concat", "-safe", "0", "-i", d + "/list.txt", "-c:a", "pcm_s16le", a.output)
    shutil.rmtree(d)
    print(f"  {len(a.sections)} sections -> {a.output} ({duration(a.output):.1f} s); next: vv.py clean-take, then check-take")

def cmd_words(a):
    """words.json for the Remotion template: [[start_seconds, "word"], ...]. The video's at("phrase") cues read it."""
    model = BEST_WHISPER if os.path.exists(BEST_WHISPER) else WHISPER_MODEL
    if model != BEST_WHISPER:
        print("  note: large-v3-turbo model not found; using", model, "(timings are rougher)")
    d = tmpdir(); w16 = d + "/t.wav"; to16k(a.take, w16)
    words = [[round(s, 2), w] for s, _, w in whisper_words(w16, model=model)]
    # Whisper sometimes drops a stretch (Oct 22: the last 2.4 s, so the final cue was "not found"). Find gaps between
    # words (and after the last one) that still have speech in them, transcribe just those stretches, and fill them in.
    dur = duration(w16)
    err = ff_stderr("-i", w16, "-af", "silencedetect=noise=-40dB:d=0.3", "-f", "null", "-")
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)],
                   [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)] + [dur]))
    def speech_in(a0, b0):
        quiet = sum(max(0, min(b0, e) - max(a0, st)) for st, e in sil)
        return (b0 - a0) - quiet
    starts = [t for t, _ in words] + [dur]
    for k in range(len(starts) - 1, -1, -1):
        a0 = starts[k - 1] + 0.6 if k else 0.0
        b0 = starts[k]
        if b0 - a0 > 1.5 and speech_in(a0, b0) > 0.8:
            seg = d + f"/gap{k}.wav"
            ff("-ss", f"{max(0, a0 - 0.3):.2f}", "-to", f"{b0:.2f}", "-i", w16, seg)
            prev = starts[k - 1] if k else -1.0   # skip a re-heard copy of the word before the gap
            extra = [[round(s, 2), w] for s, _, w in whisper_words(seg, offset=max(0, a0 - 0.3), model=model) if prev + 0.3 < s < b0]
            if extra:
                print(f"  filled a gap the first pass skipped: {a0:.1f}-{b0:.1f} s, {len(extra)} words ({' '.join(w for _, w in extra[:6])}...)")
                words[k:k] = extra
    # Whisper drifts late before a long pause: the last words of a section land 0.5-1 s late or inside the pause (seen on
    # five section ends in one video; the worst put "logged" 1.2 s late, so its card appeared as the scene cut away).
    # Re-time the 6 s before every long pause from a short transcription of just that stretch. Times change only for
    # words both passes heard; no word is added or removed.
    import difflib
    retimed = 0
    for st, e in sil:
        if e - st < 0.9 or st < 3:
            continue
        a0 = max(0.0, st - 6.0)
        seg = d + f"/end{int(st * 100)}.wav"
        ff("-ss", f"{a0:.2f}", "-to", f"{st + 0.15:.2f}", "-i", w16, seg)
        new = [(s, w) for s, _, w in whisper_words(seg, offset=a0, model=model) if s >= a0 + 0.8]
        idx = [k for k, (t, _) in enumerate(words) if a0 + 0.8 <= t < e - 0.05]
        sm = difflib.SequenceMatcher(None, [re.sub(r"[^a-z0-9']", "", words[k][1].lower()) for k in idx],
                                     [re.sub(r"[^a-z0-9']", "", w.lower()) for _, w in new], autojunk=False)
        # Only ever earlier (the drift is late), and not where the short pass put a word on the same time as the one
        # before it: it can bunch words onto one time (tested: three words of one sentence all landed on the same time), which is worse than late.
        for blk in sm.get_matching_blocks():
            for j in range(blk.size):
                k, t = idx[blk.a + j], round(new[blk.b + j][0], 2)
                bunched = j > 0 and t <= round(new[blk.b + j - 1][0], 2)
                if t <= words[k][0] - 0.15 and not bunched:
                    words[k][0] = t; retimed += 1
    if retimed:
        print(f"  re-timed {retimed} word(s) before long pauses (whisper drifts late at section ends)")
    # Whisper can place the first words after a long pause inside the pause (Oct 28: "The first of two" at 32.2 s,
    # the voice at 34.6 s, so the next scene would have cut in during a music break). Move them to where speech resumes.
    moved = 0
    for st, e in sil:
        if e - st < 0.9:
            continue
        for wd in words:
            if st + 0.05 < wd[0] < e - 0.05:
                wd[0] = round(e, 2); moved += 1
    for k in range(1, len(words)):   # keep the order: a moved word never jumps past the next one
        if words[k][0] < words[k - 1][0]:
            words[k][0] = words[k - 1][0]
    if moved:
        print(f"  moved {moved} word(s) whisper placed inside a pause to where the voice starts again")
    shutil.rmtree(d)
    out = a.output or "words.json"
    json.dump(words, open(out, "w"))
    print(f"  {len(words)} words, last at {words[-1][0]:.2f} s; take is {duration(a.take):.2f} s -> {out}")
    # Drawn-on captions belong to one take. A copied template still holds the sample's captions, and they showed on a
    # new video (Dec 5 test). New word times make any old ones wrong, so clear them; `captions --drawn` makes new ones.
    cap = os.path.join(os.path.dirname(os.path.abspath(out)), "captions.json")
    if os.path.exists(cap):
        try:
            old = json.load(open(cap))
        except (OSError, ValueError):
            old = None
        if old != []:
            json.dump([], open(cap, "w"))
            print(f"  cleared {cap} (drawn-on captions from an earlier take or the template's sample);"
                  " for drawn-on captions run `vv.py captions ... --drawn <code folder>` again")

class GoogleError(Exception):
    pass

def gapi(path, body=None, method=None, data=None, headers=None, timeout=900):
    """One Gemini API call. Busy or rate-limited (429/500/503): waits and tries again, up to 4 times."""
    import time, urllib.request, urllib.error
    h = {"x-goog-api-key": gemini_key(), **(headers or {})}
    if body is not None:
        data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    url = path if path.startswith("http") else GAPI + path
    for wait in (30, 60, 120, None):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=timeout)
        except urllib.error.HTTPError as e:
            msg = f"Google said no (HTTP {e.code}): {e.read().decode()[:500]}"
            if e.code == 402:   # Oct 2026: a key's prepaid credit ran out mid-project
                sys.exit("The Gemini key's prepaid credit has run out (HTTP 402). Top it up on the Billing page of your "
                         "Google AI Studio project. Until then: voice and stills wait; reviews fall back to a Claude frame "
                         "review and your own ear.")
            if e.code not in (429, 500, 503) or wait is None:
                raise GoogleError(msg)
            print(f"  Google is busy (HTTP {e.code}); trying again in {wait} s")
            time.sleep(wait)

def upload(path, mime):
    """Files API upload; waits until Google has processed it."""
    import time
    n = os.path.getsize(path)
    r = gapi("/upload/v1beta/files", {"file": {"display_name": os.path.basename(path)}}, method="POST", headers={
        "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(n), "X-Goog-Upload-Header-Content-Type": mime})
    url = r.headers["x-goog-upload-url"]
    f = json.load(gapi(url, method="POST", data=open(path, "rb").read(), headers={
        "Content-Length": str(n), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}))["file"]
    while f.get("state") != "ACTIVE":
        if f.get("state") == "FAILED":
            sys.exit("Google couldn't process " + path)
        time.sleep(4); f = json.load(gapi("/v1beta/" + f["name"]))
    return f

def cmd_still(a):
    import base64
    parts = []
    for path in a.edit or []:   # one picture to change, or several references ("Use Image 1 for...")
        mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
        parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}})
    parts.append({"text": a.prompt})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": a.aspect, "imageSize": a.size}}}
    try:
        r = json.load(gapi(f"/v1beta/models/{IMAGE_MODEL}:generateContent", body, timeout=180))
    except GoogleError as e:
        sys.exit(str(e))
    for part in r["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            open(a.output, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            print("  saved", a.output, "- look at it before using it (text, hands, faces, logos)")
            return
    sys.exit("No picture came back: " + json.dumps(r)[:400])

CLIP_MODELS = {"omni": "gemini-omni-1.2-flash", "seedance": "seedance2_5", "kling": "kling_4"}
RUNWAY_MODELS = ("seedance2_5", "kling_4")   # sold through Runway's API; dollars per second at 1080p, Oct 31, 2026
RUNWAY_PRICE = {"seedance2_5": 0.68, "kling_4": 0.188}
MUSIC_MODEL = "lyria-3.5"

def runway_clip(model, path, prompt, seconds, draft):
    """Seedance and Kling through Runway's API. A refused clip is billed like a finished one (Runway's moderation
    page), so try one take before a batch. Field names from Runway's Python SDK types, Oct 31, 2026."""
    import base64, time, urllib.request, urllib.error
    r = subprocess.run(["security", "find-generic-password", "-s", "runway-api-key", "-w"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit("No Runway key: copy it, then run vv.py set-key --runway.")
    head = {"Authorization": "Bearer " + r.stdout.strip(), "X-Runway-Version": "2024-11-06",
            "Content-Type": "application/json", "User-Agent": "vv-video-kit/1.0"}
    def call(p, body=None):
        req = urllib.request.Request("https://api.dev.runwayml.com/v1" + p, headers=head,
                                     data=json.dumps(body).encode() if body else None)
        try:
            return json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            sys.exit(f"Runway said no (HTTP {e.code}): {e.read().decode()[:500]}")
    d = tmpdir(); jpg = d + "/in.jpg"   # a data URI is capped at 5 MB once encoded, about 3.3 MB of file
    ff("-i", path, "-vf", "scale=1920:1080", "-q:v", "3", jpg)
    uri = "data:image/jpeg;base64," + base64.b64encode(open(jpg, "rb").read()).decode()
    body = {"model": model, "promptText": prompt, "duration": seconds}
    if model == "seedance2_5":
        body.update(promptImage=[{"uri": uri, "position": "first"}], audio=False,
                    ratio="854:480" if draft else "1920:1080")
        if draft:
            body["draft"] = True
    else:
        body.update(promptImage=uri, ratio="auto_1080p")
    print(f"  about ${RUNWAY_PRICE[model] * seconds:.2f} at full 1080p" + (" (draft: less)" if draft else ""))
    task = call("/image_to_video", body)
    while True:
        time.sleep(10); t = call("/tasks/" + task["id"])
        if t.get("status") == "SUCCEEDED":
            break
        if t.get("status") in ("FAILED", "CANCELLED"):
            sys.exit(f"Runway couldn't make it, and a moderated request is still charged: {t.get('failureCode')} {t.get('failure')}")
    print("  Runway task", task["id"], "(a Seedance draft can be upscaled with this id for 7 days)")
    data = urllib.request.urlopen(urllib.request.Request(t["output"][0], headers={"User-Agent": "vv-video-kit/1.0"})).read()
    shutil.rmtree(d)
    return data

def cmd_clip(a):
    """A few seconds of AI video from a still (first frame) and a prompt. Silent copy; look at it before use."""
    import base64, time
    if a.model.startswith("veo"):
        sys.exit("Veo's preview models left the Gemini API on Oct 22, 2026. Use omni, seedance or kling.")
    model = CLIP_MODELS.get(a.model, a.model)
    img = base64.b64encode(open(a.image, "rb").read()).decode()
    mime = "image/png" if a.image.lower().endswith(".png") else "image/jpeg"
    t0 = time.time()
    try:
        if model in RUNWAY_MODELS:
            data = runway_clip(model, a.image, a.prompt, a.seconds, a.draft)
        elif model.startswith("gemini-omni"):   # Omni only takes the Interactions API; length is asked for in words
            body = {"model": model, "input": [{"type": "user_input", "content": [
                        {"type": "image", "data": img, "mime_type": mime},
                        {"type": "text", "text": f"Animate this picture as a {a.seconds}-second video. {a.prompt}"}]}],
                    "response_format": {"type": "video", "resolution": a.resolution}}
            r = json.load(gapi("/v1beta/interactions", body))
            while r.get("status") in ("in_progress", "queued", "running") and r.get("id"):
                time.sleep(10); r = json.load(gapi(f"/v1beta/interactions/{r['id']}"))
            vids = [c for s in r.get("steps", []) for c in s.get("content", []) if c.get("type") == "video"]
            if not vids:
                sys.exit("No video came back: " + json.dumps(r)[:400])
            v = vids[0]
            data = base64.b64decode(v["data"]) if v.get("data") else gapi(v.get("uri") or v["file_uri"]).read()
        else:
            sys.exit(f"Unknown clip model {a.model}: use omni, seedance or kling.")
    except GoogleError as e:
        sys.exit(str(e))
    d = tmpdir(); raw = d + "/raw.mp4"; open(raw, "wb").write(data)
    ff("-i", raw, "-an", "-c:v", "copy", a.output)   # the models add sound; explainers use the narration only
    ff("-sseof", "-0.1", "-i", raw, "-frames:v", "1", "-q:v", "2", os.path.splitext(a.output)[0] + "-end.jpg")
    shutil.rmtree(d)
    print(f"  saved {a.output} ({duration(a.output):.1f} s, {model}, {time.time() - t0:.0f} s) and its last frame"
          " as -end.jpg; look at it before use (added people, physics, text)")

# ---------- stock footage: Pixabay search + Gemini picks the clip that fits the line ----------

PICK_MODEL = "gemini-3.8-flash"
PIXABAY_CACHE = os.path.expanduser("~/.cache/vv-pixabay")   # Pixabay's terms: cache each search for 24 hours
UA = {"User-Agent": "vv-video-kit/1.0"}   # Pixabay refuses Python's default user agent (HTTP 403)

def pixabay_key():
    r = subprocess.run(["security", "find-generic-password", "-s", "pixabay-api-key", "-w"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit("No Pixabay key in Keychain (pixabay-api-key). Log in at pixabay.com/api/docs/ to see it.")
    return r.stdout.strip()

def pixabay_videos(query, key):
    import hashlib, time, urllib.parse, urllib.request
    os.makedirs(PIXABAY_CACHE, exist_ok=True)
    cache = os.path.join(PIXABAY_CACHE, hashlib.sha1(query.lower().encode()).hexdigest() + ".json")
    if os.path.exists(cache) and time.time() - os.path.getmtime(cache) < 24 * 3600:
        return json.load(open(cache))
    q = urllib.parse.urlencode({"key": key, "q": query[:100], "video_type": "film", "safesearch": "true",
                                "min_width": 1280, "per_page": 12})
    req = urllib.request.Request("https://pixabay.com/api/videos/?" + q, headers=UA)
    hits = json.load(urllib.request.urlopen(req, timeout=60)).get("hits", [])
    json.dump(hits, open(cache, "w"))
    return hits

def fetch(url, dst):
    import urllib.request
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, open(dst, "wb") as f:
        shutil.copyfileobj(r, f)

def cmd_stock(a):
    """Search Pixabay for each --query, let Gemini watch the candidates against the narration line, cut the best one.
    If nothing fits well enough, say so and cut nothing: a loosely related clip distracts more than it helps."""
    import base64
    key = pixabay_key()
    seen, cands = set(), []
    for q in a.query:
        for h in pixabay_videos(q, key):
            if h["id"] in seen or "ai generated" in h.get("tags", "").lower():
                continue   # explainers want real footage; AI-made stock reads as fake next to it
            seen.add(h["id"]); cands.append(h)
    if not cands:
        sys.exit("Pixabay found nothing for those searches; try plainer words (what's in the shot, not the idea).")
    # Pixabay matches words, not meaning ("tennis rally" also finds car rallies), so a quick text pass on the
    # tags picks which clips are worth downloading and watching.
    listing = "\n".join(f"{h['id']}: {h['tags']}" for h in cands)
    screen = {"contents": [{"parts": [{"text": f"A narrated video needs a stock clip while the narrator says: "
              f"\"{a.line}\"\n\nThese are Pixabay clips (id: tags). Return JSON: a list of the ids (numbers) whose "
              f"tags suggest the clip could show what is being said, best first, at most {a.candidates}. "
              f"Leave out clips that only share a word with a different meaning.\n\n{listing}"}]}],
              "generationConfig": {"responseMimeType": "application/json"}}
    try:
        r = json.load(gapi(f"/v1beta/models/{PICK_MODEL}:generateContent", screen, timeout=120))
        keep = [int(i) for i in json.loads("".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]))]
        byid0 = {h["id"]: h for h in cands}
        screened = [byid0[i] for i in keep if i in byid0]
    except (GoogleError, ValueError, TypeError, KeyError) as e:
        print("  note: tag screen failed, watching clips in search order:", str(e)[:200]); screened = cands
    if not screened:
        sys.exit(f"None of the {len(cands)} clips' tags match the line; try other searches (what's in the shot).")
    print(f"  {len(cands)} clips found; {len(screened)} look relevant from their tags")
    cands = screened
    d = tmpdir(); parts, sent, budget = [], [], 14 * 1024 * 1024
    for h in cands:
        if len(sent) >= a.candidates:
            break
        p = f"{d}/{h['id']}.mp4"; fetch(h["videos"]["tiny"]["url"], p)
        if os.path.getsize(p) > budget:
            continue
        budget -= os.path.getsize(p); sent.append(h)
        parts += [{"text": f"Candidate {h['id']} ({h['duration']} s, Pixabay tags: {h['tags']}):"},
                  {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(open(p, "rb").read()).decode()},
                   "videoMetadata": {"fps": 2}}]
    print(f"  Gemini is watching {len(sent)} of them ...")
    ask = (f"These are stock clips for a narrated explainer video. One of them may play for {a.seconds} seconds, "
           f"full screen, while the narrator says:\n\n\"{a.line}\"\n\n"
           + (f"About the video: {a.context}\n\n" if a.context else "")
           + "For each candidate, judge whether its best stretch of that length would help the viewer follow what is "
             "being said at that moment, or distract them. Score fit 0-10: 9-10 the picture shows what is being said; "
             "7-8 clearly related, nobody would wonder why it's there; 4-6 loosely related, a viewer might wonder; "
             "0-3 off topic or distracting. Mark down for: on-screen text, logos or brands, people looking into the "
             "camera, a setting that contradicts the narration, an obviously staged or AI look, fast cuts inside the "
             "clip. Pick the start second of the best stretch. Return JSON: a list of objects with keys id (number), "
             "fit (number), start (seconds, number), why (one short sentence), problems (short text or empty).")
    body = {"contents": [{"parts": parts + [{"text": ask}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    try:
        r = json.load(gapi(f"/v1beta/models/{PICK_MODEL}:generateContent", body, timeout=600))
    except GoogleError as e:
        sys.exit(str(e))
    picks = json.loads("".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]))
    picks.sort(key=lambda x: -x.get("fit", 0))
    byid = {h["id"]: h for h in sent}
    report = os.path.splitext(a.output)[0] + "-candidates.md"
    rows = [f"# Stock candidates for: \"{a.line}\"\n", f"Searches: {', '.join(a.query)}. Judged by {PICK_MODEL}. "
            f"Bar to use one: fit {a.min_fit}+.\n", "| Fit | Start | Clip | Why | Problems |", "|---|---|---|---|---|"]
    for x in picks:
        h = byid.get(x.get("id"))
        if h:
            rows.append(f"| {x['fit']} | {x.get('start', 0)} s | [{h['id']}]({h['pageURL']}) by {h['user']} | "
                        f"{x.get('why', '')} | {x.get('problems', '')} |")
    open(report, "w").write("\n".join(rows) + "\n")
    best = next((x for x in picks if x.get("id") in byid), None)
    if not best or best.get("fit", 0) < a.min_fit:
        shutil.rmtree(d)
        print(f"  No clip fits well enough (best {best.get('fit') if best else '-'}/10, bar {a.min_fit}). "
              f"Nothing cut. If the line names nothing you can see, use a built graphic or keep the current picture; "
              f"otherwise try other searches or an AI clip. Scores: {report}")
        return
    h = byid[best["id"]]
    v = h["videos"]["large"] if h["videos"]["large"]["url"] and h["videos"]["large"]["width"] <= 2560 else h["videos"]["medium"]
    src = f"{d}/full.mp4"; fetch(v["url"], src)
    start = max(0.0, min(float(best.get("start", 0)), h["duration"] - a.seconds))
    ff("-ss", f"{start:.2f}", "-i", src, "-t", str(a.seconds), "-an", "-vf", "scale=1920:-2", "-c:v", "libx264",
       "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.output)
    ff("-sseof", "-0.1", "-i", a.output, "-frames:v", "1", "-q:v", "2", os.path.splitext(a.output)[0] + "-end.jpg")
    shutil.rmtree(d)
    verdict = "strong fit" if best["fit"] >= 9 else "good fit; still look at it with the voice"
    print(f"  saved {a.output} ({duration(a.output):.1f} s from {start:.1f} s of Pixabay {h['id']} by {h['user']}, "
          f"fit {best['fit']}/10, {verdict}: {best.get('why', '')})")
    print(f"  and its last frame as -end.jpg; all scores: {report}. Look at it before use.")

def cmd_review(a):
    """Upload the cut and its voice track, ask the brief, save the answer, delete the uploads."""
    if not 0 < a.fps <= 24:
        sys.exit("--fps must be more than 0 and at most 24 (Google's limit)")
    d = tmpdir(); mp3 = d + "/voice.mp3"
    ff("-i", a.cut, "-vn", "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "96k", mp3)
    print("  uploading the cut and its voice track to Google ...")
    v, s = upload(a.cut, "video/mp4"), upload(mp3, "audio/mpeg")
    text = open(a.brief).read() + "".join(f"\n\n===== {os.path.basename(p)} =====\n" + open(p).read() for p in a.with_ or [])
    text = ("You get two files: the video, and its voice track on its own (the same sound as the video). "
            "Watch the video and listen to the voice track.\n\n" + text)
    body = {"contents": [{"parts": [{"fileData": {"mimeType": "video/mp4", "fileUri": v["uri"]}, "videoMetadata": {"fps": a.fps}},
                                    {"fileData": {"mimeType": "audio/mpeg", "fileUri": s["uri"]}}, {"text": text}]}]}
    print("  asking", a.model, "(a 5-minute cut takes a few minutes) ...")
    try:
        r = json.load(gapi(f"/v1beta/models/{a.model}:generateContent", body))
    except GoogleError as e:
        for f in (v, s):
            gapi("/v1beta/" + f["name"], method="DELETE")
        sys.exit(f"{e}\n  (uploads deleted)")
    answer = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
    out = a.output or os.path.splitext(a.cut)[0] + "-review-gemini.md"
    open(out, "w").write(f"# Gemini review of {os.path.basename(a.cut)} ({a.model}, video at {a.fps:g} fps + voice track)\n\n" + answer)
    for f in (v, s):
        gapi("/v1beta/" + f["name"], method="DELETE")
    shutil.rmtree(d)
    u = r.get("usageMetadata", {})
    print(f"  saved {out}  (tokens in {u.get('promptTokenCount')}, out {u.get('candidatesTokenCount')}); uploads deleted")


# ---------- music bed (for videos watched on people's own screens; none when a video plays in a live talk) ----------

def secs(t):
    """'1:54' or '114' -> seconds."""
    m, _, sec = t.rpartition(":")
    return (int(m) * 60 if m else 0) + float(sec)

# Default instruments for a new bed. This sound ranked first of four in a blind test (Nov 2026); a piano bed ranked low.
DEFAULT_SOUND = ("Modern minimal electronic: a soft analog-synth arpeggio, airy pads and a subtle sub bass, "
                 "no piano, no acoustic guitar")

def cmd_bed(a):
    """One instrumental bed from Lyria 3.5 (Oct 28 test: 175 s, 44.1 kHz stereo MP3, no vocals)."""
    # --upbeat: the light, effortless feel of tech-company product videos, not a calm bed: upbeat but never overbearing
    mood = ("A light, upbeat, effortless background track, optimistic and modern but never overbearing, to sit under"
            if a.upbeat else "A calm background music bed to sit quietly under")
    pace = ("medium-up tempo around 110 to 120 BPM with a soft, steady beat (rounded kick, light shaker or hi-hat, nothing "
            "sharp or punchy)" if a.upbeat else "slow to medium tempo, no drums or only a very soft pulse")
    prompt = (f"Instrumental only, no vocals. {mood} a spoken explainer about "
              f"{a.about}. {a.sound or DEFAULT_SOUND}, {pace}, "
              "no sharp transients, no melody hooks that grab attention. Steady energy "
              f"throughout with gentle variation so it doesn't feel like a short loop. About {a.minutes:g} minutes.")
    if a.style:
        prompt += " " + a.style
    r = json.load(gapi(f"/v1beta/models/{a.model}:generateContent", {"contents": [{"parts": [{"text": prompt}]}]}))
    parts = [p for c in r.get("candidates", []) for p in c["content"]["parts"] if "inlineData" in p]
    if not parts:
        sys.exit("No audio came back: " + json.dumps(r)[:400])
    import base64
    open(a.output, "wb").write(base64.b64decode(parts[0]["inlineData"]["data"]))
    print(f"  saved {a.output} ({duration(a.output):.0f} s). Next: vv.py music <cut.mp4> {a.output} -o <cut>-music.mp4")

def speech_gaps(path, min_gap):
    """Stretches of at least min_gap seconds with no voice (the cut before music): [(start, end), ...]."""
    err = ff_stderr("-i", path, "-af", f"silencedetect=noise=-40dB:d={min_gap}", "-f", "null", "-")
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    length = duration(path)
    return [(st, ends[i] if i < len(ends) else length) for i, st in enumerate(starts)]

DEFAULT_BED = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "music", "default-bed.mp3")   # optional: save a bed you like here to make it the default

def cmd_music(a):
    """Mix a music bed under a finished cut at a fixed distance below the voice."""
    if not a.track:
        # the standard bed, if you saved one in the kit's music folder
        a.track = DEFAULT_BED
        if not os.path.exists(a.track):
            sys.exit(f"No track given and no standard bed at {DEFAULT_BED}. Make one with vv.py bed, or pass a track.")
        print(f"  using the standard bed: {a.track}")
    out = a.output or os.path.splitext(a.cut)[0] + "-music.mp4"
    if os.path.abspath(out) == os.path.abspath(a.cut):
        sys.exit("Write to a new file: the cut without music is the live-talk version.")
    length, tlen = duration(a.cut), duration(a.track)
    voice_i = float(loudness(a.cut)["input_i"])
    track_i = float(loudness(a.track)["input_i"])
    gain = (voice_i - (a.between_under if a.between else a.under)) - track_i
    env = ""
    if a.between:
        # music only where the voice pauses for a while (the lead-in, chapter breaks, the end), silent under speech
        # (a common choice for explainers: music only between sections)
        gaps = speech_gaps(a.cut, a.min_gap)
        r = a.ramp
        terms = []
        for st, en in gaps:
            lo = 0.0 if st < 0.05 else st + 0.1          # a lead-in starts at once
            hi = en if en >= length - 0.05 else en - 0.35  # gone before the voice comes back (a review once heard a tail touch the first word)
            up = "1" if lo == 0.0 else f"min(1,max(0,(t-{lo:.2f})/{r}))"
            terms.append(f"{up}*min(1,max(0,({hi:.2f}-t)/{r}))")
        env = ",volume='" + "+".join(terms or ["0"]) + "':eval=frame"
        print(f"  music plays in {len(gaps)} pauses: " + ", ".join(f"{st:.1f}-{en:.1f}s" for st, en in gaps))
    # loop a short track with crossfades so there's no click or gap at the seam
    xf = min(3.0, tlen / 4)
    copies = 1 if tlen >= length + a.start else math.ceil((length + a.start - xf) / (tlen - xf))
    inputs, chain = [], ""
    for i in range(copies):
        inputs += ["-i", a.track]
    if copies > 1:
        prev = "[1:a]"
        for i in range(2, copies + 1):
            chain += f"{prev}[{i}:a]acrossfade=d={xf:.2f}:c1=tri:c2=tri[l{i}];"
            prev = f"[l{i}]"
        bed = prev
    else:
        bed = "[1:a]"
    quiet = "".join(f",volume={-a.quieter_db}dB:enable='between(t,{secs(r.split('-')[0])},{secs(r.split('-')[1])})'"
                    for r in a.quieter or [])
    fo = max(0.0, length - a.fade_out)
    chain += (f"{bed}atrim=start={a.start},asetpts=PTS-STARTPTS,atrim=0:{length:.3f},"
              f"aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB{quiet}{env},"
              + ("" if a.between else f"afade=t=in:d={a.fade_in},afade=t=out:st={fo:.3f}:d={a.fade_out},")
              + "anull[m];"
              f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];"
              f"[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=false[out]")
    ff("-i", a.cut, *inputs, "-filter_complex", chain, "-map", "0:v", "-map", "[out]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    if copies > 1 and tlen < 90:
        print(f"  heads-up: the track is {tlen:.0f} s and plays {copies} times; a short loop got repetitive "
              "by about 2:00 in one test video. A longer track is better.")
    under = a.between_under if a.between else a.under
    print(f"  voice {voice_i:.1f} LUFS, music set to {voice_i - under:.1f} LUFS ({under:.0f} dB under)"
          + (" in the pauses only" if a.between else f", faded in {a.fade_in:g} s and out {a.fade_out:g} s")
          + (f", {len(a.quieter)} quieter stretch(es)" if a.quieter else ""))
    print(f"  saved {out} (the cut without music is unchanged: use it when the video plays in a live talk)")


# ---------- blind comparison (the personal-benchmark method Nufar Gaspar described on The AI Daily Brief, Oct 2026) ----------

COMPARE_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Blind comparison</title>
<style>
 :root{--bg:#14181f;--card:#1d232d;--ink:#eef1f5;--dim:#9aa7b8;--accent:#f2c79a}
 body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.5 -apple-system,Helvetica,Arial,sans-serif;padding:24px 16px}
 main{max-width:1200px;margin:0 auto} h1{font-size:26px;margin:0 0 4px} p.ask{font-size:24px;color:var(--accent);margin:8px 0} p.dim{color:var(--dim);margin:0 0 24px}
 .c{background:var(--card);border-radius:10px;padding:16px;margin:0 0 20px}
 .c h2{font-size:40px;margin:0 0 8px} video,audio{width:100%;display:block;background:#000;border-radius:6px}
 label{color:var(--dim);margin-right:8px} select,textarea{font:inherit;background:#0f1319;color:var(--ink);border:1px solid #3a4a6b;border-radius:6px;padding:6px}
 textarea{width:100%;box-sizing:border-box;margin-top:8px;min-height:48px}
 button{font:inherit;background:var(--accent);color:#14181f;border:0;border-radius:6px;padding:10px 18px;cursor:pointer;margin-right:12px}
 .who{color:var(--accent);font-weight:600;margin-left:12px} #out{white-space:pre-wrap;color:var(--dim)}
</style></head><body><main>
<h1>Blind comparison: __TITLE__</h1>
<p class="ask">__ASK__</p>
<p class="dim">Each letter is the same stretch at the same loudness; which tool made which is hidden until you click Reveal. Play each one (full screen for video), give it a rank (1 = best) and a one-line note, then click Reveal, then Copy results and paste them to Claude.</p>
<div id="cards"></div>
<button id="reveal">Reveal which is which</button><button id="copy">Copy results</button>
<p id="out"></p>
</main><script>
const ITEMS = __ITEMS__;
const KEY = JSON.parse(atob("__KEY__"));
const cards = document.getElementById("cards");
ITEMS.forEach(it => {
  const d = document.createElement("div"); d.className = "c";
  const tag = it.video ? "video" : "audio";
  const opts = ITEMS.map((_, i) => `<option>${i + 1}</option>`).join("");
  d.innerHTML = `<h2>${it.letter}<span class="who" id="who-${it.letter}"></span></h2>
    <${tag} controls preload="metadata" src="${it.file}"></${tag}>
    <p><label>Rank</label><select id="rank-${it.letter}"><option value="">-</option>${opts}</select></p>
    <textarea id="note-${it.letter}" placeholder="One line on what you hear or see"></textarea>`;
  cards.appendChild(d);
});
function results(revealed) {
  return ITEMS.map(it => {
    const r = document.getElementById("rank-" + it.letter).value || "-";
    const n = document.getElementById("note-" + it.letter).value.trim();
    return `${it.letter}: rank ${r}${revealed ? " = " + KEY[it.letter] : ""}${n ? " | " + n : ""}`;
  }).join("\\n");
}
let shown = false;
document.getElementById("reveal").onclick = () => {
  const missing = ITEMS.filter(it => !document.getElementById("rank-" + it.letter).value);
  if (missing.length && !confirm("Not everything is ranked yet. Reveal anyway?")) return;
  shown = true;
  ITEMS.forEach(it => document.getElementById("who-" + it.letter).textContent = "= " + KEY[it.letter]);
  document.getElementById("out").textContent = results(true);
};
document.getElementById("copy").onclick = () => {
  const text = "Blind comparison: __TITLE__\\n" + results(shown);
  navigator.clipboard.writeText(text).then(() => document.getElementById("out").textContent = "Copied:\\n" + text)
    .catch(() => document.getElementById("out").textContent = "Select and copy this:\\n" + text);
};
</script></body></html>
"""

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv")

def cmd_compare(a):
    import base64, random
    files = a.files
    if len(files) < 2:
        sys.exit("Give at least two files to compare.")
    if len(files) > 4:
        print("  note: more than four gets tedious to judge; consider fewer (current version + 1-3 new).")
    for f in files:
        if not os.path.exists(f):
            sys.exit(f"Not found: {f}")
    names = [os.path.basename(f) for f in files]
    if len(set(names)) < len(names):
        names = [f"{os.path.basename(os.path.dirname(os.path.abspath(f)))}/{os.path.basename(f)}" for f in files]
    out = a.output or os.path.join(os.path.dirname(os.path.abspath(files[0])), "blind-compare")
    os.makedirs(out, exist_ok=True)
    order = list(range(len(files)))
    random.SystemRandom().shuffle(order)
    trim = (["-ss", str(a.start)] if a.start is not None else []) + (["-t", str(a.length)] if a.length is not None else [])
    items, key = [], {}
    for slot, idx in enumerate(order):
        src, letter = files[idx], "ABCD"[slot] if slot < 4 else chr(65 + slot)
        is_video = src.lower().endswith(VIDEO_EXT)
        # level every version to the same loudness first: louder sounds better, which would bias the test
        tmp = os.path.join(tmpdir(), "trim" + (".mp4" if is_video else ".wav"))
        if is_video:
            ff(*trim, "-i", src, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-f", "mov", tmp)
        else:
            ff(*trim, "-i", src, "-c:a", "pcm_s16le", tmp)
        m = loudness(tmp)
        norm = (f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        dst = os.path.join(out, letter + (".mp4" if is_video else ".wav"))
        if is_video:
            ff("-i", tmp, "-c:v", "copy", "-af", norm, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", dst)
        else:
            ff("-i", tmp, "-af", norm, "-ar", "48000", "-c:a", "pcm_s16le", dst)
        items.append({"letter": letter, "file": os.path.basename(dst), "video": is_video})
        key[letter] = names[idx]
        print(f"  {letter}  ready ({duration(dst):.1f} s)")
    title = a.title or os.path.basename(os.path.abspath(out))
    ask = a.ask or "Which one is better?"
    page = (COMPARE_PAGE.replace("__ASK__", ask).replace("__TITLE__", title).replace("__ITEMS__", json.dumps(items))
            .replace("__KEY__", base64.b64encode(json.dumps(key).encode()).decode()))
    open(os.path.join(out, "compare.html"), "w").write(page)
    json.dump(key, open(os.path.join(out, ".key.json"), "w"), indent=1)
    print("Comparison page:", os.path.join(out, "compare.html"))
    print("(The answer key is inside the page and in .key.json; don't open either before ranking.)")


def cmd_captions(a):
    """Caption files from words.json: <out>.srt, <out>.vtt and <out>.json, lines of up to 42 characters, two lines per caption,
    breaking at sentence ends and pauses. --script swaps whisper's spelling for the script's. --embed puts the captions
    into an MP4 as a track viewers can switch on (nothing is drawn on the picture). --drawn <code folder> also writes
    src/captions.json in the drawn-on style (one phrase, one line; captions.tsx draws it on the picture)."""
    words = [(float(t), w) for t, w in json.load(open(a.words))]
    if a.script:   # take spelling and punctuation from the script wherever the words line up
        sw = script_text(a.script).split()
        key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
        sm = difflib.SequenceMatcher(None, [key(w) for _, w in words], [key(w) for w in sw], autojunk=False)
        out = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            heard, said = words[i1:i2], sw[j1:j2]
            # keep whisper's "57%" and "$1,816": the script spells them "57 percent" and "1,816 dollars", and
            # swapping in only the number dropped the unit from the captions (a Gemini review caught it, Oct 2026)
            money = any(re.search(r"[%$]", w) for _, w in heard)
            if op == "equal":
                out += [(t, w if re.search(r"[%$]", w) else s) for (t, w), s in zip(heard, said)]
            elif op == "replace" and not money and ("".join(key(w) for _, w in heard) == "".join(key(w) for w in said)
                                                    or (len(heard) == len(said) <= 3)):
                # a short stretch whisper spelled differently (a two-word name heard as one word, a possessive the script doesn't have):
                # the captions follow the script, spread over the heard stretch's time (Nov 11)
                t0 = heard[0][0]
                t1 = words[i2][0] if i2 < len(words) else heard[-1][0] + 0.4
                out += [(t0 + (t1 - t0) * k / len(said), w) for k, w in enumerate(said)]
            elif op in ("replace", "delete"):
                out += heard   # spoken but not in the script (or too different to swap): keep what was heard
        words = out
    end_all = duration(a.audio) if a.audio else words[-1][0] + 1.5
    cues, cur = [], []
    def flush():
        if cur: cues.append(list(cur)); cur.clear()
    for i, (t, w) in enumerate(words):
        if cur:
            text = " ".join(x for _, x in cur + [(t, w)])
            if len(text) > 2 * MAXC or t - cur[0][0] > 6 or t - cur[-1][0] > 1.0:
                # too long: break after the last comma if there is one (keeping at least 3 words each side)
                k = max([j + 1 for j in range(2, len(cur) - 2) if cur[j][1].endswith(",")], default=0)
                rest = cur[k:] if k else []
                if k: del cur[k:]
                flush(); cur.extend(rest)
        cur.append((t, w))
        if re.search(r"[.!?:]$", w):   # a caption never runs across a sentence end
            flush()
    flush()
    def lines(ws):   # split one caption into at most two balanced lines
        text = " ".join(ws)
        if len(text) <= MAXC: return text
        best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
        return " ".join(ws[:best]) + "\n" + " ".join(ws[best:])
    def ts(x, sep):
        h, m = int(x // 3600), int(x % 3600 // 60); sec = x % 60
        return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".", sep)
    rows = []
    for k, c in enumerate(cues):
        st = c[0][0]
        en = cues[k + 1][0][0] - 0.05 if k + 1 < len(cues) else end_all
        en = min(en, c[-1][0] + 1.2)   # don't hold a caption through a long pause
        rows.append((st, max(en, st + 0.8), lines([w for _, w in c])))
    base = re.sub(r"\.(srt|vtt)$", "", a.output)
    with open(base + ".srt", "w") as f:
        for k, (st, en, tx) in enumerate(rows, 1):
            f.write(f"{k}\n{ts(st, ',')} --> {ts(en, ',')}\n{tx}\n\n")
    with open(base + ".vtt", "w") as f:
        f.write("WEBVTT\n\n")
        for st, en, tx in rows:
            f.write(f"{ts(st, '.')} --> {ts(en, '.')}\n{tx}\n\n")
    json.dump([{"start": round(st, 2), "end": round(en, 2), "text": tx} for st, en, tx in rows], open(base + ".json", "w"), indent=1)
    longest = max(len(l) for _, _, tx in rows for l in tx.split("\n"))
    print(f"{len(rows)} captions, longest line {longest} characters -> {base}.srt, {base}.vtt, {base}.json")
    if a.drawn:
        drawn = drawn_captions(words, end_all)
        path = os.path.join(a.drawn, "src", "captions.json")
        json.dump(drawn, open(path, "w"), indent=1)
        print(f"  drawn-on captions: {len(drawn)} phrases, longest {max(len(c['text']) for c in drawn)} characters -> {path}"
              " (an empty list there turns them off)")
    if a.embed:
        # MP4 always switches its first caption track on (ffmpeg enables one track per type), so QuickTime shows the
        # captions as soon as the file opens, which reads as burned-in text (Oct 2026). The cut itself stays clean;
        # a separate "(captions)" copy carries the track for players or uploads that want it.
        out = os.path.splitext(a.embed)[0] + " (captions).mp4"
        ff("-i", a.embed, "-i", base + ".srt", "-map", "0:v", "-map", "0:a", "-map", "1", "-c", "copy", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng", out)
        print(f"  {a.embed} left without captions; copy with a caption track: {out}")

MAXC = 42
PHRASE_MAX = 66   # drawn-on captions: one line, the longest phrase in a well-captioned reference explainer (Oct 2026)


def drawn_captions(words, end_all):
    """Drawn-on captions in that reference video's style: a new caption at every comma, colon or sentence end (even 'Next,' stands
    alone) and at pauses over 0.6 s; a phrase longer than PHRASE_MAX splits into even parts. One line each, never two."""
    phrases, cur = [], []
    for i, (t, w) in enumerate(words):
        # words.json has start times only, so a pause is a gap longer than the last word plus 0.6 s (about 0.08 s a letter)
        if len(cur) > 1 and t - cur[-1][0] > 0.6 + 0.08 * len(cur[-1][1]):
            phrases.append(cur); cur = []
        cur.append((t, w))
        if re.search(r"[,;:.!?]$", w):
            phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    # A pause break that leaves a word or two on their own ("…other core" / "systems,") joins them back up.
    merged = []
    for p in phrases:
        prev = merged[-1] if merged else None
        if prev and not re.search(r"[,;:.!?]$", prev[-1][1]) and (len(p) <= 2 or len(prev) <= 2):
            merged[-1] = prev + p
        else:
            merged.append(p)
    phrases = merged
    # A one- or two-word phrase ("CAG,", "And KAG,") joins the next phrase when the two fit on one line. On its own it flashed for half a
    # second, often on the previous picture (Dec 2026: "CAG" flashed on one screen, then the next screen spelled it
    # out; the text should all land on the screen it belongs to).
    joined = []
    for p in phrases:
        prev = joined[-1] if joined else None
        if prev and len(prev) <= 2 and not re.search(r"[.!?]$", prev[-1][1]) and len(" ".join(w for _, w in prev + p)) <= PHRASE_MAX:
            joined[-1] = prev + p
        else:
            joined.append(p)
    phrases = joined
    out = []
    for p in phrases:
        n = 1
        while len(" ".join(w for _, w in p)) / n > PHRASE_MAX: n += 1
        if n == 1: out.append(p); continue
        # exactly n parts, each cut at the word gap nearest an even share of the characters
        ends = [len(" ".join(w for _, w in p[:j + 1])) for j in range(len(p))]
        cuts = sorted({min(range(len(p) - 1), key=lambda j: abs(ends[j] - ends[-1] * k / n)) + 1 for k in range(1, n)})
        for a0, b0 in zip([0] + cuts, cuts + [len(p)]):
            out.append(p[a0:b0])
    caps = []
    for k, p in enumerate(out):
        st = p[0][0]
        nxt = out[k + 1][0][0] if k + 1 < len(out) else end_all
        en = min(nxt - 0.02, p[-1][0] + 0.9)   # hold to the next phrase, but not through a long pause
        caps.append({"start": round(st, 2), "end": round(max(en, st + 0.45), 2), "text": " ".join(w for _, w in p)})
    return caps

def cmd_pauses(a):
    """Longer pauses between sentences, for a dense explainer that feels a little fast, without slowing
    the voice. Each pause goes into a real silence between two sentences (ffmpeg silencedetect), never at the quietest
    point near a whisper timing: whisper stamps sentence starts early, and that put a half-second gap inside "Us|age" and
    "your | provider" on the first try. Sentence ends with no silence (the voice breathes straight on) get no pause.
    Every pause is then checked by transcribing the audio on each side of it. Writes the new take and shifted word timings."""
    import array, wave
    W = [(float(t), w) for t, w in json.load(open(a.words))]
    sil = re.findall(r"silence_start: ([\d.]+).*?silence_end: ([\d.]+)",
                     ff_stderr("-i", a.take, "-af", "silencedetect=noise=-42dB:d=0.12", "-f", "null", "-"), re.S)
    S = [(float(x), float(y)) for x, y in sil]
    chapters = [re.sub(r"[^a-z0-9 ]", "", c.lower()) for c in (a.chapter or [])]
    norm = lambda ws: re.sub(r"[^a-z0-9 ]", "", " ".join(ws).lower())
    ends = [i for i, (t, w) in enumerate(W[:-1]) if re.search(r"[.!?]$", w)]
    plan, used, skipped = [], set(), []
    for i in ends:
        est = W[i + 1][0]
        cands = [x for x in S if W[i][0] < x[0] < est + 0.8 and x not in used]
        if not cands:
            skipped.append(W[i][1]); continue
        x = min(cands, key=lambda x: abs(x[1] - est))   # the silence that ends nearest the next sentence's start
        used.add(x)
        add = a.chapter_pause if any(norm(w for _, w in W[i + 1:i + 6]).startswith(c) for c in chapters) else a.after
        plan.append(((x[0] + x[1]) / 2, add, i))
    f = wave.open(a.take); sr, ch, sw = f.getframerate(), f.getnchannels(), f.getsampwidth()
    if sw != 2: sys.exit("pauses needs a 16-bit WAV (clean-take writes one)")
    pcm = array.array("h", f.readframes(f.getnframes())); f.close()
    out, prev = array.array("h"), 0
    for t, add, _ in sorted(plan):
        k = int(t * sr) * ch
        out.extend(pcm[prev:k]); out.extend(array.array("h", [0] * (int(add * sr) * ch))); prev = k
    out.extend(pcm[prev:])
    g = wave.open(a.output, "wb"); g.setnchannels(ch); g.setsampwidth(2); g.setframerate(sr); g.writeframes(out.tobytes()); g.close()
    after = {i: add for _, add, i in plan}
    shifted, off = [], 0.0
    for i, (t, w) in enumerate(W):
        shifted.append([round(t + off, 3), w]); off += after.get(i, 0)
    words_out = a.words_out or os.path.splitext(a.output)[0] + "-words.json"
    json.dump(shifted, open(words_out, "w"))
    print(f"{len(plan)} pauses, {sum(after.values()):.1f} s added -> {a.output} ({len(out) / sr / ch:.2f} s), words -> {words_out}")
    if skipped: print(f"  no silence to widen after: {', '.join(skipped)} (left as they are)")
    # check: the audio just before each pause ends the sentence, the audio just after starts the next one
    model = BEST_WHISPER if os.path.exists(BEST_WHISPER) else WHISPER_MODEL
    key = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for t, add, i in sorted(plan):
            heard = []
            for s0, name in ((max(0, t - 2.5), "b"), (t, "a")):
                clip = os.path.join(tmp, name + ".wav")
                ff("-ss", str(s0), "-t", "2.5", "-i", a.take, "-ar", "16000", "-ac", "1", clip)
                heard.append(subprocess.run(["whisper-cli", "-m", model, "-f", clip, "-nt", "-np"], capture_output=True, text=True).stdout.strip())
            ok = key(heard[0]).endswith(key(W[i][1])[-4:]) and key(heard[1]).startswith(key(W[i + 1][1])[:3])
            if not ok:
                bad += 1; print(f"  CHECK the pause at {t:.2f} s: ...{heard[0][-40:]} || {heard[1][:40]}")
    print(f"  check: {len(plan) - bad} of {len(plan)} pauses sit between sentences" + ("" if not bad else " (listen to the ones above)"))

def cmd_chapters(a):
    """A clip per chapter from a finished cut, as well as the whole video: a 40-second chapter drops into an email or onto one slide where the full video wouldn't get watched.
    Chapters come from the video's code (--code: chapter() calls, read from the timing report) or from the first words
    of each chapter (--chapter, as in vv.py pauses). Narration before the first chapter becomes an "Opening" clip (a
    title card on its own joins the first chapter); the
    last chapter runs to the end, end card included. Each clip is re-encoded from its exact start, with short fades,
    and gets its own captions and a "(captions)" copy, so each clip can be shared on its own. --offset: seconds of footage joined in
    front of the rendered video (a title card), so a 3.5 s card means --offset 3.5."""
    v = a.cut
    if not os.path.exists(v): sys.exit(f"no such cut: {v}")
    dur = duration(v)
    if a.code:
        out = subprocess.run(["npx", "remotion", "compositions", "src/index.ts", "--log=verbose"], cwd=a.code,
                             capture_output=True, text=True)
        rows = re.findall(r"TIMING chapter ([\d.]+) ([\d.]+) (.+)", out.stdout + out.stderr)
        if not rows:
            sys.exit("no chapters in the timing report: the video has no chapter() calls, or its timeline.tsx is older"
                     " than the kit's template (copy the template's timeline.tsx and progress.tsx, or use --words with --chapter)")
        marks = [(min(float(voice), float(scene)), name.strip()) for voice, scene, name in rows]
        words_path = a.words or os.path.join(a.code, "src", "words.json")
    else:
        if not (a.words and a.chapter):
            sys.exit("give --code <video code folder>, or --words words.json with one --chapter \"first words\" per chapter")
        words_path = a.words
    W = [(float(t), w) for t, w in json.load(open(words_path))]
    if not a.code:
        norm = lambda ws: re.sub(r"[^a-z0-9 ]", "", " ".join(ws).lower())
        marks, k = [], 0
        for c in a.chapter:
            key = norm([c])
            i = next((i for i in range(k, len(W)) if norm(w for _, w in W[i:i + 8]).startswith(key)), None)
            if i is None:
                sys.exit(f'chapter not found after word {k}: "{c}"')
            # start just before the first word, but never before the previous word
            t = max(W[i][0] - 0.3, (W[i - 1][0] + 0.15) if i else 0)
            marks.append((t, c[:1].upper() + c[1:])); k = i + 1
    marks = sorted((t + a.offset, n) for t, n in marks)
    if marks[0][0] > a.offset + 2.0:   # narration before the first chapter; a title card alone joins the first chapter
        marks.insert(0, (0.0, "Opening"))
    marks[0] = (0.0, marks[0][1])   # the first clip always starts at the top (title card, first breath)
    folder = a.output or re.sub(r"\.\w+$", "", v) + " chapters"
    os.makedirs(folder, exist_ok=True)
    safe = lambda n: re.sub(r"[^\w' -]+", "", n).strip() or "chapter"
    fade = 0.25
    print(f"{len(marks)} clips from {v} ({dur:.1f} s) -> {folder}/")
    for k, (t0, name) in enumerate(marks):
        t1 = marks[k + 1][0] if k + 1 < len(marks) else dur
        n = t1 - t0
        base = os.path.join(folder, f"{k + 1:02d} {safe(name)}")
        vf = f"fade=t=in:st=0:d={fade}," if k else ""
        af = f"afade=t=in:st=0:d={fade}," if k else ""
        vf += f"fade=t=out:st={max(0, n - fade * 2):.2f}:d={fade * 2}"
        af += f"afade=t=out:st={max(0, n - fade * 2):.2f}:d={fade * 2}"
        ff("-ss", f"{t0:.3f}", "-i", v, "-t", f"{n:.3f}", "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf, "-af", af,
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", base + ".mp4")
        # captions for this clip only: its words, shifted to the clip's start
        cw = [[round(t + a.offset - t0, 3), w] for t, w in W if t0 <= t + a.offset < t1]
        line = f"  {k + 1:02d}  {int(t0 // 60)}:{t0 % 60:04.1f}  {n:5.1f} s  {name}"
        if cw:
            wj = base + "-words.json"; json.dump(cw, open(wj, "w"))
            with contextlib.redirect_stdout(io.StringIO()):
                cmd_captions(argparse.Namespace(words=wj, output=base + ".srt", script=a.script, audio=base + ".mp4",
                                                embed=base + ".mp4", drawn=None))
            os.remove(wj); os.remove(base + ".json")
            line += f"  ({len(cw)} words; captions copy made)"
        print(line)
    # Clip captions come from words.json, so a caption fixed by hand only in the cut's .srt comes back wrong in the clips
    # (two hand fixes made only in the .srt reappeared in the clips as whisper heard them).
    srt = re.sub(r"(-music)?\.\w+$", "", v) + ".srt"
    if os.path.exists(srt):
        txt = lambda f: " ".join(l for l in open(f).read().splitlines()
                                 if l.strip() and not l.strip().isdigit() and "-->" not in l).split()
        clips = sum((txt(f) for f in sorted(glob.glob(os.path.join(glob.escape(folder), "[0-9][0-9] *.srt")))), [])
        diff = [d for d in difflib.unified_diff(txt(srt), clips, lineterm="", n=0)
                if d[:1] in "+-" and not d.startswith(("+++", "---"))]
        if diff:
            print(f"  clip captions differ from {os.path.basename(srt)} ({len(diff)} words: {' '.join(diff[:12])}):"
                  " fix those words in words.json, then run chapters again")
        else:
            print(f"  clip captions match {os.path.basename(srt)} word for word")
    print("  watch the first and last second of each clip: a cut inside a word or a scene's crossfade shows there")

def cmd_pace(a):
    """Pace check for a clean take (playbook step 5): words a minute overall and while talking, pauses over 1 s,
    and what to do if it's slow or fast. Target about 185 to 195 words a minute: in listening tests (Oct 2026) 155 was too slow, 183 "a
    little slow" and 188 right for an explainer."""
    dur = duration(a.take)
    if a.words:
        n = len(json.load(open(a.words)))
    elif a.script:
        n = len(script_text(a.script).split())
    else:
        sys.exit("Give --words words.json or --script narration.md (to count the words).")
    err = ff_stderr("-i", a.take, "-af", "silencedetect=noise=-40dB:d=0.3", "-f", "null", "-")
    gaps = [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", err)]
    paused = sum(gaps); long_ = [g for g in gaps if g > 1.0]; excess = sum(max(0, g - 0.7) for g in gaps)
    wpm = n / dur * 60; talk = n / max(1, dur - paused) * 60
    print(f"{n} words in {dur:.1f} s: {wpm:.0f} words a minute overall, {talk:.0f} while talking")
    print(f"pauses: {len(gaps)} over 0.3 s, {len(long_)} over 1 s, {excess:.1f} s beyond a 0.7 s cap")
    if 185 <= wpm <= 200:
        print("OK: pace on target (about 185 to 195).")
    elif wpm > 200:
        print("FAST: over 200 words a minute; re-voice the fastest sections (check each section's words a minute).")
    elif wpm >= 170:
        print("A LITTLE SLOW (183 tested 'a little slow'): re-voice the slowest sections (per-section words a minute), keep the faster take.")
    elif talk < 170:   # the talking itself is slow (one take: 164 while talking)
        print("SLOW while talking: re-voice with a plainer style (\"friendly\", not \"unhurried\").")
    else:              # normal or fast talking, so the time goes into pauses: long ones, or many short ones
        print(f"SLOW because of pauses ({paused:.0f} s of {dur:.0f} s): " + (f"shorten long pauses with `vv.py trim-pauses {shlex.quote(a.take)} -o {shlex.quote(os.path.splitext(a.take)[0] + '-trimmed.wav')}` (it says what to redo)" if excess > 0.05 * dur
              else "many short pauses; join fragment sentences in the script (\"Deck. Script. Voice.\" -> \"deck, script, voice\") or shorten the gaps") + ", then re-run the words.")

def cmd_trim_pauses(a):
    """Shorten every pause longer than --max seconds to --max, cutting from the middle of the silence so the breath
    on each side stays. For a take that `pace` calls slow because of pauses: Kokoro leaves about 1.4 s between
    paragraphs (Dec 5 test). The default, 1 s, is the section-break target, so section breaks stay longer than sentence
    pauses; --max 0.7 evens them out. Uses the same silence measure as `pace`. Then check-take, words and pace on the
    trimmed take, and copy it to the code folder's public/voice.wav (the video plays that file)."""
    import array, wave
    mx = a.max
    if not mx >= 0.2:
        sys.exit("--max must be at least 0.2 seconds")
    before = duration(a.take)
    err = ff_stderr("-i", a.take, "-af", "silencedetect=noise=-40dB:d=0.3", "-f", "null", "-")
    S = [(float(x), float(y)) for x, y in re.findall(r"silence_start: ([\d.]+).*?silence_end: ([\d.]+)", err, re.S)]
    S = [(st, en) for st, en in S if en - st > mx + 0.01]
    f = wave.open(a.take); sr, ch, sw = f.getframerate(), f.getnchannels(), f.getsampwidth()
    if sw != 2: sys.exit("trim-pauses needs a 16-bit WAV (clean-take writes one)")
    pcm = array.array("h", f.readframes(f.getnframes())); f.close()
    out, prev, cut, n = array.array("h"), 0, 0.0, 0
    for st, en in S:
        a0 = int((st + mx / 2) * sr) * ch; b0 = int((en - mx / 2) * sr) * ch
        if b0 > a0:
            out.extend(pcm[prev:a0]); prev = b0; cut += (b0 - a0) / ch / sr; n += 1
    out.extend(pcm[prev:])
    g = wave.open(a.output, "wb"); g.setnchannels(ch); g.setsampwidth(sw); g.setframerate(sr); g.writeframes(out.tobytes()); g.close()
    print(f"  shortened {n} pause(s) to {mx:g} s, {cut:.1f} s cut; {before:.2f} s -> {duration(a.output):.2f} s -> {a.output}")
    o = shlex.quote(a.output)
    print(f"  next: check-take {o} --script <script>, then words {o} -o <code>/src/words.json, pace, and copy {o} to <code>/public/voice.wav")

CHROME_PATHS = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]

def chrome(*args, timeout=120):
    exe = os.environ.get("VV_CHROME") or next((p for p in CHROME_PATHS if os.path.exists(p)), None)
    if not exe:
        sys.exit("Chrome not found (set VV_CHROME to a Chrome or Chromium binary).")
    return subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080", *args],
                          capture_output=True, text=True, timeout=timeout)

def slide_prints(deck):
    """One fingerprint per slide: its HTML (layout, words, notes, cues) plus the bytes of any picture it uses, so a
    changed photo counts as a changed slide. Order-free: moving a slide doesn't make it unreviewed."""
    import hashlib, urllib.parse
    src = open(deck, encoding="utf-8").read()
    secs = re.findall(r'<section class="slide".*?</section>', src, re.S)
    out = []
    for sec in secs:
        h = hashlib.sha256(sec.encode())
        for ref in re.findall(r"""(?:url\(['"]?|src=["'])([^'")]+)""", sec):
            f = os.path.join(os.path.dirname(deck), urllib.parse.unquote(ref))
            if os.path.isfile(f):
                h.update(open(f, "rb").read())
        out.append(h.hexdigest()[:16])
    return out

def review_status(deck, mark):
    """--reviewed records the slides as they are now; every other run lists slides changed since (SLIDES-AND-VIDEO 4b)."""
    import time
    stamp = os.path.join(os.path.dirname(deck), ".slides-reviewed.json")
    prints = slide_prints(deck)
    if mark:
        json.dump({"date": time.strftime("%Y-%m-%d %H:%M"), "slides": prints}, open(stamp, "w"), indent=1)
        print(f"picture check: all {len(prints)} slides marked reviewed ({stamp})")
        return
    done = set(json.load(open(stamp))["slides"]) if os.path.exists(stamp) else set()
    todo = [str(n + 1) for n, fp in enumerate(prints) if fp not in done]
    if not todo:
        print(f"picture check: all {len(prints)} slides reviewed")
    elif not done:
        print(f"PICTURE CHECK NOT DONE: no slides reviewed yet ({len(prints)} slides). SLIDES-AND-VIDEO.md step 4b.")
    else:
        print(f"PICTURE CHECK NEEDED: slide(s) {', '.join(todo)} changed since the last picture check. SLIDES-AND-VIDEO.md step 4b.")

def cmd_slides(a):
    """Deck (templates/slides-html) -> layout check of every state, one 1920x1080 PNG per state in <code>/public/slides/,
    the state list in <code>/src/states.json (for src/slides.tsx) and the narration in <deck folder>/script.md."""
    import html, urllib.parse
    from concurrent.futures import ThreadPoolExecutor
    deck = os.path.abspath(a.deck)
    url = "file://" + urllib.parse.quote(deck)
    dom = chrome("--virtual-time-budget=4000", "--dump-dom", url + "?capture&check").stdout
    m = re.search(r"DECK-CHECK (\d+) states, (\d+) problem\(s\)\n(.*?)\nDECK-STATES (\[.*?\])\s*</pre>", dom, re.S)
    if not m:
        sys.exit("No DECK-CHECK in the page. Is this built on the kit's deck template (templates/slides-html/deck.html)?")
    states = json.loads(html.unescape(m.group(4)))
    print(f"{m.group(1)} states, {m.group(2)} layout problem(s)")
    if int(m.group(2)):
        print(html.unescape(m.group(3)).strip())
        if not a.force:
            sys.exit("Fix the deck (or pass --force) before capturing.")
    shots = os.path.join(a.code, "public", "slides"); os.makedirs(shots, exist_ok=True)
    for f in glob.glob(os.path.join(shots, "s*.png")):
        os.remove(f)
    def shoot(st):
        st["img"] = f"s{st['slide']:02d}-{st['step']}.png"
        chrome("--virtual-time-budget=2500", f"--screenshot={os.path.join(shots, st['img'])}", f"{url}?capture#{st['slide']}.{st['step']}")
        return os.path.exists(os.path.join(shots, st["img"]))
    with ThreadPoolExecutor(4) as pool:
        ok = list(pool.map(shoot, states))
    if not all(ok):
        sys.exit(f"{ok.count(False)} capture(s) failed; run again.")
    os.makedirs(os.path.join(a.code, "src"), exist_ok=True)
    json.dump(states, open(os.path.join(a.code, "src", "states.json"), "w"), indent=1)
    script = os.path.join(os.path.dirname(deck), "script.md")
    paras = [s["notes"] for s in states if s["step"] == 0 and s["notes"]]
    open(script, "w").write("\n\n".join(paras) + "\n")
    words = sum(len(p.split()) for p in paras)
    print(f"{len(states)} captures -> {shots}\nstate list -> {os.path.join(a.code, 'src', 'states.json')}")
    print(f"script ({len(paras)} paragraphs, {words} words, about {words / 190 * 60:.0f} s at 190 wpm) -> {script}")
    missing = [f"{s['slide']}.{s['step']}" for s in states if not s["cue"]]
    if missing:
        print(f"no data-cue (the slide's first spoken word is used): {', '.join(missing)}")
    review_status(deck, a.reviewed)

def cmd_names(a):
    """Names, acronyms and odd words in a script or deck that the voice may get wrong. Add a style note for each
    one that needs it, e.g. --style "friendly. Say Kowalski as koh-WALL-skee"."""
    text = open(a.file, encoding="utf-8").read()
    if a.file.endswith(".html"):
        text = " ".join(re.findall(r'<aside class="notes">(.*?)</aside>', text, re.S))
    dict_words = set()
    if os.path.exists("/usr/share/dict/words"):
        dict_words = {w.strip().lower() for w in open("/usr/share/dict/words")}
    found = {}
    for sent in re.split(r"(?<=[.!?:])\s+", text):
        toks = re.findall(r"[A-Za-z][A-Za-z0-9'’.-]*[A-Za-z0-9]|[A-Z]", sent)
        for k, t in enumerate(toks):
            t = t.rstrip(".")
            base = re.sub(r"['’]s$", "", t)
            if re.search(r"['’]", base):   # contractions (they're, don't) are fine
                continue
            def known(w):   # the system word list has base forms only: try plain inflections too
                w = w.lower()
                return any(x in dict_words for x in {w, w[:-1] if w.endswith("s") else w, w[:-2] if w.endswith(("es", "ed")) else w,
                           w[:-3] if w.endswith("ing") else w, w[:-3] + "e" if w.endswith("ing") else w, w[:-1] if w.endswith("d") else w})
            odd = (base.isupper() and len(base) > 1) or re.search(r"\d", base) or re.search(r"[a-z][A-Z]", base) \
                or (k > 0 and base[:1].isupper() and not known(base)) \
                or (dict_words and len(base) > 3 and not known(base))
            if odd:
                found[base] = found.get(base, 0) + 1
    if not found:
        print("No names or unusual words found."); return
    print("Check how the voice says these (listen to one test line if unsure):")
    for w, n in sorted(found.items(), key=lambda x: (-x[1], x[0].lower())):
        print(f"  {w}{'  x' + str(n) if n > 1 else ''}")
    print('Fix with a style note, e.g. --style "friendly. Say Kowalski as koh-WALL-skee".')

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup-check")
    s = sub.add_parser("new-project"); s.add_argument("folder")
    s = sub.add_parser("check-take"); s.add_argument("take"); s.add_argument("--script")
    s = sub.add_parser("clean-take"); s.add_argument("take"); s.add_argument("-o", "--output"); s.add_argument("--notch")
    s = sub.add_parser("sentences"); s.add_argument("take"); s.add_argument("-o", "--output")
    s = sub.add_parser("shots"); s.add_argument("video"); s.add_argument("-o", "--output")
    s = sub.add_parser("check-cut"); s.add_argument("cut"); s.add_argument("-o", "--output", help="the frame sheet (default: <cut>-check.jpg)")
    s.add_argument("--empty", type=float, default=1.5, help="report empty or black screens this long or longer (seconds)")
    s.add_argument("--still", type=float, default=8, help="report holds with no movement this long or longer (seconds)")
    s = sub.add_parser("build"); s.add_argument("edit")
    s = sub.add_parser("set-key"); s.add_argument("--pixabay", action="store_true", help="store a Pixabay key instead")
    s.add_argument("--runway", action="store_true", help="store a Runway key instead")
    s = sub.add_parser("voice"); s.add_argument("script", nargs="?"); s.add_argument("-o", "--output")
    s.add_argument("--voice", default="Enzo"); s.add_argument("--style", default="friendly"); s.add_argument("--line")
    s = sub.add_parser("join"); s.add_argument("sections", nargs="+"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--gap", type=float, default=0.6)
    s = sub.add_parser("words"); s.add_argument("take"); s.add_argument("-o", "--output")
    s = sub.add_parser("slides"); s.add_argument("deck"); s.add_argument("--code", required=True, help="the video's code folder"); s.add_argument("--force", action="store_true")
    s.add_argument("--reviewed", action="store_true", help="after the picture check passed: mark every slide as it is now as reviewed")
    s = sub.add_parser("names"); s.add_argument("file")
    s = sub.add_parser("pauses"); s.add_argument("take"); s.add_argument("--words", required=True); s.add_argument("-o", "--output", required=True)
    s.add_argument("--after", type=float, default=0.5, help="seconds added after each sentence (default 0.5)")
    s.add_argument("--chapter", action="append", help="first words of a sentence that starts a chapter (repeat)")
    s.add_argument("--chapter-pause", type=float, default=1.0); s.add_argument("--words-out")
    s = sub.add_parser("chapters"); s.add_argument("cut"); s.add_argument("--code", help="the video's code folder: chapters from its chapter() calls")
    s.add_argument("--words", help="words.json of the take in the cut (default with --code: <code>/src/words.json)")
    s.add_argument("--chapter", action="append", help="first words of a sentence that starts a chapter (repeat), when there's no --code")
    s.add_argument("--offset", type=float, default=0, help="seconds joined in front of the rendered video (a title card)")
    s.add_argument("--script", help="narration file, for caption spelling"); s.add_argument("-o", "--output", help="folder (default: '<cut> chapters')")
    s = sub.add_parser("pace"); s.add_argument("take"); s.add_argument("--words"); s.add_argument("--script")
    s = sub.add_parser("trim-pauses"); s.add_argument("take"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--max", type=float, default=1.0, help="longest pause to keep, in seconds (default 1.0, the section-break length; 0.7 evens out sentence and section pauses)")
    s = sub.add_parser("captions"); s.add_argument("words"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--script", help="narration file, for spelling"); s.add_argument("--audio", help="the take, for the end time")
    s.add_argument("--embed", help="an MP4 to make a captioned copy of (the original is left without captions)")
    s.add_argument("--drawn", help="a Remotion code folder: also write src/captions.json, drawn on the picture by captions.tsx")
    s = sub.add_parser("still"); s.add_argument("prompt"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--aspect", default="16:9")
    s.add_argument("--edit", nargs="+", help="a picture to change, or several reference pictures (Image 1, Image 2...)")
    s.add_argument("--size", default="2K", help="1K, 2K or 4K; capital K required")
    s = sub.add_parser("clip"); s.add_argument("image"); s.add_argument("prompt"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--model", default="omni", help="omni (default, Gemini key), seedance or kling (Runway key), or a full model id")
    s.add_argument("--draft", action="store_true", help="seedance only: cheap 480p preview that can be upscaled later")
    s.add_argument("--seconds", type=int, default=6); s.add_argument("--aspect", default="16:9")
    s.add_argument("--resolution", default="1080p", help="omni: 1080p is upscaled by Google; 720p is its native size")
    s = sub.add_parser("stock"); s.add_argument("line"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--query", action="append", required=True, help="a Pixabay search; repeat for more")
    s.add_argument("--context", help="one line on what the whole video is about")
    s.add_argument("--seconds", type=float, default=6); s.add_argument("--candidates", type=int, default=8)
    s.add_argument("--min-fit", type=float, default=8)   # a 7 is filler: not bad, just not good
    s = sub.add_parser("review"); s.add_argument("cut"); s.add_argument("--brief", required=True)
    s.add_argument("--with", dest="with_", nargs="*", help="other text files to include (narration, source, rules)")
    s.add_argument("-o", "--output"); s.add_argument("--model", default=REVIEW_MODEL)
    s.add_argument("--fps", type=float, default=5, help="frames a second Gemini looks at (default 5, at most 24; at 2 it missed most flashes under half a second)")
    s = sub.add_parser("bed"); s.add_argument("about"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--minutes", type=float, default=3.5); s.add_argument("--style", help="extra words for the music model")
    s.add_argument("--upbeat", action="store_true", help="light, upbeat, effortless with a soft steady beat (tech product videos)")
    s.add_argument("--sound", help="the instruments, replacing the default modern synth sound (DEFAULT_SOUND)")
    s.add_argument("--model", default=MUSIC_MODEL)
    s = sub.add_parser("music"); s.add_argument("cut"); s.add_argument("track", nargs="?", help="default: music/default-bed.mp3 in the kit, if you saved one"); s.add_argument("-o", "--output")
    s.add_argument("--under", type=float, default=24, help="dB below the voice by loudness; 24 matched a well-mixed reference explainer on a test mix (Oct 2026)")
    s.add_argument("--quieter", action="append", help="a stretch to drop further, e.g. 0:41-1:54 (dense diagram talk); repeat")
    s.add_argument("--quieter-db", type=float, default=4); s.add_argument("--start", type=float, default=0, help="start this far into the track")
    s.add_argument("--fade-in", type=float, default=1.5); s.add_argument("--fade-out", type=float, default=3)
    s.add_argument("--between", action="store_true", help="music only in pauses of --min-gap seconds or more (lead-in, chapter breaks, end); silent under the voice")
    s.add_argument("--between-under", type=float, default=9, help="with --between: dB below the voice in the pauses (12 was a bit quiet in a Gemini review, Oct 2026; judge by ear)")
    s.add_argument("--min-gap", type=float, default=1.8); s.add_argument("--ramp", type=float, default=0.6)
    s = sub.add_parser("compare"); s.add_argument("files", nargs="+"); s.add_argument("-o", "--output")
    s.add_argument("--start", type=float); s.add_argument("--length", type=float); s.add_argument("--title")
    s.add_argument("--ask", help="the one thing to judge, shown at the top of the page")
    a = p.parse_args()
    return {"setup-check": cmd_setup_check, "new-project": cmd_new_project, "check-take": cmd_check_take,
            "clean-take": cmd_clean_take, "sentences": cmd_sentences, "shots": cmd_shots, "check-cut": cmd_check_cut,
            "build": cmd_build, "compare": cmd_compare, "voice": cmd_voice, "set-key": cmd_set_key,
            "words": cmd_words, "captions": cmd_captions, "slides": cmd_slides, "names": cmd_names, "pace": cmd_pace, "trim-pauses": cmd_trim_pauses, "chapters": cmd_chapters, "pauses": cmd_pauses, "join": cmd_join, "still": cmd_still, "clip": cmd_clip, "stock": cmd_stock,
            "review": cmd_review, "music": cmd_music, "bed": cmd_bed}[a.cmd](a) or 0

if __name__ == "__main__":
    sys.exit(main())
