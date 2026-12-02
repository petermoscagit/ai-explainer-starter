"""Voice a script section with Kokoro, a free, open voice model that runs on your Mac (nothing leaves it).
To hear how it compares with a Google take of the same section, use `vv.py compare`.

Setup, once (setup.sh in the kit folder does this for you; checked Oct 2026; needs Homebrew and uv):
  brew install espeak-ng
  uv venv --python 3.12 ~/.kokoro && uv pip install --python ~/.kokoro/bin/python kokoro soundfile
  VIRTUAL_ENV=~/.kokoro ~/.kokoro/bin/python -m spacy download en_core_web_sm
    (Nov 2026: without this, the first run fails with "No virtual environment found" when uv is installed;
    misaki tries to fetch spaCy's English model at runtime and uv can't see the venv.)
Run:
  ~/.kokoro/bin/python -I local_voice.py <section.md> <voice> <out.wav> [speed]
Voices: af_heart (best in an Oct 2026 test), am_michael, others listed on the model's Hugging Face page (hexgrad/Kokoro-82M).
Headings (#) are not spoken. Fix a name with Kokoro's markup: [Name](/IPA/).
"""
import os, shutil, subprocess, sys
import espeakng_loader


def homebrew_espeak():
    """Homebrew's espeak-ng library and data. Homebrew lives in /opt/homebrew on Apple Silicon and /usr/local on Intel."""
    prefixes = []
    brew = shutil.which("brew") or next((b for b in ("/opt/homebrew/bin/brew", "/usr/local/bin/brew") if os.path.exists(b)), None)
    if brew:
        try:
            prefixes.append(subprocess.run([brew, "--prefix"], capture_output=True, text=True, timeout=30).stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    for prefix in filter(None, prefixes + ["/opt/homebrew", "/usr/local"]):
        lib, data = f"{prefix}/lib/libespeak-ng.dylib", f"{prefix}/share/espeak-ng-data"
        if os.path.exists(lib) and os.path.isdir(data):
            return lib, data
    sys.exit("espeak-ng not found. Install it with: brew install espeak-ng (or run setup.sh in the kit folder).")


# The bundled espeak data path is broken on macOS; use Homebrew's before kokoro loads it.
_lib, _data = homebrew_espeak()
espeakng_loader.get_library_path = lambda: _lib
espeakng_loader.get_data_path = lambda: _data
import numpy as np, soundfile as sf
from kokoro import KPipeline

src, voice, out = sys.argv[1:4]
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
text = "\n".join(l for l in open(src).read().splitlines() if l.strip() and not l.startswith("#"))
pipe = KPipeline(lang_code=voice[0])
gap = np.zeros(int(24000 * 0.6), dtype=np.float32)
parts = []
for _, _, a in pipe(text, voice=voice, speed=speed, split_pattern=r"\n+"):
    parts += [a.numpy(), gap]
sf.write(out, np.concatenate(parts[:-1]), 24000)
print(out)
