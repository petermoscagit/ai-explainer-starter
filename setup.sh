#!/bin/bash
# One-time setup on a Mac. Safe to run again: it skips anything already in place.
# Step-by-step help for a fresh Mac is in SETUP.md.
#
#   bash setup.sh                  check what's installed and ask before installing anything
#   bash setup.sh --yes            install everything the main route needs without asking
#   bash setup.sh --yes --kokoro   the same, plus Kokoro, the free voice
#
# Most people never run this themselves: they open the kit's folder in the Claude desktop app and say
# "Set up this kit", and Claude runs it (see CLAUDE.md).
#
# What it does:
#   1. Checks for Python 3, ffmpeg and whisper.cpp (speech to text), and offers to install what's missing.
#   2. Offers to download two whisper speech-to-text models (about 150 MB and 1.6 GB, once).
#   3. Node, which the main route (videos built in code with Remotion) needs.
#   4. Optional: Kokoro, a free voice that runs on your Mac.
#   5. Links this folder into Claude Code as the "explainer-video" skill, wherever you put it.
#   6. Runs `vv.py setup-check` and ends with a list of anything still missing.
#
# It never stops halfway: a step that fails is noted, and the summary at the end says what to do about it.

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
SKILLS="$HOME/.claude/skills"
SKILL_NAME="explainer-video"
YES=0
KOKORO=0
for arg in "$@"; do
  case "$arg" in
    --yes) YES=1 ;;
    --kokoro) KOKORO=1 ;;
  esac
done

MISSING=()     # required for any video; the kit won't work without these
MAIN_ROUTE=()  # needed for videos built in code (the main route)
NOTES=()       # optional parts skipped or failed

say() { printf '\n%s\n' "$*"; }

# ask "question" -> 0 for yes. Reads from the terminal, so it works when the script's input is redirected.
ask() {
  local reply
  if [ ! -t 0 ] && [ ! -r /dev/tty ]; then return 1; fi
  printf '%s [y/N] ' "$1"
  read -r reply </dev/tty || return 1
  case "$reply" in [yY]*) return 0 ;; *) return 1 ;; esac
}

# need "question" -> yes without asking under --yes (for parts the main route needs)
need() { [ "$YES" = 1 ] && return 0; ask "$1"; }

echo "Kit folder: $KIT"

if [ "$(uname)" != "Darwin" ]; then
  echo "This kit is built for macOS (it uses the Keychain, pbcopy and QuickTime). Stopping."
  exit 1
fi

if ! command -v brew >/dev/null 2>&1; then
  # Homebrew may be installed but not on this shell's PATH yet (its installer prints the lines that fix that).
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [ -x "$b" ]; then eval "$("$b" shellenv)"; break; fi
  done
fi
if ! command -v brew >/dev/null 2>&1; then
  say "Homebrew isn't installed. On a Mac with Apple silicon (M1 or newer), download Homebrew.pkg from
https://github.com/Homebrew/brew/releases/latest and double-click it. It asks for your Mac password.
(Or paste the command on https://brew.sh into Terminal.) Then run this script again."
  exit 1
fi
BREW_PREFIX="$(brew --prefix)"   # /opt/homebrew on Apple Silicon, /usr/local on Intel
echo "Homebrew:   $BREW_PREFIX ($(uname -m))"

# Make sure new shells (and Claude) can find Homebrew's tools, the step Homebrew's own installer
# asks you to do by hand.
if ! zsh -lc 'command -v brew' >/dev/null 2>&1; then
  line="eval \"\$($BREW_PREFIX/bin/brew shellenv)\""
  if printf '\n# Homebrew (added by the explainer video kit setup)\n%s\n' "$line" >> "$HOME/.zprofile"; then
    echo "  ok       added Homebrew to ~/.zprofile so new windows can find it"
  else
    NOTES+=("Homebrew isn't on your shell's PATH. Add this line to ~/.zprofile:  $line")
  fi
fi

# ---------- 1. required tools ----------
say "1/6  Required tools"
py_ok() { command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; }
if py_ok; then
  echo "  ok       python3 ($(python3 --version 2>&1))"
else
  echo "  MISSING  python3 3.9 or newer"
  if need "  Install Python 3 with Homebrew?"; then
    brew install python || echo "  install failed"
  fi
  py_ok || MISSING+=("Python 3.9 or newer: run  brew install python")
fi

for pkg in ffmpeg whisper.cpp; do
  if brew list "$pkg" >/dev/null 2>&1; then
    echo "  ok       $pkg"
  else
    echo "  MISSING  $pkg"
    if need "  Install $pkg with Homebrew?"; then
      brew install "$pkg" || echo "  install failed"
    fi
    brew list "$pkg" >/dev/null 2>&1 || MISSING+=("$pkg: run  brew install $pkg")
  fi
done

# ---------- 2. speech-to-text models ----------
say "2/6  Speech-to-text models (for checking voice takes and timing every word)"
mkdir -p "$HOME/.whisper"
fetch_model() {   # fetch_model <file> <size> <required|main>
  local f="$HOME/.whisper/$1"
  if [ -s "$f" ]; then echo "  ok       $1"; return; fi
  echo "  MISSING  $1 ($2)"
  if need "  Download it from Hugging Face (ggerganov/whisper.cpp)?"; then
    if curl -L --fail -o "$f.part" "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/$1"; then
      mv "$f.part" "$f"; echo "  ok       $1"; return
    fi
    rm -f "$f.part"; echo "  download failed"
  fi
  if [ "$3" = required ]; then
    MISSING+=("speech-to-text model $1: run this script again and say yes to the download")
  else
    MAIN_ROUTE+=("speech-to-text model $1 (exact word timings): run this script again and say yes to the download")
  fi
}
fetch_model ggml-base.en.bin "about 150 MB; checks every voice take" required
fetch_model ggml-large-v3-turbo.bin "about 1.6 GB; exact word timings for videos built in code" main

# ---------- 3. Node, for videos built in code ----------
say "3/6  Node, to build videos in code with Remotion (the main route)"
node_ok() { command -v node >/dev/null 2>&1 && node --version >/dev/null 2>&1; }
if node_ok; then
  echo "  ok       node $(node --version)"
else
  echo "  MISSING  node (or it doesn't run). You can skip it only if you'll make slides and no video."
  if need "  Install Node with Homebrew?"; then
    brew install node || echo "  install failed"
  fi
  node_ok || MAIN_ROUTE+=("Node: run  brew install node  (if that fails, use the installer from https://nodejs.org)")
fi
if [ -d "/Applications/Google Chrome.app" ] || [ -d "/Applications/Chromium.app" ]; then
  echo "  ok       Chrome or Chromium (vv.py slides uses it to capture a deck)"
else
  echo "  note     turning a deck into a video (vv.py slides) needs Google Chrome or Chromium"
  NOTES+=("Google Chrome, only if you'll turn slide decks into videos: https://www.google.com/chrome")
fi

# ---------- 4. optional: Kokoro, the free local voice ----------
say "4/6  Optional: Kokoro, a free voice that runs on your Mac (the paid Google voice sounds a little better)"
kokoro_ok() { [ -x "$HOME/.kokoro/bin/python" ] && "$HOME/.kokoro/bin/python" -c 'import kokoro' >/dev/null 2>&1; }
if kokoro_ok; then
  echo "  ok       Kokoro in ~/.kokoro"
elif [ "$KOKORO" = 1 ] || { [ "$YES" = 0 ] && ask "  Set up Kokoro (espeak-ng and uv from Homebrew, then about 1 GB of Python packages in ~/.kokoro)?"; }; then
  if { brew list espeak-ng >/dev/null 2>&1 || brew install espeak-ng; } &&
     { command -v uv >/dev/null 2>&1 || brew install uv; } &&
     uv venv --allow-existing --python 3.12 "$HOME/.kokoro" &&
     uv pip install --python "$HOME/.kokoro/bin/python" kokoro soundfile &&
     # Without this, the first run fails with "No virtual environment found" when uv is installed.
     VIRTUAL_ENV="$HOME/.kokoro" "$HOME/.kokoro/bin/python" -m spacy download en_core_web_sm &&
     kokoro_ok; then
    echo "  ok       Kokoro ready. Usage is in tools/local_voice.py."
  else
    echo "  Kokoro setup failed (see the messages above)."
    NOTES+=("Kokoro, the free voice, didn't install. You can use the Google voice instead, or run this script again later.")
  fi
else
  echo "  skipped"
  NOTES+=("Kokoro, the free voice, isn't set up. It's optional. To add it, run this script again with --kokoro")
fi

# ---------- 5. link the skill ----------
say "5/6  Linking the skill into Claude Code"
mkdir -p "$SKILLS"
dest="$SKILLS/$SKILL_NAME"
if [ -L "$dest" ]; then
  rm "$dest"
elif [ -e "$dest" ]; then
  # an existing real folder is kept as a backup outside the skills folder (or Claude Code would load both copies)
  mkdir -p "$HOME/.claude/skill-backups"
  mv "$dest" "$HOME/.claude/skill-backups/$SKILL_NAME.$(date +%Y%m%d-%H%M%S)"
  echo "  kept your old $SKILL_NAME folder in ~/.claude/skill-backups"
fi
if ln -s "$KIT" "$dest"; then
  echo "  ok       $SKILL_NAME -> $KIT"
else
  MISSING+=("the Claude Code skill link: $dest could not be created")
fi

# ---------- 6. check ----------
say "6/6  Final check"
if py_ok; then
  python3 "$KIT/tools/vv.py" setup-check
else
  echo "  skipped (needs Python 3)"
fi

# ---------- summary ----------
KEY_OK=0
security find-generic-password -s gemini-api-key >/dev/null 2>&1 && KEY_OK=1

echo
echo "==================== Summary ===================="
if [ ${#MISSING[@]} -eq 0 ] && [ ${#MAIN_ROUTE[@]} -eq 0 ]; then
  echo "Everything the kit needs is installed."
fi
if [ ${#MISSING[@]} -gt 0 ]; then
  echo "NOT READY. The kit can't run until these are fixed:"
  for m in "${MISSING[@]}"; do echo "  - $m"; done
fi
if [ ${#MAIN_ROUTE[@]} -gt 0 ]; then
  echo "Needed for videos built in code (the main route):"
  for m in "${MAIN_ROUTE[@]}"; do echo "  - $m"; done
fi
if [ ${#NOTES[@]} -gt 0 ]; then
  echo "Optional:"
  for m in "${NOTES[@]}"; do echo "  - $m"; done
fi
echo
echo "Next:"
if [ "$KEY_OK" = 0 ]; then
  echo "  - Google AI Studio key (for the Google voice, pictures, music and reviews; see SETUP.md):"
  echo "    copy your key, then run   python3 \"$KIT/tools/vv.py\" set-key"
  echo "    It goes into your Mac's Keychain, never into a file."
else
  echo "  - Google AI Studio key: ok (in your Keychain)"
fi
echo "  - In the Claude app, in this folder, say: New explainer video about [your topic], for [your audience]."
echo "    (In another folder, start a new session first so Claude picks up the explainer-video skill.)"
[ ${#MISSING[@]} -eq 0 ] || exit 1
exit 0
